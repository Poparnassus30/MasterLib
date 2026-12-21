"""Generate two independent technical contexts from committed documentation."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

# Direct invocation from a clone needs no installation or running runtime.
if __name__ == "__main__" and __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

import mastercontext
from mastercontext import AIContextBuilder, ContextBuildError


def _source_root():
    """Only the checkout providing the executing module and engine; no search."""
    source = Path(__file__).resolve().parents[3]
    engine = Path(mastercontext.__file__).resolve()
    if source.name != "src" or engine != source / "mastercontext" / "__init__.py":
        raise ContextBuildError(
            "Sources Git de MasterLib indisponibles pour cette installation (checkout requis)."
        )
    return source.parent


def _write_pair(directory, rendered):
    """Exclusive private files; never follow links or overwrite existing artifacts."""
    if not directory.is_absolute() or directory.resolve() != directory or not directory.is_dir():
        raise ContextBuildError("Répertoire de sortie non sûr ou absent.")
    targets = [directory / name for name, _ in rendered]
    if any(path.exists() or path.is_symlink() for path in targets):
        raise ContextBuildError("Un contexte de sortie existe déjà.")
    created = []
    try:
        for path, (_, content) in zip(targets, rendered):
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            created.append(path)
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(content)
    except BaseException:
        for path in created:
            path.unlink(missing_ok=True)
        raise
    return targets


def _generate(app_root, directory, max_chars):
    if type(max_chars) is not int or not 1000 <= max_chars <= 250000:
        raise ContextBuildError("Budget attendu entre 1000 et 250000 caractères par fichier.")
    masterlib_root = _source_root()
    if masterlib_root == app_root.resolve():
        raise ContextBuildError("MasterLib et APP_CORE doivent être deux racines Git distinctes.")
    try:
        masterlib, app = AIContextBuilder().build_separate(
            (masterlib_root, app_root), max_chars=max_chars,
        )
    except ContextBuildError as exc:
        # Keep the error diagnostic (not Git stderr or source contents).
        raise ContextBuildError(f"Contextes non construits : {exc}") from None
    if masterlib.repositories[0].project != "MasterLib":
        raise ContextBuildError("La provenance du dépôt MasterLib n'est pas confirmée.")
    if app.repositories[0].project == "MasterLib":
        raise ContextBuildError("Le manifeste APP_CORE ne désigne pas un projet distinct.")
    rendered = [
        ("context_masterlib.md", masterlib.to_markdown()),
        ("context_app_core.md", app.to_markdown()),
    ]
    outputs = _write_pair(directory, rendered)
    return {
        "artifacts": [
            {
                "name": path.name, "path": str(path), "format": "md",
                "project": ctx.repositories[0].project,
                "commit": ctx.repositories[0].commit,
                "dirty": ctx.repositories[0].dirty,
                "characters": len(content),
                "sections": len(ctx.sections),
                "omitted": len(ctx.omitted),
            }
            for path, ctx, (_, content) in zip(outputs, (masterlib, app), rendered)
        ],
    }


def execute(payload, *, logger):
    """MasterKernel starts the runtime with cwd = its resolved app_root."""
    # The caller cannot supply a repository or destination via the manifest.
    result = _generate(Path.cwd(), Path(payload["output_directory"]), payload["max_chars"])
    logger.info("Deux contextes documentaires générés pour le job %s.", payload["job_id"])
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--app-root", required=True, type=Path, help="Racine Git de l'APP_CORE")
    parser.add_argument("--output", required=True, type=Path, help="Dossier existant, fichiers nouveaux")
    parser.add_argument("--max-chars", type=int, default=65000, help="Budget par contexte Markdown")
    args = parser.parse_args(argv)
    try:
        result = _generate(args.app_root.resolve(), Path(os.path.abspath(args.output)), args.max_chars)
        for artifact in result["artifacts"]:
            print(f"{artifact['path']} — {artifact['characters']} caractères, {artifact['commit']}")
        return 0
    except (ContextBuildError, OSError) as exc:
        print(f"Contextes non générés : {exc}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Génération interrompue.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
