"""Provenance des sources et des outils utilisés par un job Pyreverse."""

from __future__ import annotations

import hashlib
from importlib.metadata import PackageNotFoundError, version
import os
from pathlib import Path
import shutil
from subprocess import TimeoutExpired, run
import sys
from typing import Iterable


def _git(root: Path, *args: str) -> str | None:
    executable = shutil.which("git")
    if executable is None:
        return None
    try:
        result = run(
            [executable, "--no-optional-locks", "-C", str(root), *args],
            capture_output=True, text=True, timeout=5, check=False,
        )
    except (OSError, TimeoutExpired, UnicodeError):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def git_provenance(root: Path) -> dict:
    """Décrit l'état du dépôt entier contenant les sources, si accessible."""
    top = _git(root, "rev-parse", "--show-toplevel")
    if not top:
        return {"available": False, "commit": None, "dirty": None, "untracked": None}
    top_path = Path(top).resolve()
    # Un environnement installé dans un autre dépôt ne porte pas la révision
    # de ce dépôt. Accepter le dépôt racine ou son répertoire src conventionnel.
    if top_path != root and top_path / "src" != root:
        return {"available": False, "commit": None, "dirty": None, "untracked": None}
    commit = _git(root, "rev-parse", "--verify", "HEAD")
    status = _git(root, "status", "--porcelain=v1", "--no-renames", "--untracked-files=normal")
    if commit is None or status is None:
        return {"available": False, "commit": commit, "dirty": None, "untracked": None}
    lines = status.splitlines()
    return {
        "available": True,
        "commit": commit,
        "dirty": any(not line.startswith("??") for line in lines),
        "untracked": any(line.startswith("??") for line in lines),
    }


def source_fingerprint(
    root: Path, targets: Iterable[Path] | None, excluded: frozenset[str],
    *, skip_root_init: bool = False,
) -> dict:
    """Empreinte des chemins relatifs et octets Python du périmètre sélectionné."""
    files: set[Path] = set()
    skipped: set[str] = set()

    def record_skip(path: Path) -> None:
        skipped.add(path.relative_to(root).as_posix())

    def on_error(error: OSError) -> None:
        path = Path(error.filename) if error.filename else root
        try:
            record_skip(path)
        except ValueError:
            skipped.add(".")

    for target in ([root] if targets is None else targets):
        if target.is_symlink():
            record_skip(target)
            continue
        if target.is_file():
            candidates = [target]
        elif target.is_dir():
            candidates = []
            for directory, subdirs, names in os.walk(target, onerror=on_error):
                current = Path(directory)
                for name in list(subdirs):
                    child = current / name
                    if name not in excluded and not name.startswith(".") and child.is_symlink():
                        record_skip(child)
                subdirs[:] = sorted(
                    name for name in subdirs
                    if name not in excluded and not name.startswith(".")
                    and not (current / name).is_symlink()
                )
                candidates.extend(current / name for name in names)
        else:
            record_skip(target)
            continue
        for path in candidates:
            if path.suffix != ".py" or path.name.startswith("."):
                continue
            if skip_root_init and path == root / "__init__.py":
                continue
            if path.is_symlink():
                record_skip(path)
            else:
                files.add(path)

    digest = hashlib.sha256()
    count = 0
    for path in sorted(files, key=lambda p: p.relative_to(root).as_posix()):
        file_hash = hashlib.sha256()
        try:
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    file_hash.update(chunk)
        except OSError:
            record_skip(path)
            continue
        digest.update(os.fsencode(path.relative_to(root).as_posix()))
        digest.update(b"\0")
        digest.update(file_hash.digest())
        count += 1
    return {
        "sha256": digest.hexdigest(),
        "python_files": count,
        "complete": not skipped,
        "skipped": sorted(skipped),
    }


def tool_versions(dot_binary: str | None) -> dict:
    """Versions locales observées, sans installation ni accès réseau."""
    try:
        pylint_version = version("pylint")
    except PackageNotFoundError:
        pylint_version = None
    graphviz_version = None
    if dot_binary:
        try:
            result = run(
                [dot_binary, "-V"], capture_output=True, text=True,
                timeout=5, check=False,
            )
            if result.returncode == 0:
                graphviz_version = (result.stderr or result.stdout).strip() or None
        except (OSError, TimeoutExpired, UnicodeError):
            pass
    return {
        "python": sys.version.split()[0],
        "pylint": pylint_version,
        "graphviz": graphviz_version,
    }
