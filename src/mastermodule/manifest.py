"""Contrat déclaratif minimal utilisé par le runtime des modules MasterLib."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json


VALID_EXECUTION_MODES = frozenset({"job", "service"})


@dataclass(frozen=True)
class ModuleManifest:
    """Décrit un module sans importer ni exécuter son code."""

    module_id: str
    name: str
    version: str
    execution_mode: str
    entrypoint: str
    description: str
    capabilities: tuple[str, ...] = ()

    @classmethod
    def load(cls, path: str | Path) -> "ModuleManifest":
        """Charge et valide un manifeste JSON depuis le dépôt MasterLib."""
        manifest_path = Path(path).expanduser().resolve()
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("Le manifeste du module doit être un objet JSON.")
        required = ("module_id", "name", "version", "execution_mode", "entrypoint", "description")
        if any(not isinstance(raw.get(key), str) or not raw[key].strip() for key in required):
            raise ValueError("Un champ obligatoire du manifeste est absent ou invalide.")
        mode = raw["execution_mode"].strip().lower()
        if mode not in VALID_EXECUTION_MODES:
            raise ValueError(f"Mode d'exécution de module invalide : {mode!r}.")
        capabilities = raw.get("capabilities", [])
        if not isinstance(capabilities, list) or any(not isinstance(item, str) for item in capabilities):
            raise ValueError("Les capacités du module doivent être une liste de chaînes.")
        entrypoint = Path(raw["entrypoint"])
        if entrypoint.is_absolute() or ".." in entrypoint.parts:
            raise ValueError("Le point d'entrée doit rester dans le dossier du module.")
        return cls(
            module_id=raw["module_id"].strip(),
            name=raw["name"].strip(),
            version=raw["version"].strip(),
            execution_mode=mode,
            entrypoint=entrypoint.as_posix(),
            description=raw["description"].strip(),
            capabilities=tuple(capabilities),
        )
