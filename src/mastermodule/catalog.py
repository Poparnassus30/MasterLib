"""Catalogue déclaratif des modules que le runtime peut réellement lancer."""

from __future__ import annotations

from pathlib import Path

from mastermodule.manifest import ModuleManifest


class ModuleCatalog:
    """Découvre les manifestes sans importer les modules ni modifier la configuration."""

    def __init__(self, modules_root: str | Path) -> None:
        self.modules_root = Path(modules_root).resolve()

    def discover(self) -> dict[str, tuple[ModuleManifest, Path]]:
        """Retourne les modules déclarés par un manifeste JSON valide."""
        modules: dict[str, tuple[ModuleManifest, Path]] = {}
        if not self.modules_root.is_dir():
            return modules
        for manifest_path in sorted(self.modules_root.glob("*/manifest.json")):
            manifest = ModuleManifest.load(manifest_path)
            if manifest.module_id in modules:
                raise ValueError(f"Identifiant de module dupliqué : {manifest.module_id}.")
            modules[manifest.module_id] = (manifest, manifest_path.parent.resolve())
        return modules
