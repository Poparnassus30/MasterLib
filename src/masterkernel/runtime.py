# masterstruct/runtime.py
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from .paths import build_paths, Paths
from .system.system import System
from .kernel.masterkernel import Kernel
from masterservice.errors.codes import ErrorCodes


@dataclass
class Context:
    app_core: Any
    paths: Paths
    system: System


def run(
    app_core: Any,
    *,
    app_name: Optional[str] = None,
    app_root: Optional[str] = None,
    paths_mode: str = "auto",
) -> int:
    name = app_name or getattr(app_core, "name", None) or app_core.__class__.__name__
    paths = build_paths(name, app_root=app_root, mode=paths_mode)

    system = None
    try:
        system = System(app_name=name, paths=paths)  # configure logger/config/registre
        ctx = Context(app_core=app_core, paths=paths, system=system)
        kernel = Kernel(ctx)
        return kernel.run()
    except Exception as exc:
        if system is not None and getattr(system, "errors", None):
            system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_STARTUP_FAILED,
                component="masterkernel.runtime",
                operation="run",
                context={"app_name": name, "app_root": app_root},
            )
        raise

def main(argv: Optional[list[str]] = None) -> int:
    """
    Point d’entrée CLI de masterkernel.
    Permet: python -m masterkernel.runtime --project-root <path>
    """
    import argparse

    p = argparse.ArgumentParser(prog="masterkernel")
    p.add_argument("--project-root", default=".", help="Racine du projet (workspace)")
    p.add_argument("--app-name", default=None, help="Nom logique de l'app (sinon déduit)")
    p.add_argument("--paths-mode", default="auto", choices=["auto", "local", "xdg"], help="Mode de Paths")
    args = p.parse_args(argv)

    project_root = Path(args.project_root).expanduser().resolve()
    app_entrypoint = project_root / "src" / "app.py"

    class DefaultAppCore:
        """Décrit l'application du projet sans l'importer dans le processus noyau."""
        name = args.app_name or "masterkernel"
        # Le noyau lance ce point d'entrée comme processus enfant supervisé.
        entrypoint = app_entrypoint if app_entrypoint.is_file() else None

    return run(
        DefaultAppCore(),
        app_name=args.app_name or "masterkernel",
        app_root=str(project_root),
        paths_mode=args.paths_mode,
    )


if __name__ == "__main__":
    raise SystemExit(main())

