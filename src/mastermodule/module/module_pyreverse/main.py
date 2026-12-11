"""Exécuteur Pyreverse : analyse statique d'un arbre Python local."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


ALLOWED_FORMATS = frozenset({"svg", "dot"})
EXCLUDED_SOURCE_DIRS = frozenset({
    ".git", ".venv", "venv", "env", "build", "dist", "node_modules",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".tox",
})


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

    output_format = str(payload.get("format", "svg")).lower()
    if output_format not in ALLOWED_FORMATS:
        raise ValueError(f"Format de diagramme non autorisé : {output_format!r}.")
    if output_format == "svg" and shutil.which("dot") is None:
        raise FileNotFoundError(
            "Graphviz (commande dot) doit être installé pour produire un SVG."
        )
    timeout = int(payload.get("timeout_seconds", 300))
    if not 1 <= timeout <= 1800:
        raise ValueError("timeout_seconds doit être compris entre 1 et 1800.")

    source_root = source / "src" if (source / "src").is_dir() else source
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
    if not targets:
        raise ValueError("Aucun paquet ou module Python n'a été trouvé dans le dossier source.")

    project_name = source.name.replace(" ", "_") or "project"
    command = [
        sys.executable,
        "-c",
        "from pylint import run_pyreverse; run_pyreverse()",
        "--output", output_format,
        "--output-directory", str(output),
        "--project", project_name,
        "--source-roots", str(source_root),
        *targets,
    ]
    logger.info("Analyse Pyreverse démarrée source=%s format=%s", source, output_format)
    try:
        result = subprocess.run(
            command, cwd=source, text=True, capture_output=True,
            timeout=timeout, check=False,
        )
    except subprocess.TimeoutExpired as exc:
        logger.error("Pyreverse a dépassé le délai de %s secondes.", timeout)
        raise TimeoutError(f"Pyreverse a dépassé le délai de {timeout} secondes.") from exc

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
        if path.is_file() and path.suffix.lower() == f".{output_format}"
    )
    if not artifacts:
        raise RuntimeError("Pyreverse a terminé sans produire de diagramme.")
    logger.info("Analyse terminée : %s diagramme(s).", len(artifacts))
    return {
        "source_path": str(source),
        "format": output_format,
        "artifacts": [
            {"name": path.name, "path": str(path), "format": output_format}
            for path in artifacts
        ],
    }
