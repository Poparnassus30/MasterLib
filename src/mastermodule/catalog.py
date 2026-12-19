"""Catalogue déclaratif : isoler les manifestes invalides sans importer leur code."""
from __future__ import annotations
from pathlib import Path
import re
from mastermodule.manifest import ModuleManifest


class ModuleCatalog:
    def __init__(self, modules_root: str | Path) -> None:
        self.modules_root = Path(modules_root).resolve()
        self.errors: list[str] = []

    @classmethod
    def installed(cls):
        """Catalogue local de la même installation que le client ou le Kernel."""
        return cls(Path(__file__).resolve().parent / "module")

    def discover(self) -> dict[str, tuple[ModuleManifest, Path]]:
        self.errors = []
        candidates = []
        for path in sorted(self.modules_root.glob("*/manifest.json")):
            try:
                if path.is_symlink() or path.parent.is_symlink() or path.resolve().parent.parent != self.modules_root:
                    raise ValueError("Manifeste hors du dossier des modules.")
                manifest = ModuleManifest.load(path)
                candidates.append((manifest, path.parent.resolve()))
            except (OSError, ValueError, TypeError, OverflowError, RuntimeError, re.error) as exc:
                self.errors.append(f"{path.parent.name} : {exc}")
        modules = {}
        for manifest, directory in candidates:
            if sum(item.module_id == manifest.module_id or item.name == manifest.name for item, _ in candidates) > 1:
                self.errors.append(f"{directory.name} : identifiant ou nom dupliqué ({manifest.module_id}).")
                continue
            modules[manifest.module_id] = (manifest, directory)
        return modules
