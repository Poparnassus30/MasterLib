"""Inventaire statique local : noms et symboles, jamais du code exécuté."""
from __future__ import annotations

import ast
from collections import Counter
from datetime import datetime, timezone
from importlib import metadata
import os
from pathlib import Path
import stat
import time

_CODE_SUFFIXES = frozenset({
    ".py", ".pyi", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx",
    ".html", ".css", ".sh", ".ps1", ".bat", ".cmd", ".sql", ".c", ".h",
    ".cpp", ".hpp", ".rs", ".go", ".java", ".rb", ".lua", ".vue", ".svelte",
})
_EXCLUDED = frozenset({"__pycache__", "venv", "env", "node_modules", "build", "dist"})
_PROJECT_EXCLUDED = frozenset({"data", "config", "docs", "tests", "test", "logs", "reports", "cache"})
# Fallback strict hors clone et sans métadonnées de distribution.
_KNOWN_PACKAGES = frozenset({"masterboot", "masterbus", "mastercontext", "masterihm",
                             "masterkernel", "mastermodule", "masterservice", "masterstruct"})
_MAX_ENTRIES = 20000
_MAX_NODES = 12000
_MAX_BYTES = 16 * 1024 * 1024
_MAX_FILE = 512 * 1024
_MAX_DEPTH = 24
_MAX_SECONDS = 2.5


def _library_packages(root: Path) -> set[str] | None:
    if root.name == "src" and (root.parent / "pyproject.toml").is_file():
        return None  # arbre de sources de MasterLib, pas site-packages
    packages = set(_KNOWN_PACKAGES)
    try:
        dist = metadata.distribution("masterlib")
        if Path(dist.locate_file("")).resolve() == root:
            packages.update(name for name in (dist.read_text("top_level.txt") or "").splitlines()
                            if name.isidentifier())
    except (metadata.PackageNotFoundError, OSError, ValueError):
        pass
    return packages


class _Inventory:
    def __init__(self):
        self.deadline = time.monotonic() + _MAX_SECONDS
        self.entries = self.nodes = self.bytes = 0
        self.omissions: Counter[str] = Counter()

    def limit(self) -> bool:
        if self.entries >= _MAX_ENTRIES or self.nodes >= _MAX_NODES or time.monotonic() >= self.deadline:
            self.omissions["limite globale"] = 1
            return True
        return False

    def node(self, kind, name, path, *, children=None, **extra):
        # Les parents déjà parcourus restent visibles même si une limite a été atteinte.
        self.nodes += 1
        if len(name) > 256:
            name = name[:256] + "…"
            self.omissions["nom de symbole tronqué"] += 1
        return {"kind": kind, "name": name, "path": path, "children": children or [], **extra}

    def symbols(self, root, path, depth=0, owner="module"):
        result = []
        if depth >= _MAX_DEPTH:
            self.omissions["profondeur des symboles"] += 1
            return result
        for child in ast.iter_child_nodes(root):
            if self.limit():
                break
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                kind = "class" if isinstance(child, ast.ClassDef) else (
                    "method" if owner == "class" else "function")
                item = self.node(kind, child.name, path, line=child.lineno)
                item["children"] = self.symbols(child, path, depth + 1, kind)
                result.append(item)
            elif isinstance(child, (ast.stmt, ast.ExceptHandler, ast.match_case)):
                result.extend(self.symbols(child, path, depth + 1, owner))
        return result

    def file(self, fd, name, path, info):
        kind = "manifest" if name == "manifest.json" else "file"
        item = self.node(kind, name, path)
        if Path(name).suffix.lower() not in {".py", ".pyi"}:
            return item
        if info.st_size > _MAX_FILE or self.bytes + info.st_size > _MAX_BYTES:
            self.omissions["source Python trop volumineuse"] += 1
            item["detail"] = "Symboles non analysés : limite de taille."
            return item
        try:
            # Lecture attachée au dossier ouvert : liens et FIFO non suivis.
            source_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
            with os.fdopen(source_fd, "rb") as source:
                if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
                    raise OSError("not a regular file")
                maximum = min(_MAX_FILE, _MAX_BYTES - self.bytes)
                raw = source.read(maximum + 1)
            self.bytes += len(raw)
            if len(raw) > maximum:
                self.omissions["source Python trop volumineuse"] += 1
                item["detail"] = "Symboles non analysés : limite de taille."
                return item
            if self.limit():
                item["detail"] = "Symboles non analysés : limite globale."
                return item
            item["children"] = self.symbols(ast.parse(raw, filename="<source>"), path)
        except (OSError, SyntaxError, UnicodeError, ValueError, RecursionError, OverflowError):
            self.omissions["symboles Python indisponibles"] += 1
            item["detail"] = "Fichier présent ; symboles indisponibles (lecture ou syntaxe)."
        return item

    def directory(self, fd, prefix="", depth=0, allowed=None, *, project=False):
        if depth >= _MAX_DEPTH:
            self.omissions["profondeur des dossiers"] += 1
            return []
        children = []
        try:
            names = []
            with os.scandir(fd) as entries:
                for entry in entries:
                    if self.limit():
                        break
                    self.entries += 1
                    name = entry.name
                    if (name.startswith(".") or name in _EXCLUDED
                            or (project and depth == 0 and name in _PROJECT_EXCLUDED)
                            or (allowed is not None and name not in allowed)):
                        continue
                    names.append(name)
            for name in sorted(names):
                if self.limit():
                    break
                path = f"{prefix}/{name}" if prefix else name
                if len(path) > 512:
                    self.omissions["chemin relatif trop long"] += 1
                    continue
                try:
                    info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                    if stat.S_ISLNK(info.st_mode):
                        self.omissions["liens symboliques ignorés"] += 1
                    elif stat.S_ISDIR(info.st_mode):
                        child_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
                        try:
                            descendants = self.directory(child_fd, path, depth + 1, project=project)
                        finally:
                            os.close(child_fd)
                        if descendants:
                            kind = "module" if not project and prefix == "mastermodule/module" else "directory"
                            children.append(self.node(kind, name, path, children=descendants,
                                             manifest=any(c["kind"] == "manifest" for c in descendants)))
                    elif stat.S_ISREG(info.st_mode) and (name == "manifest.json" or Path(name).suffix.lower() in _CODE_SUFFIXES):
                        children.append(self.file(fd, name, path, info))
                except OSError:
                    self.omissions["entrée inaccessible"] += 1
        except OSError:
            self.omissions["dossier inaccessible"] += 1
        return children

    def scan(self, root: Path, *, allowed=None, project=False):
        try:
            fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                return self.directory(fd, allowed=allowed, project=project)
            finally:
                os.close(fd)
        except OSError:
            self.omissions["racine inaccessible"] += 1
            return []


def build_model(app_root: Path, library_root: Path, app_name: str) -> dict:
    """Deux racines fixées au lancement supervisé. Résultat relatif et borné."""
    inventory = _Inventory()
    library = inventory.scan(library_root, allowed=_library_packages(library_root))
    app = inventory.scan(app_root, project=True)
    roots = [
        {"kind": "root", "name": "MasterLib", "path": "", "scope": "masterlib", "children": library},
        {"kind": "root", "name": app_name, "path": "", "scope": "application", "children": app},
    ]
    counts: Counter[str] = Counter()
    stack = list(roots)
    while stack:
        item = stack.pop()
        counts[item["kind"]] += 1
        stack.extend(item["children"])
    return {
        "schema_version": 1, "app_name": app_name,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "roots": roots, "counts": dict(counts), "omissions": dict(inventory.omissions),
        "complete": not inventory.omissions,
    }
