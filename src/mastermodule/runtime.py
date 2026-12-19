"""Runtime de processus des modules, connecté à MasterBus et géré par MasterLib."""

from __future__ import annotations

import importlib.util
import logging
import os
from pathlib import Path
import threading
import traceback

from masterbus import MasterBusClient
from mastermodule.module_logging import ModuleLogManager
from mastermodule.manifest import ModuleManifest


READY_TOPIC = "module.runtime.ready"
COMMAND_TOPIC = "module.job.execute"


def _load_executor(module_root: Path, manifest: ModuleManifest):
    """Charge uniquement le point d'entrée déclaré par le manifeste validé."""
    entrypoint = (module_root / manifest.entrypoint).resolve()
    if module_root.resolve() not in entrypoint.parents or not entrypoint.is_file():
        raise FileNotFoundError("Le point d'entrée du module est absent ou hors de son dossier.")
    spec = importlib.util.spec_from_file_location(
        f"mastermodule_runtime_{manifest.module_id}", entrypoint
    )
    if spec is None or spec.loader is None:
        raise ImportError("Impossible de charger le point d'entrée du module.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    execute = getattr(module, "execute", None)
    if not callable(execute):
        raise TypeError("Le point d'entrée doit exposer execute(payload, logger=...).")
    return execute


def main() -> int:
    """Attend la commande relayée par MasterBus, exécute le module et répond."""
    module_id = os.environ.get("MASTERLIB_MODULE_ID", "").strip()
    job_id = os.environ.get("MASTERLIB_JOB_ID", "").strip()
    module_root_value = os.environ.get("MASTERLIB_MODULE_ROOT", "").strip()
    log_file = os.environ.get("MASTERLIB_MODULE_LOG_FILE", "").strip()
    component_id = os.environ.get("MASTERLIB_COMPONENT_ID", "").strip()
    if not all((module_id, job_id, module_root_value, log_file, component_id)):
        raise RuntimeError("La configuration du processus module est incomplète.")

    logger = ModuleLogManager.create_logger(module_id, log_file, job_id=job_id)
    bus = MasterBusClient.from_environment(timeout=2.0)
    try:
        bus.connect()
        manifest_path = Path(module_root_value) / "manifest.json"
        manifest = ModuleManifest.load(manifest_path)
        if manifest.module_id != module_id or not manifest.job_available:
            raise ValueError("Manifeste incompatible avec le job admis.")
        executor = _load_executor(Path(module_root_value).resolve(), manifest)
        bus.publish(READY_TOPIC, {
            "module_id": module_id,
            "job_id": job_id,
            "component_id": component_id,
            "execution_mode": manifest.execution_mode,
        })
        message = bus.receive()
        if message is None:
            raise RuntimeError("Le processus module n'a pas reçu de commande.")
        if (message.kind != "request" or message.topic != COMMAND_TOPIC
                or message.payload.get("job_id") != job_id
                or message.payload.get("module_id") != module_id):
            bus.ignore(message)
            raise RuntimeError("La commande reçue ne correspond pas à cette instance de module.")
        try:
            with bus.processing(message):
                spec = manifest.command(message.payload.get("command"))
                reserved = {"job_id", "module_id", "command", "output_directory", "request_context"}
                arguments = spec.validate_arguments({k: v for k, v in message.payload.items() if k not in reserved})
                result = executor({**message.payload, **arguments}, logger=logger)
            response = {"ok": True, "job_id": job_id, "module_id": module_id, "result": result}
        except Exception as exc:
            logger.exception("Échec du job module.")
            response = {
                "ok": False,
                "job_id": job_id,
                "module_id": module_id,
                "error": {"type": type(exc).__name__, "message": str(exc)},
            }
        bus.reply(message, response)
        return 0
    except Exception:
        logger.exception("Échec du runtime module.")
        return 1
    finally:
        try:
            bus.close()
        except Exception:
            logger.exception("Erreur à la fermeture du client MasterBus.")


if __name__ == "__main__":
    raise SystemExit(main())
