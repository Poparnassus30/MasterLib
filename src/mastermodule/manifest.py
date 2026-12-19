"""Contrat déclaratif de catalogue et de commandes, sans import de module."""
from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
from typing import Any

VALID_EXECUTION_MODES = frozenset({"job", "service"})
BUILTIN_COMMANDS = frozenset({"start", "status", "stop", "reboot", "update", "upgrade",
                              "monitor", "web", "init", "help"})
_RESERVED_ARGUMENTS = frozenset({"job_id", "module_id", "command", "output_directory",
    "request_context", "request_id", "timeout_seconds", "project_root", "project_name", "help"})
_RESERVED_FLAGS = frozenset({"--" + name.replace("_", "-") for name in _RESERVED_ARGUMENTS}) | {"-h"}
_ID = re.compile(r"[a-z][a-z0-9_-]{0,63}\Z")
_ARG = re.compile(r"[a-z][a-z0-9_]{0,63}\Z")
_FLAG = re.compile(r"--[a-z][a-z0-9-]{0,63}\Z")
_COMMAND = re.compile(r"[a-z][a-z0-9_.-]{0,127}\Z")
_TYPES = {"string", "integer", "number", "directory", "file", "boolean"}
_MISSING = object()


def _text(raw, key):
    value = raw.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Champ {key} obligatoire et non vide.")
    return value.strip()


def _bool(raw, key, default=False):
    value = raw.get(key, default)
    if type(value) is not bool:
        raise ValueError(f"{key} doit être un booléen.")
    return value


def _unique_json(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Clé JSON dupliquée : {key}.")
        result[key] = value
    return result


def validate_timeout(value=300):
    if type(value) is not int or not 1 <= value <= 1800:
        raise ValueError("timeout_seconds doit être un entier de 1 à 1800.")
    return value


@dataclass(frozen=True)
class ArgumentSpec:
    name: str
    flags: tuple[str, ...]
    type: str
    help: str
    required: bool
    repeatable: bool
    default: Any
    choices: tuple[Any, ...]
    minimum: int | float | None = None
    maximum: int | float | None = None
    pattern: str | None = None
    lowercase: bool = False

    @classmethod
    def load(cls, raw):
        if not isinstance(raw, dict) or set(raw) - {"name", "flags", "type", "help", "required", "repeatable", "default", "choices", "minimum", "maximum", "pattern", "lowercase"}:
            raise ValueError("Spécification d’argument inconnue ou invalide.")
        name, kind = _text(raw, "name"), _text(raw, "type")
        if not _ARG.fullmatch(name) or name in _RESERVED_ARGUMENTS or kind not in _TYPES:
            raise ValueError(f"Nom ou type d’argument invalide : {name!r}.")
        flags = raw.get("flags", ["--" + name.replace("_", "-")])
        if (not isinstance(flags, list) or not flags or any(not isinstance(f, str) or not _FLAG.fullmatch(f) or f in _RESERVED_FLAGS for f in flags) or len(set(flags)) != len(flags)):
            raise ValueError(f"Options invalides ou réservées pour {name}.")
        required, repeatable = _bool(raw, "required"), _bool(raw, "repeatable")
        lowercase = _bool(raw, "lowercase")
        if lowercase and kind != "string":
            raise ValueError("lowercase nécessite une chaîne.")
        if kind == "boolean" and repeatable:
            raise ValueError("Un booléen ne peut pas être répétable.")
        if required and "default" in raw:
            raise ValueError("Un argument obligatoire ne peut avoir de valeur par défaut.")
        choices = raw.get("choices", [])
        if not isinstance(choices, list) or (choices and kind in {"directory", "file", "boolean"}):
            raise ValueError("choices invalide.")
        minimum, maximum = raw.get("minimum"), raw.get("maximum")
        for bound in (minimum, maximum):
            if bound is not None and (kind not in {"integer", "number"} or type(bound) not in {int, float} or not math.isfinite(bound)):
                raise ValueError("Borne numérique invalide.")
        if minimum is not None and maximum is not None and minimum > maximum:
            raise ValueError("Bornes inversées.")
        pattern = raw.get("pattern")
        if pattern is not None and (kind != "string" or not isinstance(pattern, str) or len(pattern) > 256):
            raise ValueError("Motif d’argument invalide.")
        if pattern is not None:
            re.compile(pattern)
        default = raw.get("default", _MISSING)
        spec = cls(name, tuple(flags), kind, _text(raw, "help"), required,
                   repeatable, default, tuple(choices), minimum, maximum, pattern, lowercase)
        for choice in choices:
            spec._scalar(choice, check_choices=False)
        if default is not _MISSING:
            # Ne jamais résoudre un chemin dépendant de l'environnement au chargement du catalogue.
            if kind in {"directory", "file"} and default != []:
                raise ValueError("Une valeur par défaut de chemin n’est pas admise.")
            spec.validate(default)
        return spec

    def _scalar(self, value, *, check_choices=True):
        if self.type in {"string", "directory", "file"}:
            if not isinstance(value, str) or not value.strip() or len(value) > 4096:
                raise ValueError(f"{self.name} doit être une chaîne non vide (4096 caractères max).")
            if self.lowercase:
                value = value.lower()
            if self.pattern and not re.fullmatch(self.pattern, value):
                raise ValueError(f"{self.name} ne correspond pas au motif déclaré.")
            if self.type in {"directory", "file"}:
                path = Path(value).expanduser().resolve(strict=True)
                if not (path.is_dir() if self.type == "directory" else path.is_file()):
                    raise ValueError(f"{self.name} ne désigne pas le type de chemin attendu.")
                value = str(path)
        elif self.type == "integer":
            if type(value) is not int:
                raise ValueError(f"{self.name} doit être un entier.")
        elif self.type == "number":
            if type(value) not in {int, float} or not math.isfinite(value):
                raise ValueError(f"{self.name} doit être un nombre fini.")
        elif self.type == "boolean" and type(value) is not bool:
            raise ValueError(f"{self.name} doit être un booléen.")
        if (self.minimum is not None and value < self.minimum
                or self.maximum is not None and value > self.maximum):
            raise ValueError(f"{self.name} hors des bornes déclarées.")
        if check_choices and self.choices and value not in self.choices:
            raise ValueError(f"{self.name} hors des valeurs déclarées.")
        return value

    def validate(self, value):
        if self.repeatable:
            if not isinstance(value, list) or len(value) > 128 or self.required and not value:
                raise ValueError(f"{self.name} doit être une liste valide (128 éléments max).")
            return [self._scalar(item) for item in value]
        return self._scalar(value)

    def add_cli_argument(self, parser):
        import argparse
        kwargs = dict(dest=self.name, help=self.help, required=self.required, default=argparse.SUPPRESS)
        if self.type == "boolean":
            kwargs["action"] = argparse.BooleanOptionalAction
        else:
            kwargs["type"] = {"integer": int, "number": float}.get(self.type, str)
            if self.repeatable:
                kwargs["action"] = "append"
            if self.choices:
                kwargs["choices"] = self.choices
        if self.default is not _MISSING:
            kwargs["help"] += f" (défaut : {self.default})"
        if self.minimum is not None or self.maximum is not None:
            kwargs["help"] += f" (bornes : {self.minimum} à {self.maximum})"
        parser.add_argument(*self.flags, **kwargs)


@dataclass(frozen=True)
class CommandSpec:
    name: str
    description: str
    arguments: tuple[ArgumentSpec, ...]
    copy_artifacts: bool = False

    @classmethod
    def load(cls, raw):
        if not isinstance(raw, dict) or set(raw) - {"name", "description", "arguments", "copy_artifacts"}:
            raise ValueError("Commande déclarative invalide.")
        name = _text(raw, "name")
        if not _COMMAND.fullmatch(name):
            raise ValueError("Nom de commande invalide.")
        arguments = raw.get("arguments", [])
        if not isinstance(arguments, list):
            raise ValueError("arguments doit être une liste.")
        specs = tuple(ArgumentSpec.load(arg) for arg in arguments)
        names = [arg.name for arg in specs]
        flags = [flag for arg in specs for flag in arg.flags + tuple("--no-" + f[2:] for f in arg.flags if arg.type == "boolean")]
        if len(set(names)) != len(names) or len(set(flags)) != len(flags) or set(flags) & _RESERVED_FLAGS:
            raise ValueError("Argument ou option dupliqué/réservé.")
        return cls(name, _text(raw, "description"), specs, _bool(raw, "copy_artifacts"))

    def validate_arguments(self, raw):
        if not isinstance(raw, dict):
            raise ValueError("arguments doit être un objet.")
        unknown = set(raw) - {arg.name for arg in self.arguments} - {"timeout_seconds"}
        if unknown:
            raise ValueError("Paramètres inconnus ou réservés.")
        normalized = {"timeout_seconds": validate_timeout(raw.get("timeout_seconds", 300))}
        for arg in self.arguments:
            value = raw.get(arg.name, arg.default)
            if value is _MISSING:
                if arg.required:
                    raise ValueError(f"Paramètre obligatoire : {arg.name}.")
                continue
            normalized[arg.name] = arg.validate(value)
        return normalized


@dataclass(frozen=True)
class ModuleManifest:
    module_id: str
    name: str
    version: str
    execution_mode: str
    entrypoint: str
    description: str
    capabilities: tuple[str, ...] = ()
    schema_version: int | None = None
    commands: tuple[CommandSpec, ...] = ()
    default_command: str | None = None

    @property
    def job_available(self):
        return self.schema_version == 1 and self.execution_mode == "job" and bool(self.commands)

    def command(self, name):
        if not self.job_available:
            raise ValueError("Module non admis pour les jobs.")
        command = next((item for item in self.commands if item.name == name), None)
        if command is None:
            raise ValueError("Commande non prise en charge par ce module.")
        return command

    @classmethod
    def load(cls, path: str | Path) -> "ModuleManifest":
        manifest_path = Path(path).expanduser().resolve()
        raw = json.loads(manifest_path.read_text(encoding="utf-8"), object_pairs_hook=_unique_json)
        if not isinstance(raw, dict):
            raise ValueError("Le manifeste du module doit être un objet JSON.")
        module_id, mode = _text(raw, "module_id"), _text(raw, "execution_mode").lower()
        if not _ID.fullmatch(module_id) or module_id in BUILTIN_COMMANDS:
            raise ValueError("Identifiant de module invalide ou réservé.")
        if mode not in VALID_EXECUTION_MODES:
            raise ValueError("Mode d’exécution invalide.")
        capabilities = raw.get("capabilities", [])
        if not isinstance(capabilities, list) or any(not isinstance(item, str) for item in capabilities):
            raise ValueError("Les capacités doivent être une liste de chaînes.")
        entrypoint = Path(_text(raw, "entrypoint"))
        if entrypoint.is_absolute() or ".." in entrypoint.parts:
            raise ValueError("Le point d’entrée doit rester dans le dossier du module.")
        entry = (manifest_path.parent / entrypoint).resolve()
        if manifest_path.parent not in entry.parents or not entry.is_file() or entry.suffix != '.py':
            raise ValueError("Point d’entrée Python absent ou hors du module.")
        schema = raw.get("schema_version")
        if schema is not None and (type(schema) is not int or schema != 1):
            raise ValueError("Version de manifeste non supportée.")
        commands = raw.get("commands", [])
        if not isinstance(commands, list) or commands and schema != 1:
            raise ValueError("Les commandes nécessitent le schéma versionné 1.")
        if schema == 1 and set(raw) - {"module_id", "name", "version", "execution_mode", "entrypoint", "description", "capabilities", "schema_version", "commands", "default_command"}:
            raise ValueError("Champ de manifeste inconnu.")
        specs = tuple(CommandSpec.load(item) for item in commands)
        names = [command.name for command in specs]
        default = raw.get("default_command")
        if len(set(names)) != len(names) or default is not None and default not in names:
            raise ValueError("Commande dupliquée ou commande par défaut inconnue.")
        return cls(module_id, _text(raw, "name"), _text(raw, "version"), mode,
                   entrypoint.as_posix(), _text(raw, "description"), tuple(capabilities), schema, specs, default)
