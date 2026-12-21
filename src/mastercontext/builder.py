"""Build a context from explicit, committed documentation; no runtime or LLM."""
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess

from .context import AIContext, ContextSection, ContextSource, RepositoryRevision


class ContextBuildError(ValueError):
    """Invalid manifest, unsafe source, missing evidence or insufficient budget."""


class _Repository:
    def __init__(self, path):
        self.path = Path(path).resolve()
        if not self.path.is_dir():
            raise ContextBuildError(f"Dépôt absent : {path}")
        root = Path(self.git("rev-parse", "--show-toplevel").decode().strip()).resolve()
        if root != self.path:
            raise ContextBuildError(f"Indiquer la racine du dépôt : {path}")
        self.commit = self.git("rev-parse", "HEAD").decode().strip()
        self.branch = self.git("rev-parse", "--abbrev-ref", "HEAD").decode().strip()
        self.dirty = bool(self.git("status", "--porcelain", "--untracked-files=normal"))

    def git(self, *args):
        try:
            return subprocess.run(["git", "--no-pager", "-c", "core.fsmonitor=false", "-C", str(self.path), *args],
                                  capture_output=True, check=True, timeout=30).stdout
        except (OSError, subprocess.SubprocessError) as exc:
            raise ContextBuildError(f"Lecture Git impossible : {self.path.name} ({args[0]})") from exc

    def read(self, path):
        # Never read arbitrary worktree files, symlinks, archives or secrets.
        if not isinstance(path, str) or "\\" in path or "\0" in path:
            raise ContextBuildError("Chemin documentaire invalide")
        p = PurePosixPath(path)
        if str(p) != path or p.is_absolute() or len(p.parts) < 2 or p.parts[0] != "docs" or any(x in ("..", "archives") for x in p.parts):
            raise ContextBuildError(f"Source hors documentation active : {path}")
        if p.suffix != ".md" and path != "docs/context.json":
            raise ContextBuildError(f"Format de source non autorisé : {path}")
        entry = self.git("ls-tree", "-z", self.commit, "--", path)
        if not entry.startswith((b"100644 blob ", b"100755 blob ")) or entry.count(b"\0") != 1 or entry.split(b"\t", 1)[-1] != path.encode() + b"\0":
            raise ContextBuildError(f"Source absente ou non régulière au commit : {path}")
        data = self.git("show", f"{self.commit}:{path}")
        if len(data) > 512_000:
            raise ContextBuildError(f"Source trop grande : {path}")
        try:
            return data.decode("utf-8"), hashlib.sha256(data).hexdigest()
        except UnicodeDecodeError as exc:
            raise ContextBuildError(f"Source non UTF-8 : {path}") from exc


def active_markdown(text):
    """Remove explicitly archived blocks; a malformed marker is an error."""
    lines = []
    archived = False
    fenced = None
    for line in text.splitlines():
        token = line.strip()
        if not archived and token.startswith(("```", "~~~")):
            marker = token[:3]
            if fenced is None:
                fenced = marker
            elif fenced == marker:
                fenced = None
        if fenced is None and token == '> ["':
            if archived:
                raise ContextBuildError("Bloc historique imbriqué")
            archived = True
            continue
        if fenced is None and token == '> "]':
            if not archived:
                raise ContextBuildError("Fin de bloc historique sans ouverture")
            archived = False
            continue
        if not archived:
            lines.append(line)
    if archived:
        raise ContextBuildError("Bloc historique non fermé")
    # The dedicated historical sections are normally empty after removing blocks.
    return re.sub(r"(?m)^## Historique de (?:la première rédaction|l’ouverture|l'ouverture)[^\n]*\n(?:\s*\n)*", "", "\n".join(lines)).strip()


def _sections(text, level=2):
    """Split top-level Markdown sections without interpreting code examples."""
    result = []
    heading, lines, fenced = "", [], None
    for line in text.splitlines():
        token = line.strip()
        if token.startswith(("```", "~~~")):
            marker = token[:3]
            if fenced is None:
                fenced = marker
            elif fenced == marker:
                fenced = None
        if fenced is None and line.startswith("#" * level + " "):
            result.append((heading, "\n".join(lines).strip()))
            heading, lines = line[level + 1:], [line]
        else:
            lines.append(line)
    result.append((heading, "\n".join(lines).strip()))
    return result


def _select(text, spec, diagnostic):
    text = active_markdown(text)
    mode = spec.get("mode", "full")
    if mode == "full":
        return text, mode
    if mode == "headings":
        requested = spec.get("headings", [])
        level = spec.get("heading_level", 2)
        if level not in (2, 3):
            raise ContextBuildError("Niveau de section invalide")
        parts = _sections(text, level)
        missing = [key for key in requested if not any(h.startswith(key) for h, _ in parts)]
        if missing:
            raise ContextBuildError(f"Sections introuvables dans {spec['path']} : {missing}")
        return "\n\n".join(body for h, body in parts if (not h and spec.get("preamble", False)) or any(h.startswith(key) for key in requested)), "sections: " + ", ".join(requested)
    if mode == "latest":
        count = spec.get("count", 2)
        if not isinstance(count, int) or count < 1:
            raise ContextBuildError("Nombre de sections récentes invalide")
        parts = [body for h, body in _sections(text) if re.match(r"\d{4}-\d{2}-\d{2} — P\d+", h)]
        if not parts:
            raise ContextBuildError("Aucun événement daté trouvé")
        return "\n\n".join(parts[-count:]), f"{count} derniers événements datés"
    if mode == "diagnostic":
        if not diagnostic:
            return text, "index complet"
        rows = [line for line in text.splitlines() if re.match(r"^\| D\d+ \|", line)]
        matched = [line for line in rows if line.startswith(f"| {diagnostic} |")]
        if not matched:
            raise ContextBuildError(f"Diagnostic inconnu dans {spec['path']} : {diagnostic}")
        return "\n".join(line for line in text.splitlines() if line not in rows or line in matched), f"ligne {diagnostic}"
    raise ContextBuildError(f"Mode de sélection inconnu : {mode}")


class AIContextBuilder:
    """Read explicit manifests at Git HEAD and assemble a bounded, reusable context."""
    def build(self, repositories, *, diagnostic=None, max_chars=65_000):
        return self._build((_Repository(path) for path in repositories),
                           diagnostic=diagnostic, max_chars=max_chars)

    def build_separate(self, repositories, *, max_chars=65_000):
        """Freeze all revisions before reading documents; one budget per repository."""
        repos = tuple(_Repository(path) for path in repositories)
        if not repos or len({repo.path for repo in repos}) != len(repos):
            raise ContextBuildError("Des racines Git distinctes sont requises.")
        contexts = []
        for repo in repos:
            try:
                contexts.append(self._build((repo,), max_chars=max_chars))
            except ContextBuildError as exc:
                raise ContextBuildError(f"{repo.path.name} : {exc}") from exc
        return tuple(contexts)

    def _build(self, repositories, *, diagnostic=None, max_chars=65_000):
        if diagnostic is not None:
            diagnostic = diagnostic.upper()
            if not re.fullmatch(r"D\d{2,}", diagnostic):
                raise ContextBuildError("Diagnostic attendu sous forme D17")
        if not isinstance(max_chars, int) or max_chars < 1000:
            raise ContextBuildError("Budget minimal : 1000 caractères")
        repos, candidates, omitted, warnings, projects = [], [], [], [], set()
        for repo in repositories:
            try:
                manifest = json.loads(repo.read("docs/context.json")[0])
                if manifest["schema"] != 1 or not isinstance(manifest["documents"], list):
                    raise ContextBuildError("Version de manifeste non supportée")
                project = manifest["project"]
                if not isinstance(project, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", project) or project in projects:
                    raise ContextBuildError("Identité de projet absente, invalide ou dupliquée")
                projects.add(project)
                repos.append(RepositoryRevision(project, repo.commit, repo.branch, repo.dirty))
                if repo.dirty:
                    warnings.append(f"{project}: modifications locales ignorées (lecture de HEAD).")
                for spec in manifest["documents"]:
                    name = spec["path"]
                    if spec.get("diagnostics") and diagnostic not in spec["diagnostics"]:
                        omitted.append(f"{project}/{name} — hors diagnostic sélectionné")
                        continue
                    raw, digest = repo.read(name)
                    content, selection = _select(raw, spec, diagnostic)
                    priority = spec["priority"]
                    if not isinstance(priority, int) or priority not in range(4):
                        raise ContextBuildError(f"Priorité invalide : {name}")
                    source = ContextSource(project, name, repo.commit, digest, selection)
                    item = ContextSection(priority, bool(spec.get("required", False)), name, (source,), content)
                    # Only explicitly shared sources with identical full bytes and selection are deduplicated.
                    matches = [i for i, (shared, s) in enumerate(candidates) if shared and spec.get("shared") and s.title == name and s.sources[0].selection == selection]
                    equal = next((i for i in matches if candidates[i][1].sources[0].sha256 == digest), None)
                    if equal is not None:
                        shared, prev = candidates[equal]
                        candidates[equal] = (shared, replace(prev, sources=prev.sources + (source,), required=prev.required or item.required, priority=min(prev.priority, item.priority)))
                    else:
                        if matches:
                            warnings.append(f"Document commun divergent : {name}. Versions conservées séparément ; vérifier avant patch.")
                        candidates.append((bool(spec.get("shared")), item))
            except (KeyError, TypeError, json.JSONDecodeError) as exc:
                raise ContextBuildError(f"Manifeste invalide : {repo.path}") from exc
        if not repos:
            raise ContextBuildError("Au moins un dépôt est requis")
        if diagnostic and not any(s.sources[0].selection == f"ligne {diagnostic}" for _, s in candidates):
            raise ContextBuildError(f"Diagnostic non indexé : {diagnostic}")
        ordered = sorted((s for _, s in candidates), key=lambda s: (not s.required, s.priority))
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        context = AIContext(now, diagnostic, tuple(repos), (), tuple(omitted), tuple(warnings), max_chars)
        selected = []
        for i, section in enumerate(ordered):
            # Include provenance and omissions in the actual character budget, not just body text.
            pending = tuple(f"{s.sources[0].project}/{s.title} — budget" for s in ordered[i+1:])
            trial = replace(context, sections=tuple(selected + [section]), omitted=tuple(omitted) + pending)
            if len(trial.to_markdown()) <= max_chars:
                selected.append(section)
            elif section.required:
                raise ContextBuildError(f"Budget insuffisant pour la source obligatoire : {section.title}")
            else:
                omitted.append(f"{section.sources[0].project}/{section.title} — budget")
        context = replace(context, sections=tuple(sorted(selected, key=lambda s: s.priority)), omitted=tuple(omitted))
        if len(context.to_markdown()) > max_chars:
            raise ContextBuildError("Budget insuffisant pour l'index et les métadonnées")
        return context
