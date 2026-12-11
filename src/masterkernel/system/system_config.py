# -*- coding: utf-8 -*-
"""
ManagerConfig
- Charge config/config.ini
- Auto-bootstrap si absent
- Les paramètres d’instance sont conservés par le registre, pas dans config.ini
- Ajoute un header de version par défaut en commentaire en tête de fichier
"""

from __future__ import annotations

import os
import sys
import time
import logging
from datetime import datetime, timezone
from configparser import ConfigParser
from typing import Optional
from masterservice.errors.codes import ErrorCodes


class ManagerConfig:
    DEFAULT_CONFIG_VERSION = "1.0"
    HEADER_MARKER = "MASTERLIB_DEFAULT_CONFIG_VERSION"

    def __init__(self, base_path: str, system=None, logger=None):
        self.system = system
        self.base_path = base_path
        self.logger = logger or logging.getLogger("System.Config")

        self._chemin_config = self.chemin_absolu("config_ini")
        self._last_config_mtime = None
        self.auto_save = True

        # 1) S'assure que config.ini existe (bootstrap)
        self._ensure_config_file()

        # 2) Ajoute un header de version (commentaire) si absent
        self._ensure_header()

        # 3) Charge la config en mémoire. Un éventuel ancien UUID est conservé
        # temporairement pour migrer les installations déjà existantes vers le registre.
        self.config = self.charger_config()
        self.legacy_node_uuid = self.get("node", "uuid", fallback=None)

        # 5) Base path peut être surchargé par config.ini (optionnel)
        self.base_path = self.config.get("system", "app_path", fallback=self.base_path)
        self.logger.info(f"🔧 System init  base_path : {self.base_path}")

        # 6) Python de l'environnement virtuel
        self.venv_path = self.config.get("system", "venv_path", fallback="") or self._detect_venv_path()
        self.python_path = (
            os.path.join(self.venv_path, "bin", "python")
            if self.venv_path else sys.executable
        )


    def supprimer_uuid_historique(self) -> None:
        """Retire l'ancien [node].uuid après sa migration réussie vers le registre."""
        path = self._chemin_config
        with open(path, "r", encoding="utf-8") as source:
            lines = source.readlines()

        in_node = False
        removed = False
        kept = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                in_node = stripped[1:-1].strip().lower() == "node"
            if in_node and "=" in line:
                key = line.split("=", 1)[0].strip().lower()
                if key == "uuid":
                    removed = True
                    continue
            kept.append(line)

        if removed:
            with open(path, "w", encoding="utf-8") as target:
                target.writelines(kept)
            self.config = self.charger_config()
            self.legacy_node_uuid = None
            self.logger.info("🆔 Ancien UUID retiré de config.ini après migration vers le registre.")

    def get_python_path(self) -> str:
        venv_path = self.get("system", "venv_path", fallback="") or self._detect_venv_path()
        # Sans venv explicite, réutilise l'interpréteur qui exécute MasterKernel.
        # Ainsi les processus enfants partagent les dépendances installées avec MasterLib.
        return os.path.join(venv_path, "bin", "python") if venv_path else sys.executable

    def get(self, section, option, fallback=None):
        return self.config.get(section, option, fallback=fallback)

    # ---------------------------------------------------------------------
    # Bootstrapping config.ini
    def _ensure_config_file(self) -> None:
        """Crée config/config.ini si absent.
        - Priorité : config/config_default.ini ou config/config_defaut.ini si présent
        - Sinon : crée un minimal fonctionnel (system + metier).
        """
        config_path = self._chemin_config
        config_dir = os.path.dirname(config_path)
        os.makedirs(config_dir, exist_ok=True)

        if os.path.exists(config_path):
            return

        template = self._find_template()
        if template:
            with open(template, "r", encoding="utf-8") as src, open(config_path, "w", encoding="utf-8") as dst:
                dst.write(src.read())
            self.logger.info(f"🧩 config.ini généré depuis template : {template}")
        else:
            venv_path = self._detect_venv_path()
            minimal = self._minimal_config_text(app_path=self.base_path, venv_path=venv_path)
            with open(config_path, "w", encoding="utf-8") as f:
                f.write(minimal)
            self.logger.info(f"🧩 config.ini créé (minimal) : {config_path}")

    def _find_template(self) -> Optional[str]:
        candidates = [
            os.path.join(self.base_path, "config", "config_default.ini"),
            os.path.join(self.base_path, "config", "config_defaut.ini"),
        ]
        for p in candidates:
            if os.path.exists(p):
                return p
        return None

    def _minimal_config_text(self, app_path: str, venv_path: str) -> str:
        header = self._header_text()
        return (
            header
            + "\n"
            + "[system]\n"
            + f"app_path = {app_path}\n"
            + (f"venv_path = {venv_path}\n" if venv_path else "venv_path =\n")
            + "\n"
            + "[metier]\n"
            + "; paramètres spécifiques au programme métier (ex: caméra, UI, robot, etc.)\n"
        )

    def _detect_venv_path(self) -> str:
        # 1) env var (le plus fiable si start.sh active bien le venv)
        env = os.environ.get("VIRTUAL_ENV")
        if env and os.path.isdir(env):
            return env

        # 2) dossiers standards
        for candidate in (".venv", "venv"):
            p = os.path.join(self.base_path, candidate)
            if os.path.isdir(p):
                return p
        return ""

    # ---------------------------------------------------------------------
    # Header version (commentaire en tête)
    def _header_text(self) -> str:
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        return (
            f"; {self.HEADER_MARKER}={self.DEFAULT_CONFIG_VERSION}\n"
            f"; generated_utc={now}\n"
            "; note: ce fichier contient les paramètres de l’application; l’identité est gérée par le registre\n"
        )

    def _ensure_header(self) -> None:
        path = self._chemin_config
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except FileNotFoundError:
            return

        if self.HEADER_MARKER in content[:300]:
            return  # déjà présent (on check juste le début)

        header = self._header_text() + "\n"
        with open(path, "w", encoding="utf-8") as f:
            f.write(header + content)
        self.logger.info("📝 Header version ajouté en tête de config.ini")

    # ---------------------------------------------------------------------
    # Chargement / rechargement
    def charger_config(self):
        config = ConfigParser()
        chemin_config = self._chemin_config

        if not os.path.exists(chemin_config):
            self._ensure_config_file()

        config.read(chemin_config)
        self._last_config_mtime = os.path.getmtime(chemin_config)

        self.logger.info(f"🗂️ Configuration chargée depuis : {chemin_config}")
        return config

    def config_modifiee_depuis_derniere_lecture(self):
        mtime = os.path.getmtime(self._chemin_config)
        if mtime != self._last_config_mtime:
            self._last_config_mtime = mtime
            return True
        return False

    def recharger_config(self):
        self.config.read(self._chemin_config)
        if self.logger:
            self.logger.info("🔁 Fichier de configuration rechargé.")

    def controle_maj_configuration(self, noyau_ref, stop_event=None):
        def push_config_status_to_registre(status: str, state: str = None, error: str = None):
            """Miroir snapshot dans le registre pour Rich (évite de dépendre de variables volatiles)."""
            try:
                entries = noyau_ref.system.registre.get_by_name("config")
                if not entries:
                    return
                cfg = entries[0]

                # évite d'écrire si rien n'a changé
                if cfg.meta.get("status") == status and (state is None or cfg.state == state) and error is None:
                    return

                previous_state = cfg.state
                status_changed = cfg.meta.get("status") != status
                cfg.meta["status"] = status
                if error:
                    cfg.last_error = error
                if state:
                    cfg.set_state(state)
                    # Le statut de configuration est exposé via kernel.status.
                    # Signale son changement même si l'état RUNNING reste identique.
                    if status_changed and previous_state == state:
                        cfg.touch()
                else:
                    cfg.touch()
            except Exception as exc:
                # pas de crash du watcher si le registre n'est pas prêt
                if getattr(noyau_ref.system, "errors", None):
                    noyau_ref.system.errors.report(
                        exc,
                        code=ErrorCodes.KERNEL_CONFIG_STATUS_MIRROR_FAILED,
                        component="masterkernel.config",
                        operation="mirror_status",
                        severity="warning",
                    )

        while stop_event is None or not stop_event.is_set():
            try:
                if self.config_modifiee_depuis_derniere_lecture():
                    noyau_ref.status_update_config = "Changement de config en cours"
                    push_config_status_to_registre("Changement de config en cours", state="RUNNING")

                    self.logger.info("🔄 Changement détecté dans config.ini, rechargement...")
                    self.recharger_config()

                    noyau_ref.status_update_config = "Mis à jour terminée"
                    push_config_status_to_registre("Mis à jour terminée", state="RUNNING")
                else:
                    noyau_ref.status_update_config = "RAS"
                    push_config_status_to_registre("RAS", state="RUNNING")

            except Exception as e:
                noyau_ref.status_update_config = f"Erreur de mise à jour : {e}"
                push_config_status_to_registre(f"Erreur de mise à jour : {e}", state="CRASHED", error=str(e))
                entries = noyau_ref.system.registre.get_by_name("config")
                noyau_ref.system.errors.report(
                    e,
                    code=ErrorCodes.KERNEL_CONFIG_RELOAD_FAILED,
                    component="masterkernel.config",
                    operation="reload",
                    entry=entries[0] if entries else None,
                    state="CRASHED",
                    context={"config_path": self._chemin_config},
                )

            if stop_event is None:
                time.sleep(5)
            elif stop_event.wait(5):
                break



    # ---------------------------------------------------------------------
    # Ecriture (ConfigParser ne préserve pas les commentaires internes)
    def set_valeur(self, section: str, key: str, value: str):
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, key, str(value))
        if self.auto_save:
            self.sauvegarder()

    def sauvegarder(self):
        header = ""
        try:
            with open(self._chemin_config, "r", encoding="utf-8") as f:
                existing = f.read()
            if self.HEADER_MARKER in existing[:500]:
                head_lines = []
                for line in existing.splitlines(True):
                    if line.strip().startswith("["):
                        break
                    head_lines.append(line)
                header = "".join(head_lines).rstrip() + "\n\n"
        except Exception as exc:
            if self.system and getattr(self.system, "errors", None):
                self.system.errors.report(
                    exc,
                    code=ErrorCodes.KERNEL_CONFIG_READ_FAILED,
                    component="masterkernel.config",
                    operation="read_existing_header",
                    severity="warning",
                    context={"config_path": self._chemin_config},
                )
            header = self._header_text() + "\n"

        from io import StringIO
        buf = StringIO()
        self.config.write(buf)
        body = buf.getvalue()

        try:
            with open(self._chemin_config, "w", encoding="utf-8") as f:
                f.write(header + body)
            self._ensure_header()
        except Exception as exc:
            if self.system and getattr(self.system, "errors", None):
                self.system.errors.report(
                    exc,
                    code=ErrorCodes.KERNEL_CONFIG_SAVE_FAILED,
                    component="masterkernel.config",
                    operation="save",
                    context={"config_path": self._chemin_config},
                )
            raise

        if self.logger:
            self.logger.info("💾 Fichier de configuration sauvegardé.")

    def chemin_absolu(self, element: str) -> str:
        mapping = {
            "config_ini": os.path.join(self.base_path, "config", "config.ini"),
            "log": os.path.join(self.base_path, "logs", "MasterApp.log"),
            "selecteur": os.path.join(self.base_path, "modules", "selecteur.py"),
            "system": os.path.join(self.base_path, "system", "system.py"),
            "modules": os.path.join(self.base_path, "modules"),
            "network": os.path.join(self.base_path, "network"),
            "registre_json": os.path.join(self.base_path, "config", "registre_json.json"),
            "core": os.path.join(self.base_path, "core"),
            "console_management": os.path.join(self.base_path, "core", "console_management.py"),
        }

        if element not in mapping:
            raise ValueError(f"Élément inconnu dans chemin_absolu(): {element}")

        return mapping[element]

    def chemin_module(self, nom_module):
        return os.path.abspath(os.path.join(self.base_path, "modules", f"{nom_module}.py"))
