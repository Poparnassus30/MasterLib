"""Configuration des journaux des modules, centralisée par MasterLib."""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import re


_SAFE_ID = re.compile(r"[^A-Za-z0-9_.-]+")


class ModuleLogManager:
    """Crée un logger de module dans l'espace de logs du projet hôte."""

    @staticmethod
    def create_logger(
        module_id: str,
        log_file: str | Path,
        *,
        job_id: str | None = None,
    ) -> logging.Logger:
        """Retourne un logger géré par MasterLib, avec rotation et contexte."""
        safe_id = _SAFE_ID.sub("_", module_id).strip("._-")
        if not safe_id:
            raise ValueError("L'identifiant de module ne permet pas de créer un journal sûr.")
        path = Path(log_file).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        logger = logging.getLogger(f"mastermodule.{safe_id}")
        logger.setLevel(logging.INFO)
        logger.propagate = False
        # Le module peut être relancé plusieurs fois dans le même processus de test.
        for handler in tuple(logger.handlers):
            if getattr(handler, "_masterlib_module_log", False):
                logger.removeHandler(handler)
                handler.close()
        handler = RotatingFileHandler(
            path, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
        )
        handler._masterlib_module_log = True
        handler.setFormatter(logging.Formatter(
            f"%(asctime)s %(levelname)s module={safe_id} job={job_id or '-'} %(message)s"
        ))
        logger.addHandler(handler)
        return logger
