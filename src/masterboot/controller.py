# src/masterboot/controller.py
from __future__ import annotations

"""
masterboot/controller.py

Contrôleur minimal et fonctionnel (V0).
Objectif : rendre la séquence de boot fiable pour que tu puisses coder masterkernel.

Responsabilités (V0) :
- créer le workspace: <project_root>/data/{logs,runtime,scan}
- écrire un log de boot: data/logs/masterboot.log
- exécuter prepare_workspace.sh (optionnel)
- lancer masterkernel via: python -m masterkernel.runtime --project-root <project_root>
- rediriger stdout/stderr du kernel vers: data/logs/masterkernel.log
"""

import os
import sys
import signal
import time
import subprocess
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import psutil

from masterkernel.paths import build_paths
from masterservice.transport.ipc.transport_ipc import TransportIpc
from masterservice.errors import ErrorCodes, ErrorManager, MasterLibError


@dataclass
class BootPaths:
    """
    Chemins standard du workspace d’un projet.

    Tout est relatif à project_root.
    On garde volontairement la V0 simple :
    - data/logs/ : logs boot + kernel
    - data/runtime/ : pid, commandes, etc.
    - data/scan/ : sorties de scripts (tree, scans, etc.)
    """
    project_root: Path

    @property
    def data(self) -> Path:
        return self.project_root / "data"

    @property
    def logs(self) -> Path:
        return self.data / "logs"

    @property
    def runtime(self) -> Path:
        return self.data / "runtime"

    @property
    def scan(self) -> Path:
        return self.data / "scan"

    @property
    def boot_log(self) -> Path:
        return self.logs / "masterboot.log"

    @property
    def kernel_log(self) -> Path:
        return self.logs / "masterkernel.log"

    @property
    def pid_file(self) -> Path:
        return self.runtime / "masterkernel.pid"


def _append_line(path: Path, line: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(line.rstrip("\n") + "\n")


def _log(paths: BootPaths, msg: str) -> None:
    _append_line(paths.boot_log, msg)
    print(msg, flush=True)


def _ensure_workspace(paths: BootPaths) -> None:
    paths.project_root.mkdir(parents=True, exist_ok=True)
    paths.data.mkdir(parents=True, exist_ok=True)
    paths.logs.mkdir(parents=True, exist_ok=True)
    paths.runtime.mkdir(parents=True, exist_ok=True)
    paths.scan.mkdir(parents=True, exist_ok=True)


def _run_prepare_workspace_sh(project_root: Path, paths: BootPaths) -> int:
    """
    Lance prepare_workspace.sh si présent.
    Le script est optionnel (il ne doit jamais empêcher le boot).
    """
    # Le script accompagne le paquet en mode éditable et dans une roue.
    script = Path(__file__).resolve().parent / "scripts" / "prepare_workspace.sh"

    if not script.exists():
        _log(paths, f"[BOOT] (skip) prepare_workspace.sh introuvable: {script}")
        return 0

    env = os.environ.copy()
    env["PROJECT_ROOT"] = str(project_root)
    env["WORKSPACE"] = str(project_root / "data")
    env["LOG_FILE"] = str(paths.boot_log)

    _log(paths, f"[BOOT] run prepare_workspace.sh -> data/scan/")
    out = paths.scan / "prepare_workspace.log"
    with out.open("a", encoding="utf-8") as f:
        result = subprocess.run(
            ["sh", str(script)],
            cwd=str(project_root),
            env=env,
            stdout=f,
            stderr=subprocess.STDOUT,
            check=False,
        )
    if result.returncode:
        _log(paths, f"[BOOT] ⚠️ prepare_workspace.sh terminé avec le code {result.returncode}")
    return result.returncode


def _start_kernel(project_root: Path, project_name: str, paths: BootPaths) -> subprocess.Popen:
    cmd = [
        sys.executable,
        "-m",
        "masterkernel.runtime",
        "--project-root",
        str(project_root),
        "--app-name",
        project_name,
        "--paths-mode",
        "local",
    ]
    _log(paths, f"[BOOT] launch kernel: {' '.join(cmd)}")
    env = os.environ.copy()
    env["MASTER_KERNEL_BACKGROUND"] = "1"
    kernel_log_f = paths.kernel_log.open("a", encoding="utf-8")
    try:
        p = subprocess.Popen(
            cmd,
            cwd=str(project_root),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=kernel_log_f,
            stderr=subprocess.STDOUT,
            text=True,
            start_new_session=(os.name != "nt"),
        )
    finally:
        kernel_log_f.close()
    paths.pid_file.write_text(str(p.pid), encoding="utf-8")
    _log(paths, f"[BOOT] kernel pid={p.pid}")
    return p


class ProjectController:
    """
    API utilisée par masterboot/cli.py

    - start() : démarre le kernel
    - status() : indique si un pid existe et si le process semble vivant
    - stop() : terminate (V0)
    - init_project() : V0 = crée juste le workspace (le scaffolding métier viendra après)
    """
    @staticmethod
    def _confirm_before_start(paths: BootPaths, project_name: str, project_root: Path) -> bool:
        """
        Safety prompt (opt-in).
        Active si env MASTER_CONFIRM=1, et si stdin est un TTY.
        """
        import os
        import sys

        want = os.getenv("MASTER_CONFIRM", "0") == "1"
        if not want:
            return True  # pas de confirmation

        if not sys.stdin.isatty():
            _log(paths, "[BOOT] confirm requested but stdin is not a TTY -> skip confirm (auto-continue)")
            return True

        # "config_projet" minimal V0 (on enrichira après)
        _log(paths, "[BOOT] --- CONFIG PROJET ---")
        _log(paths, f"[BOOT] project_name = {project_name}")
        _log(paths, f"[BOOT] project_root = {project_root}")
        _log(paths, f"[BOOT] kernel_cmd   = {sys.executable} -m masterkernel.runtime --project-root {project_root}")
        _log(paths, "[BOOT] ----------------------")

        ans = input("Push Y pour démarrer le masterkernel (sinon exit) : ").strip()
        if ans.upper() == "Y":
            _log(paths, "[BOOT] confirm=Y -> start kernel")
            return True

        _log(paths, f"[BOOT] confirm={ans!r} -> abort (kernel not started)")
        return False

    def __init__(
        self,
        project_root: Path,
        project_name: str,
        config_path: Optional[Path] = None,
    ) -> None:
        self.project_root = Path(project_root).resolve()
        self.project_name = (project_name or self.project_root.name).strip()

        # Chemin du fichier de config projet (par défaut dans le root du projet)
        self.config_path = Path(config_path).resolve() if config_path else (self.project_root / "config_projet.ini")

        self.paths = BootPaths(self.project_root)
        self._errors = None

    def _error_manager(self) -> ErrorManager:
        """Construit le gestionnaire commun du processus masterboot à la demande."""
        if self._errors is None:
            logger = logging.getLogger(f"masterboot.{self.project_name}")
            logger.setLevel(logging.INFO)
            logger.propagate = False
            if not logger.handlers:
                if self.paths.logs.exists():
                    handler = logging.FileHandler(self.paths.boot_log, encoding="utf-8")
                else:
                    handler = logging.StreamHandler()
                handler.setFormatter(logging.Formatter("[%(asctime)s] %(levelname)s - %(message)s"))
                logger.addHandler(handler)
            self._errors = ErrorManager(logger, component="masterboot")
        return self._errors

    def init_project(self) -> None:
        _ensure_workspace(self.paths)
        _log(self.paths, f"[BOOT] init project={self.project_name} root={self.project_root}")

    def _runtime_paths(self):
        return build_paths(self.project_name, app_root=str(self.project_root), mode="local")

    def _stop_orphaned_masterbus(self) -> bool:
        """Arrête seulement un broker actif identifié comme appartenant à ce projet."""
        paths = self._runtime_paths()
        endpoint = paths.master_endpoint.with_name(
            f"{self.project_name}.bus.endpoint.json"
        )
        try:
            response = TransportIpc.request(
                endpoint,
                {"topic": "bus.ping", "source": "masterboot", "data": {}},
                timeout=0.5,
            )
        except (OSError, ValueError, TimeoutError, MasterLibError):
            return False

        if not response.get("ok") or not response.get("ready"):
            return False
        try:
            broker_pid = int(response.get("pid", 0))
            broker = psutil.Process(broker_pid)
            command = broker.cmdline()
        except (TypeError, ValueError, psutil.NoSuchProcess, psutil.ZombieProcess):
            endpoint.unlink(missing_ok=True)
            return False
        except psutil.AccessDenied as exc:
            self._error_manager().report(
                exc,
                code=ErrorCodes.BOOT_KERNEL_STOP_FAILED,
                component="masterboot.controller",
                operation="inspect_orphaned_masterbus",
                context={"pid": broker_pid},
            )
            return False

        expected_runtime = (
            Path(__file__).resolve().parents[1] / "masterbus" / "runtime.py"
        ).resolve()
        try:
            process_cwd = Path(broker.cwd()).resolve()
            runtime_matches = any(
                Path(argument).resolve() == expected_runtime
                for argument in command
                if argument.endswith(".py")
            )
        except (OSError, RuntimeError, ValueError):
            return False

        if not runtime_matches or process_cwd != self.project_root:
            return False

        self._terminate_process_tree(broker_pid)
        endpoint.unlink(missing_ok=True)
        _log(self.paths, f"[BOOT] broker MasterBus orphelin arrêté (pid={broker_pid})")
        return True

    def _project_kernel_pids(self) -> list[int]:
        """Trouve les Kernels lancés pour ce projet, même si leur PID file manque."""
        pids = []
        expected_root = self.project_root.resolve()
        for process in psutil.process_iter(["pid", "cmdline"]):
            try:
                command = process.info.get("cmdline") or []
                if not any(
                    command[index:index + 2] == ["-m", "masterkernel.runtime"]
                    for index in range(max(0, len(command) - 1))
                ):
                    continue
                root_index = command.index("--project-root") + 1
                if root_index >= len(command):
                    continue
                if Path(command[root_index]).expanduser().resolve() == expected_root:
                    pids.append(int(process.info["pid"]))
            except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError, ValueError, IndexError):
                continue
            except psutil.AccessDenied:
                continue
        return sorted(set(pids))

    def _orphaned_app_core_pids(self) -> list[int]:
        """Identifie les app_core de ce projet dont le Kernel propriétaire est absent."""
        active_kernels = set(self._project_kernel_pids())
        expected_component = f"{self.project_name}.app_core"
        orphaned = []
        for process in psutil.process_iter(["pid"]):
            try:
                environment = process.environ()
                if environment.get("MASTERLIB_COMPONENT_ID") != expected_component:
                    continue
                if Path(process.cwd()).resolve() != self.project_root:
                    continue
                owner_value = environment.get("MASTERLIB_KERNEL_PID", "").strip()
                if owner_value:
                    try:
                        if int(owner_value) in active_kernels:
                            continue
                    except ValueError:
                        pass
                elif active_kernels:
                    # Les anciennes versions ne transmettaient pas le PID propriétaire;
                    # sans cette preuve, ne pas arrêter une app_core potentiellement active.
                    continue
                orphaned.append(int(process.info["pid"]))
            except (psutil.NoSuchProcess, psutil.ZombieProcess, OSError, ValueError):
                continue
            except psutil.AccessDenied:
                continue
        return sorted(set(orphaned))

    def _stop_orphaned_app_core(self) -> list[int]:
        """Arrête uniquement les app_core identifiés comme orphelins de ce projet."""
        stopped = []
        for pid in self._orphaned_app_core_pids():
            try:
                process = psutil.Process(pid)
                self._terminate_process_tree(pid)
                process.wait(timeout=0)
                stopped.append(pid)
                _log(self.paths, f"[BOOT] app_core orphelin arrêté (pid={pid})")
            except psutil.NoSuchProcess:
                stopped.append(pid)
            except psutil.TimeoutExpired:
                self._error_manager().report(
                    TimeoutError(f"app_core orphelin toujours actif (PID {pid})."),
                    code=ErrorCodes.BOOT_KERNEL_STOP_FAILED,
                    component="masterboot.controller",
                    operation="stop_orphaned_app_core",
                    context={"pid": pid, "project_root": str(self.project_root)},
                )
            except psutil.Error as exc:
                self._error_manager().report(
                    exc,
                    code=ErrorCodes.BOOT_KERNEL_STOP_FAILED,
                    component="masterboot.controller",
                    operation="stop_orphaned_app_core",
                    context={"pid": pid, "project_root": str(self.project_root)},
                )
        return stopped

    def _stop_rich_monitors(self) -> None:
        """Ferme les clients Rich enregistrés avant le Kernel, même si celui-ci est déjà arrêté."""
        runtime_dir = self._runtime_paths().runtime_dir
        for pid_file in sorted(runtime_dir.glob("rich-monitor.*.pid")):
            try:
                fields = pid_file.read_text(encoding="utf-8").splitlines()
                monitor_pid = int(fields[0])
                monitor_started_at = float(fields[1])
                if monitor_pid == os.getpid():
                    continue
                monitor = psutil.Process(monitor_pid)
                if abs(monitor.create_time() - monitor_started_at) > 1.0:
                    pid_file.unlink(missing_ok=True)
                    continue
                if "monitor" not in monitor.cmdline():
                    pid_file.unlink(missing_ok=True)
                    continue
                monitor.send_signal(signal.SIGTERM)
                try:
                    monitor.wait(timeout=3.0)
                except psutil.TimeoutExpired:
                    monitor.kill()
                    monitor.wait(timeout=2.0)
                _log(self.paths, f"[BOOT] moniteur Rich arrêté (pid={monitor_pid})")
                pid_file.unlink(missing_ok=True)
            except (psutil.NoSuchProcess, psutil.ZombieProcess, ValueError, IndexError, OSError):
                pid_file.unlink(missing_ok=True)
            except psutil.AccessDenied as exc:
                self._error_manager().report(
                    exc,
                    code=ErrorCodes.BOOT_KERNEL_STOP_FAILED,
                    component="masterboot.controller",
                    operation="stop_rich_monitor",
                    context={"pid_file": str(pid_file)},
                )

    @staticmethod
    def _terminate_process_tree(pid: int) -> None:
        """Arrête les descendants avant le Kernel pour éviter de laisser des subprocess orphelins."""
        try:
            root = psutil.Process(pid)
        except (psutil.NoSuchProcess, psutil.ZombieProcess):
            return

        try:
            descendants = root.children(recursive=True)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            descendants = []

        for child in reversed(descendants):
            try:
                child.terminate()
            except (psutil.NoSuchProcess, psutil.ZombieProcess, psutil.AccessDenied):
                pass
        _gone, alive = psutil.wait_procs(descendants, timeout=4.0)
        for child in alive:
            try:
                child.kill()
            except (psutil.NoSuchProcess, psutil.ZombieProcess, psutil.AccessDenied):
                pass
        psutil.wait_procs(alive, timeout=2.0)

        try:
            root.terminate()
            root.wait(timeout=3.0)
        except psutil.TimeoutExpired:
            try:
                root.kill()
                root.wait(timeout=2.0)
            except (psutil.NoSuchProcess, psutil.ZombieProcess):
                pass
        except (psutil.NoSuchProcess, psutil.ZombieProcess):
            pass

    def _pid_matches_kernel(self, pid: int) -> bool:
        try:
            process = psutil.Process(pid)
            command = process.cmdline()
        except (psutil.NoSuchProcess, psutil.ZombieProcess):
            return False
        except psutil.AccessDenied:
            return True

        command_text = " ".join(command)
        return (
            "masterkernel.runtime" in command_text
            and str(self.project_root) in command_text
        )

    def _kernel_request(self, topic: str, data: dict | None = None) -> dict:
        paths = self._runtime_paths()
        return TransportIpc.request(
            paths.master_endpoint,
            {"topic": topic, "source": "masterboot", "data": data or {}},
            timeout=1.0,
        )

    def start(self) -> int:
        if self.paths.pid_file.exists():
            pid_s = self.paths.pid_file.read_text(encoding="utf-8").strip()
            try:
                pid = int(pid_s)
            except ValueError:
                self._error_manager().report(
                    ValueError("Le fichier PID ne contient pas un entier."),
                    code=ErrorCodes.BOOT_PID_FILE_INVALID,
                    component="masterboot.controller",
                    operation="read_pid_file",
                    severity="warning",
                    context={"pid_file": str(self.paths.pid_file)},
                )
                self.paths.pid_file.unlink(missing_ok=True)
            else:
                if self._pid_matches_kernel(pid):
                    _log(self.paths, f"[BOOT] kernel déjà actif (pid={pid})")
                    return 1
                _log(self.paths, f"[BOOT] suppression du PID périmé ({pid})")
                self.paths.pid_file.unlink(missing_ok=True)

        active_kernels = self._project_kernel_pids()
        if active_kernels:
            _log(
                self.paths,
                f"[BOOT] démarrage refusé : Kernel actif sans PID file "
                f"(PID {', '.join(map(str, active_kernels))})",
            )
            return 1
        self._stop_orphaned_app_core()
        # Le Kernel peut avoir disparu en laissant son broker dans une autre
        # session de processus. Nettoie uniquement le broker authentifié de ce projet.
        self._stop_orphaned_masterbus()
            
        self.init_project()
        _log(self.paths, f"[BOOT] === START ({self.project_name}) ===")


        # optionnel : tree + snapshot
        try:
            prepare_rc = _run_prepare_workspace_sh(self.project_root, self.paths)
            if prepare_rc:
                self._error_manager().report(
                    RuntimeError(f"prepare_workspace.sh a terminé avec le code {prepare_rc}."),
                    code=ErrorCodes.BOOT_WORKSPACE_PREPARE_FAILED,
                    component="masterboot.controller",
                    operation="prepare_workspace",
                    severity="warning",
                    context={"returncode": prepare_rc},
                )
        except Exception as exc:
            self._error_manager().report(
                exc,
                code=ErrorCodes.BOOT_WORKSPACE_PREPARE_FAILED,
                component="masterboot.controller",
                operation="prepare_workspace",
                severity="warning",
                context={"project_root": str(self.project_root)},
            )

        if not self._confirm_before_start(self.paths, self.project_name, self.project_root):
            return 1

        # start kernel
        try:
            p = _start_kernel(self.project_root, self.project_name, self.paths)
        except Exception as exc:
            self._error_manager().report(
                exc,
                code=ErrorCodes.BOOT_KERNEL_START_FAILED,
                component="masterboot.controller",
                operation="start_kernel",
                context={"project_root": str(self.project_root)},
            )
            return 1

        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            rc = p.poll()
            if rc is not None:
                self.paths.pid_file.unlink(missing_ok=True)
                _log(self.paths, f"[BOOT] ❌ kernel exited rc={rc} (voir {self.paths.kernel_log})")
                return 1
            try:
                response = self._kernel_request("kernel.status")
                if response.get("ok") and response.get("running"):
                    if response.get("masterbus_ready") and response.get("service_ihm_ready"):
                        _log(
                            self.paths,
                            f"[BOOT] ✅ kernel, MasterBus et ServiceIhm prêts (pid={p.pid}, transport=IPC)",
                        )
                        _log(self.paths, f"[BOOT] log={self.paths.kernel_log}")
                        return 0
                    time.sleep(0.2)
                    continue
            except (OSError, ValueError, TimeoutError, MasterLibError):
                time.sleep(0.2)

        self._error_manager().report(
            TimeoutError("Le noyau, MasterBus et ServiceIhm ne sont pas tous prêts en 10 secondes."),
            code=ErrorCodes.BOOT_KERNEL_NOT_READY,
            component="masterboot.controller",
            operation="wait_ready",
            retryable=True,
            context={"pid": p.pid, "timeout_seconds": 10},
        )
        try:
            self._terminate_process_tree(p.pid)
            p.wait(timeout=3)
        except Exception as exc:
            self._error_manager().report(
                exc,
                code=ErrorCodes.BOOT_KERNEL_STOP_FAILED,
                component="masterboot.controller",
                operation="force_stop_after_startup_failure",
                context={"pid": p.pid},
            )
        self.paths.pid_file.unlink(missing_ok=True)
        return 1

    def update(self) -> int | None:
        """Point d’entrée réservé à la future mise à jour."""
        print("[BOOT] update non implémenté, aucune mise à jour effectuée.", flush=True)
        return None

    def upgrade(self) -> int | None:
        """Point d’entrée réservé à la future mise à niveau."""
        print("[BOOT] upgrade non implémenté, aucune mise à niveau effectuée.", flush=True)
        return None

    def reboot(self, *, upgrade: bool = False) -> int:
        """Arrête, appelle les étapes de maintenance puis redémarre le projet."""
        result = self.stop()
        if result != 0:
            return result
        operations = (self.update, self.upgrade) if upgrade else (self.update,)
        for operation in operations:
            result = operation()
            # None indique une étape encore absente, annoncée par son point d’entrée.
            if result is not None and result != 0:
                _log(self.paths, "[BOOT] maintenance échouée, redémarrage interrompu.")
                return result
        return self.start()

    def status(self) -> str:
        if not self.paths.pid_file.exists():
            active_kernels = self._project_kernel_pids()
            if active_kernels:
                return f"RUNNING PID={', '.join(map(str, active_kernels))} (PID file absent)"
            orphaned_app_core = self._orphaned_app_core_pids()
            if orphaned_app_core:
                pids = ", ".join(map(str, orphaned_app_core))
                return f"STOPPED (app_core orphelin PID={pids})"
            return "STOPPED (no pid)"
        pid_s = self.paths.pid_file.read_text(encoding="utf-8").strip()
        try:
            pid = int(pid_s)
        except ValueError:
            self._error_manager().report(
                ValueError("Le fichier PID ne contient pas un entier."),
                code=ErrorCodes.BOOT_PID_FILE_INVALID,
                component="masterboot.controller",
                operation="read_pid_file",
                severity="warning",
                context={"pid_file": str(self.paths.pid_file)},
            )
            self.paths.pid_file.unlink(missing_ok=True)
            return "STOPPED (invalid pid file removed)"

        if not self._pid_matches_kernel(pid):
            self.paths.pid_file.unlink(missing_ok=True)
            return f"STOPPED (stale pid {pid} removed)"

        try:
            response = self._kernel_request("kernel.status")
            if response.get("ok"):
                return f"RUNNING PID={pid} state={response.get('state', 'unknown')}"
        except (OSError, ValueError, TimeoutError, MasterLibError):
            pass
        return f"RUNNING PID={pid} (IPC not responding; inspect {self.paths.kernel_log})"

    def stop(self) -> int:
        # Rich reste indépendant du Kernel, mais master stop ferme les moniteurs
        # enregistrés avant de demander l'arrêt des services qu'ils consomment.
        self._stop_rich_monitors()
        if not self.paths.pid_file.exists():
            active_kernels = self._project_kernel_pids()
            if active_kernels:
                _log(
                    self.paths,
                    f"[BOOT] arrêt refusé : Kernel actif sans PID file "
                    f"(PID {', '.join(map(str, active_kernels))})",
                )
                return 1
            app_core_pids = self._stop_orphaned_app_core()
            bus_stopped = self._stop_orphaned_masterbus()
            if not app_core_pids and not bus_stopped:
                _log(self.paths, "[BOOT] stop: aucun Kernel ni processus orphelin détecté")
            return 0

        pid_s = self.paths.pid_file.read_text(encoding="utf-8").strip()
        _log(self.paths, f"[BOOT] stop requested pid={pid_s}")
        try:
            pid = int(pid_s)
        except ValueError:
            self._error_manager().report(
                ValueError("Le fichier PID ne contient pas un entier."),
                code=ErrorCodes.BOOT_PID_FILE_INVALID,
                component="masterboot.controller",
                operation="read_pid_file",
                severity="warning",
                context={"pid_file": str(self.paths.pid_file)},
            )
            self.paths.pid_file.unlink(missing_ok=True)
            self._stop_orphaned_app_core()
            self._stop_orphaned_masterbus()
            return 0

        if not self._pid_matches_kernel(pid):
            self.paths.pid_file.unlink(missing_ok=True)
            _log(self.paths, f"[BOOT] PID périmé supprimé ({pid})")
            self._stop_orphaned_app_core()
            self._stop_orphaned_masterbus()
            return 0

        try:
            response = self._kernel_request("kernel.shutdown", {"reason": "masterboot_stop"})
            if not response.get("ok"):
                raise RuntimeError(response.get("error", "accusé IPC négatif"))
            _log(self.paths, f"[BOOT] arrêt propre accepté par le noyau (pid={pid})")
        except Exception as exc:
            self._error_manager().report(
                exc,
                code=ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
                component="masterboot.controller",
                operation="request_shutdown",
                severity="warning",
                context={"pid": pid},
            )
            _log(self.paths, "[BOOT] IPC indisponible; arrêt contrôlé de l'arbre de processus")
            self._terminate_process_tree(pid)
            self.paths.pid_file.unlink(missing_ok=True)
            self._stop_orphaned_masterbus()
            return 0

        try:
            psutil.Process(pid).wait(timeout=30)
        except psutil.NoSuchProcess:
            pass
        except psutil.TimeoutExpired:
            _log(self.paths, "[BOOT] délai dépassé, arrêt des subprocess puis du noyau")
            try:
                self._terminate_process_tree(pid)
            except Exception as exc:
                self._error_manager().report(
                    exc,
                    code=ErrorCodes.BOOT_KERNEL_STOP_FAILED,
                    component="masterboot.controller",
                    operation="force_stop_process_tree",
                    context={"pid": pid},
                )
                return 1
        self.paths.pid_file.unlink(missing_ok=True)
        self._stop_orphaned_app_core()
        self._stop_orphaned_masterbus()
        _log(self.paths, "[BOOT] noyau arrêté")
        return 0
