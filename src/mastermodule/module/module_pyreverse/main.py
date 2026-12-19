"""Exécuteur Pyreverse : analyse statique d'un arbre Python local."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager, nullcontext
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __name__ == "__main__" and __package__ in (None, ""):
    from provenance import git_provenance, source_fingerprint, tool_versions
else:
    from mastermodule.module.module_pyreverse.provenance import git_provenance, source_fingerprint, tool_versions


ALLOWED_FORMATS = frozenset({"svg", "dot"})
ALLOWED_MODES = ("quick", "full")
MASTERLIB_PACKAGES = (
    "masterboot", "masterbus", "masterihm", "masterkernel",
    "mastermodule", "masterservice", "masterstruct",
)
EXCLUDED_SOURCE_DIRS = frozenset({
    ".git", ".venv", "venv", "env", "build", "dist", "node_modules",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".tox",
})


def _copy_python_tree(source: Path, destination: Path, *, skip_root_init=False) -> int:
    """Copie les sources Python sans modifier le projet analysé."""
    count = 0
    for directory, subdirectories, files in os.walk(source):
        current = Path(directory)
        subdirectories[:] = sorted(
            name for name in subdirectories
            if name not in EXCLUDED_SOURCE_DIRS and not name.startswith(".")
        )
        for name in subdirectories:
            child = current / name
            if child.is_symlink():
                raise ValueError(f"Lien de dossier non pris en charge en mode full : {child}")
        for name in sorted(files):
            if not name.endswith(".py") or name.startswith("."):
                continue
            original = current / name
            relative = original.relative_to(source)
            if skip_root_init and relative == Path("__init__.py"):
                continue
            if (original.is_symlink() or not original.stem.isidentifier()
                    or any(not part.isidentifier() for part in relative.parts[:-1])):
                raise ValueError(f"Fichier Python non pris en charge en mode full : {original}")
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(original, target)
            count += 1
    return count


@contextmanager
def _full_scope(source_root: Path, output: Path):
    """Prépare un arbre temporaire commun, y compris les modules sans __init__.py."""
    library_root = Path(__file__).resolve().parents[3]
    source_root = source_root.resolve()
    for package in MASTERLIB_PACKAGES:
        if not (library_root / package / "__init__.py").is_file():
            raise FileNotFoundError(f"Paquet MasterLib introuvable : {library_root / package}")
    if source_root != library_root:
        collisions = [name for name in MASTERLIB_PACKAGES
                      if (source_root / name).exists() or (source_root / f"{name}.py").exists()]
        if collisions:
            raise ValueError(f"Noms ambigus avec MasterLib : {', '.join(collisions)}")
    with tempfile.TemporaryDirectory(prefix=".pyreverse-input-", dir=output) as temporary:
        combined = Path(temporary) / "sources"
        combined.mkdir()
        if source_root != library_root:
            if not _copy_python_tree(source_root, combined, skip_root_init=True):
                raise ValueError("Aucun fichier Python dans la source demandée.")
        for package in MASTERLIB_PACKAGES:
            _copy_python_tree(library_root / package, combined / package)
        # Pyreverse parcourt les paquets classiques. Ces marqueurs temporaires
        # rendent également visibles les anciens modules sans __init__.py.
        for directory, _, _ in os.walk(combined, topdown=False):
            current = Path(directory)
            if current != combined and not (current / "__init__.py").exists():
                (current / "__init__.py").write_text("", encoding="utf-8")
        yield combined


def _render_svg_files(dot_files: list[Path], dot_binary: str, deadline: float, *, logger) -> list[Path]:
    """Rend chaque graphe DOT en SVG sans relancer l'analyse du code."""
    rendered = []
    for dot_file in dot_files:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Délai du job dépassé pendant le rendu SVG.")
        svg_file = dot_file.with_suffix(".svg")
        try:
            result = subprocess.run(
                [dot_binary, "-Tsvg", str(dot_file), "-o", str(svg_file)],
                text=True, capture_output=True, timeout=remaining, check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError("Délai du job dépassé pendant le rendu SVG.") from exc
        if result.stderr:
            logger.warning("graphviz: %s", result.stderr.strip())
        if result.returncode != 0:
            diagnostic = (result.stderr or result.stdout or "").strip()[-2000:]
            raise RuntimeError(f"Graphviz a échoué pour {dot_file.name} (code {result.returncode}) : {diagnostic}")
        if not svg_file.is_file() or svg_file.stat().st_size == 0:
            raise RuntimeError(f"Graphviz n'a pas produit le SVG attendu : {svg_file.name}.")
        rendered.append(svg_file)
    return rendered


def execute(payload: dict[str, Any], *, logger) -> dict[str, Any]:
    """Produit les diagrammes de classes et paquets pour un répertoire local."""
    source_value = payload.get("source_path")
    if not isinstance(source_value, str) or not source_value.strip():
        raise ValueError("source_path doit désigner un dossier local.")
    source = Path(source_value).expanduser().resolve(strict=True)
    if not source.is_dir():
        raise ValueError("La source Pyreverse doit être un dossier local.")

    output_value = payload.get("output_directory")
    if not isinstance(output_value, str) or not output_value.strip():
        raise ValueError("Le dossier de sortie du job est absent.")
    output = Path(output_value).expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError(
            "Le dossier de sortie du job doit être vide pour éviter de mélanger les résultats."
        )

    output_format = str(payload.get("format", "svg")).lower()
    if output_format not in ALLOWED_FORMATS:
        raise ValueError(f"Format de diagramme non autorisé : {output_format!r}.")
    mode = payload.get("mode", "quick")
    if mode not in ALLOWED_MODES:
        raise ValueError("mode doit être quick ou full.")
    dot_binary = shutil.which("dot") if mode == "full" or output_format == "svg" else None
    if (mode == "full" or output_format == "svg") and dot_binary is None:
        raise FileNotFoundError(
            "Graphviz (commande dot) doit être installé pour produire un SVG, y compris en mode full."
        )
    generated_format = "dot" if mode == "full" else output_format
    formats = ["dot", "svg"] if mode == "full" else [output_format]
    timeout = int(payload.get("timeout_seconds", 300))
    if not 1 <= timeout <= 1800:
        raise ValueError("timeout_seconds doit être compris entre 1 et 1800.")

    source_root = (source / "src" if (source / "src").is_dir() else source).resolve()
    packages = []
    for child in source_root.iterdir():
        if (not child.is_dir() or child.name in EXCLUDED_SOURCE_DIRS
                or child.name.startswith(".")):
            continue
        has_package = False
        for directory, subdirectories, filenames in os.walk(child):
            subdirectories[:] = [
                name for name in subdirectories
                if name not in EXCLUDED_SOURCE_DIRS and not name.startswith(".")
            ]
            if "__init__.py" in filenames:
                has_package = True
                break
        if has_package:
            packages.append(child.name)
    packages.sort()
    modules = sorted(
        child.stem for child in source_root.glob("*.py")
        if child.name != "__init__.py" and not child.name.startswith(".")
    )
    targets = packages + modules
    if not targets and mode == "quick":
        raise ValueError("Aucun paquet ou module Python n'a été trouvé dans le dossier source.")

    project_name = source.name.replace(" ", "_") or "project"
    roots = [source_root]
    if mode == "full":
        library_root = Path(__file__).resolve().parents[3]
        if library_root != source_root:
            roots.append(library_root)
        project_name += "-full"
        scope = _full_scope(source_root, output)
    else:
        scope = nullcontext(source_root)
    # Les sources originales et l'arbre temporaire sont décrits séparément.
    # En mode full, les marqueurs __init__.py ajoutés à la copie influencent
    # l'empreinte de l'entrée réellement fournie à Pyreverse.
    if mode == "full":
        library_root = Path(__file__).resolve().parents[3]
        source_groups = []
        if source_root != library_root:
            source_groups.append(("application", source_root, None, True))
        source_groups.append((
            "masterlib", library_root,
            [library_root / name for name in MASTERLIB_PACKAGES], False,
        ))
    else:
        selected = [
            source_root / name if (source_root / name).is_dir()
            else source_root / f"{name}.py"
            for name in targets
        ]
        source_groups = [("application", source_root, selected, False)]

    def observe_sources():
        return [
            {
                "role": role,
                "root": str(root),
                "git": git_provenance(root),
                "fingerprint": source_fingerprint(
                    root, selected_paths, EXCLUDED_SOURCE_DIRS,
                    skip_root_init=skip_init,
                ),
            }
            for role, root, selected_paths, skip_init in source_groups
        ]

    sources_before = observe_sources()
    versions = tool_versions(dot_binary)
    logger.info("Analyse Pyreverse démarrée source=%s format=%s mode=%s", source, output_format, mode)
    try:
        with scope as analysis_root:
            if mode == "full":
                analysis_fingerprint = source_fingerprint(
                    analysis_root, None, EXCLUDED_SOURCE_DIRS,
                )
            else:
                analysis_fingerprint = sources_before[0]["fingerprint"]
            if "," in str(analysis_root):
                raise ValueError("Le chemin de la source ne doit pas contenir de virgule.")
            if mode == "full":
                targets = [str(child) for child in sorted(analysis_root.iterdir())]
                extra_options = ["--filter-mode", "ALL", "--module-names", "y",
                                 "--all-ancestors", "--all-associated"]
            else:
                # Chemins explicites même lorsque src/ est absent de sys.path.
                targets = [str(source_root / target) if (source_root / target).is_dir()
                           else str(source_root / f"{target}.py") for target in targets]
                extra_options = []
            command = [
                sys.executable,
                "-c",
                "from pylint import run_pyreverse; run_pyreverse()",
                "--output", generated_format,
                "--output-directory", str(output),
                "--project", project_name,
                "--source-roots", str(analysis_root),
                *extra_options,
                *targets,
            ]
            deadline = time.monotonic() + timeout
            result = subprocess.run(
                command, cwd=analysis_root, text=True, capture_output=True,
                timeout=timeout, check=False,
            )
    except subprocess.TimeoutExpired as exc:
        logger.error("Pyreverse a dépassé le délai de %s secondes.", timeout)
        raise TimeoutError(f"Pyreverse a dépassé le délai de {timeout} secondes.") from exc

    sources_after = observe_sources()
    for line in (result.stdout or "").splitlines():
        logger.info("pyreverse: %s", line)
    for line in (result.stderr or "").splitlines():
        logger.warning("pyreverse: %s", line)
    if result.returncode != 0:
        # Le journal conserve toute la sortie ; MasterBus ne relaie qu'un extrait
        # borné afin que l'appelant puisse diagnostiquer l'échec du job.
        diagnostic_lines = (result.stderr or result.stdout or "").splitlines()
        diagnostic = "\n".join(diagnostic_lines[-12:]).strip()
        if len(diagnostic) > 2000:
            diagnostic = diagnostic[-2000:]
        message = f"Pyreverse s'est terminé avec le code {result.returncode}."
        if diagnostic:
            message = f"{message}\nDiagnostic Pyreverse :\n{diagnostic}"
        raise RuntimeError(
            message
        )

    artifacts = sorted(
        path for path in output.iterdir()
        if path.is_file() and path.suffix.lower() == f".{generated_format}"
    )
    if not artifacts:
        raise RuntimeError("Pyreverse a terminé sans produire de diagramme.")
    if mode == "full":
        artifacts = sorted(artifacts + _render_svg_files(artifacts, dot_binary, deadline, logger=logger))
    artifact_records = [
        {"name": path.name, "path": str(path), "format": path.suffix.lower().lstrip(".")}
        for path in artifacts
    ]
    request_context = payload.get("request_context")
    if not isinstance(request_context, dict):
        request_context = {"origin": "system.manual", "actor_id": "unknown"}
    manifest_path = output / "job_manifest.json"
    manifest = {
        "schema_version": 2,
        "job_id": payload.get("job_id"),
        "module_id": payload.get("module_id", "pyreverse"),
        "command": payload.get("command", "pyreverse.analyze"),
        "request_context": request_context,
        "source_path": str(source),
        "mode": mode,
        "source_roots": [str(root) for root in roots],
        "provenance": {
            "sources": sources_before,
            "analysis_fingerprint": analysis_fingerprint,
            "sources_changed_during_analysis": any(
                before["fingerprint"] != after["fingerprint"]
                or before["git"]["commit"] != after["git"]["commit"]
                for before, after in zip(sources_before, sources_after)
            ),
            "tools": versions,
            "excluded_directories": sorted(EXCLUDED_SOURCE_DIRS),
            "masterlib_packages": list(MASTERLIB_PACKAGES) if mode == "full" else [],
        },
        "format": output_format,
        "formats": formats,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "artifacts": artifact_records,
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    logger.info("Analyse terminée : %s diagramme(s).", len(artifacts))
    return {
        "job_id": payload.get("job_id"),
        "source_path": str(source),
        "mode": mode,
        "format": output_format,
        "formats": formats,
        "request_context": request_context,
        "manifest_path": str(manifest_path),
        "artifacts": artifact_records,
    }


def main(argv=None):
    """CLI autonome ; seules les dépendances Pyreverse/Graphviz sont nécessaires."""
    import argparse
    import logging
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--source", "--source-path", required=True, dest="source_path")
    parser.add_argument("--output", required=True, dest="output_directory", help="Dossier nouveau ou vide")
    parser.add_argument("--mode", choices=ALLOWED_MODES, default="quick")
    parser.add_argument("--format", choices=sorted(ALLOWED_FORMATS), default="svg")
    parser.add_argument("--timeout-seconds", type=int, default=300)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, stream=sys.stderr)
    try:
        result = execute(vars(args), logger=logging.getLogger("pyreverse"))
    except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Pyreverse : {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
