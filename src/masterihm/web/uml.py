"""Lecture bornée des graphes DOT Pyreverse d'un job full enregistré."""

from __future__ import annotations

import html
import json
import os
from pathlib import Path
import re
import stat
from uuid import UUID


class UmlUnavailable(ValueError):
    """Le rapport demandé est absent, incomplet ou non pris en charge."""


_NAME = re.compile(r"(classes|packages)_([A-Za-z0-9_.-]+-full)\.dot\Z")
_QUOTED = r'"((?:[^"\\]|\\.)*)"'
_NODE = re.compile(r"^" + _QUOTED + r"\s+\[(.*)\];$")
_EDGE = re.compile(r"^" + _QUOTED + r"\s*->\s*" + _QUOTED + r"\s+\[(.*)\];$")
_LABEL = re.compile(r"label=<\{(.*)\}>")
_MAX_DOT = 8 * 1024 * 1024
_MAX_NODES = 12000
_MAX_EDGES = 60000
_MAX_SYNTHETIC_VARIANTS = 32


def valid_job_id(value) -> bool:
    """Accepte uniquement les UUID canoniques générés par MasterModule."""
    try:
        return isinstance(value, str) and str(UUID(value)) == value and UUID(value).version == 4
    except (ValueError, AttributeError):
        return False


def _dot_names(entry: dict) -> tuple[str, str] | None:
    artifacts = entry.get("artifacts")
    if not isinstance(artifacts, list):
        return None
    names = {}
    for artifact in artifacts:
        if not isinstance(artifact, dict) or artifact.get("format") != "dot":
            continue
        name = artifact.get("name")
        match = _NAME.fullmatch(name) if isinstance(name, str) else None
        if not match or match[1] in names:
            return None
        names[match[1]] = (name, match[2])
    if set(names) != {"classes", "packages"} or names["classes"][1] != names["packages"][1]:
        return None
    return names["classes"][0], names["packages"][0]


def _entry(snapshot: dict, job_id: str) -> dict:
    if not valid_job_id(job_id):
        raise UmlUnavailable("Identifiant de job invalide.")
    for entry in snapshot.get("registry", {}).get("entries", {}).values():
        if (entry.get("type") == "job" and entry.get("module_id") == "pyreverse"
                and entry.get("job_id") == job_id and entry.get("status") == "completed"
                and _dot_names(entry)):
            return entry
    raise UmlUnavailable("Job Pyreverse full terminé introuvable dans le registre.")


def _read_report(data_dir: Path, job_id: str, name: str, limit: int) -> str:
    """Ouvre chaque dossier sans suivre de lien, puis lit un fichier ordinaire borné."""
    if not valid_job_id(job_id) or "/" in name or "\\" in name or name in {".", ".."}:
        raise UmlUnavailable("Chemin de rapport invalide.")
    if not hasattr(os, "O_NOFOLLOW") or os.open not in os.supports_dir_fd:
        raise UmlUnavailable("Lecture sécurisée des rapports indisponible sur ce système.")
    directory_flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptors = []
    try:
        descriptors.append(os.open(data_dir, directory_flags))
        for part in ("reports", "pyreverse", job_id):
            descriptors.append(os.open(part, directory_flags, dir_fd=descriptors[-1]))
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=descriptors[-1])
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
                raise UmlUnavailable("Rapport trop volumineux ou non ordinaire.")
            data = stream.read(limit + 1)
        if len(data) > limit:
            raise UmlUnavailable("Rapport trop volumineux.")
        return data.decode("utf-8")
    except (OSError, UnicodeError) as exc:
        raise UmlUnavailable("Rapport local absent ou illisible.") from exc
    finally:
        for fd in reversed(descriptors):
            os.close(fd)


def _identifier(value: str, kind: str) -> str:
    # Pyreverse/Astroid peut émettre un type sans module, par exemple ".ndarray".
    # Garder son identifiant exact, sans lui inventer un paquet.
    unqualified = kind == "classes" and value.startswith(".") and value[1:].isidentifier()
    if len(value) > 512 or not (unqualified or all(part.isidentifier() for part in value.split("."))):
        raise UmlUnavailable("Identifiant DOT non pris en charge.")
    return value


def _attribute(attrs: str, key: str) -> str | None:
    match = re.search(r"(?:^|,\s*)" + key + "=" + _QUOTED, attrs)
    if not match:
        return None
    # Les noms et étiquettes Pyreverse sont affichés comme texte.
    return re.sub(r'\\(["\\])', r"\1", match[1])[:512]


def _members(part: str) -> list[str]:
    parts = re.split(r"<br\b[^>]*>", part, flags=re.IGNORECASE)
    result = []
    for item in parts[:128]:
        item = html.unescape(re.sub(r"<[^>]*>", "", item)).replace(r"\|", "|").strip()
        if item:
            result.append(item[:1024])
    return result


def parse_dot(source: str, kind: str) -> tuple[dict, list]:
    """Lit le sous-ensemble DOT émis par Pyreverse pour les classes ou paquets."""
    if kind not in {"classes", "packages"}:
        raise UmlUnavailable("Type de graphe inconnu.")
    lines = [line.strip() for line in source.splitlines() if line.strip()]
    if (len(lines) < 3 or not re.fullmatch(r'digraph "[^"\n]+" \{', lines[0])
            or lines[-1] != "}"):
        raise UmlUnavailable("En-tête DOT Pyreverse invalide.")
    nodes, edges = {}, []
    declarations: dict[str, set[str]] = {}
    declaration_count = 0
    for line in lines[1:-1]:
        if line.startswith(("rankdir=", "charset=")):
            continue
        if len(line) > 256 * 1024:
            raise UmlUnavailable("Ligne DOT trop longue.")
        edge = _EDGE.fullmatch(line)
        if edge:
            start, end = _identifier(edge[1], kind), _identifier(edge[2], kind)
            attrs = edge[3]
            head = _attribute(attrs, "arrowhead")
            tail = _attribute(attrs, "arrowtail")
            relation = ("inheritance" if head == "empty" else
                        "composition" if head == "diamond" else
                        "aggregation" if head == "odiamond" else
                        "import" if kind == "packages" and head == "open" else "association")
            edges.append({"source": start, "target": end, "kind": relation,
                          "label": _attribute(attrs, "label") or "", "head": head, "tail": tail})
        else:
            node = _NODE.fullmatch(line)
            if not node:
                raise UmlUnavailable("Instruction DOT Pyreverse non prise en charge.")
            name, attrs = _identifier(node[1], kind), node[2]
            expected = 'shape="record"' if kind == "classes" else 'shape="box"'
            if expected not in attrs:
                raise UmlUnavailable("Nœud DOT Pyreverse invalide.")
            declaration_count += 1
            if declaration_count > _MAX_NODES:
                raise UmlUnavailable("Graphe trop volumineux.")
            previous = declarations.setdefault(name, set())
            if attrs in previous:
                continue  # Même déclaration exacte, déjà validée.
            if previous and not (kind == "classes" and name.startswith("__astroid_synthetic.")):
                raise UmlUnavailable("Déclarations DOT contradictoires pour un nœud.")
            if len(previous) >= _MAX_SYNTHETIC_VARIANTS:
                raise UmlUnavailable("Trop de variantes d’un type synthétique DOT.")
            fields = []
            if kind == "classes":
                label = _LABEL.search(attrs)
                if not label:
                    raise UmlUnavailable("Libellé de classe DOT invalide.")
                parts = re.split(r"(?<!\\)\|", label[1], maxsplit=2)
                if len(parts) != 3:
                    raise UmlUnavailable("Membres de classe DOT invalides.")
                fields = [_members(parts[1]), _members(parts[2])]
            if previous:
                # Plusieurs types Astroid partagent le même ID DOT. Les liens ne
                # distinguent pas les variantes : ne pas inventer une attribution.
                entry = nodes[name]
                if "variants" not in entry:
                    entry["variants"] = [{
                        "attributes": entry.pop("attributes"),
                        "methods": entry.pop("methods"),
                    }]
                entry["variants"].append({"attributes": fields[0], "methods": fields[1]})
                entry["ambiguous"] = True
            else:
                nodes[name] = {"id": name, "declared": True}
                if fields:
                    nodes[name].update(attributes=fields[0], methods=fields[1])
            previous.add(attrs)
        if len(nodes) > _MAX_NODES or len(edges) > _MAX_EDGES:
            raise UmlUnavailable("Graphe trop volumineux.")
    for edge in edges:
        for name in (edge["source"], edge["target"]):
            nodes.setdefault(name, {"id": name, "declared": False})
    if len(nodes) > _MAX_NODES:
        raise UmlUnavailable("Graphe trop volumineux.")
    return nodes, edges


def _module_for(name: str, packages: set[str]) -> str | None:
    prefix = name.rpartition(".")[0]
    while prefix:
        if prefix in packages:
            return prefix
        prefix = prefix.rpartition(".")[0]
    return None


def load_uml(data_dir: Path, snapshot: dict, job_id: str) -> dict:
    """Charge les seuls rapports annoncés par un job full du registre courant."""
    entry = _entry(snapshot, job_id)
    classes_name, packages_name = _dot_names(entry)
    try:
        manifest = json.loads(_read_report(data_dir, job_id, "job_manifest.json", 256 * 1024))
        if (not isinstance(manifest, dict) or manifest.get("schema_version") != 2
                or manifest.get("job_id") != job_id or manifest.get("module_id") != "pyreverse"
                or manifest.get("mode") != "full"
                or _dot_names(manifest) != (classes_name, packages_name)):
            raise UmlUnavailable("Manifeste Pyreverse full incohérent.")
        classes, class_edges = parse_dot(_read_report(data_dir, job_id, classes_name, _MAX_DOT), "classes")
        packages, package_edges = parse_dot(_read_report(data_dir, job_id, packages_name, _MAX_DOT), "packages")
    except (json.JSONDecodeError, TypeError) as exc:
        raise UmlUnavailable("Manifeste Pyreverse invalide.") from exc
    if not classes or not packages:
        raise UmlUnavailable("Graphe Pyreverse vide.")
    package_ids = set(packages)
    class_data = []
    for name, node in sorted(classes.items()):
        class_data.append({
            **node, "id": "c:" + name, "name": name,
            "module": _module_for(name, package_ids),
            "attributes": node.get("attributes", []), "methods": node.get("methods", []),
        })
    relations = [
        {**edge, "source": prefix + edge["source"], "target": prefix + edge["target"]}
        for prefix, edges in (("c:", class_edges), ("p:", package_edges)) for edge in edges
    ]
    provenance = manifest.get("provenance")
    provenance = provenance if isinstance(provenance, dict) else {}
    sources = []
    raw_sources = provenance.get("sources")
    for item in (raw_sources if isinstance(raw_sources, list) else [])[:16]:
        if not isinstance(item, dict):
            continue
        git = item.get("git") or {}
        fingerprint = item.get("fingerprint") or {}
        if not isinstance(git, dict) or not isinstance(fingerprint, dict):
            continue
        commit, digest = git.get("commit"), fingerprint.get("sha256")
        role = item.get("role")
        sources.append({
            "role": role if isinstance(role, str) and role in {"application", "masterlib"} else "autre",
            "commit": commit if isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40,64}", commit) else None,
            "sha256": digest if isinstance(digest, str) and re.fullmatch(r"[0-9a-f]{64}", digest) else None,
            "dirty": git.get("dirty") if isinstance(git.get("dirty"), bool) else None,
        })
    return {
        "job_id": job_id, "mode": "full", "classes": class_data,
        "packages": [{"id": "p:" + name, "name": name, "declared": node["declared"]}
                     for name, node in sorted(packages.items())],
        "relations": relations, "sources": sources,
        "sources_changed_during_analysis": provenance.get("sources_changed_during_analysis") is True,
    }
