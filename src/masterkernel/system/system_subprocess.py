# system/manager_subprocess.py

import subprocess
import os
import signal
import psutil
import socket
import time
import threading
from pathlib import Path

from masterkernel.system.system_registre import SubprocessEntry
from masterservice.errors.codes import ErrorCodes


class ManagerSubprocess:
    def __init__(self, system_ref):
        self.system = system_ref
        self.process_registry = {}  # Clé : nom du module, Valeur : Popen
        self.entry_registry = {}
        # Sérialise les observations concurrentes du Kernel et des appels runtime.
        self._state_lock = threading.RLock()
        # Une seule transition de fin par instance Popen, quel que soit l'observateur.
        self._reported_exit_processes: dict[str, subprocess.Popen] = {}

    def run_script(
        self,
        name: str,
        script_path: str | Path,
        *,
        entry_name: str | None = None,
        cwd: str | Path | None = None,
        parent_entry_id: str | None = None,
        restart_count: int = 0,
        env: dict[str, str] | None = None,
        expected_exit_codes: tuple[int, ...] = (),
        kill_descendants: bool = False,
        model_role: str | None = None,
    ) -> tuple[subprocess.Popen, SubprocessEntry]:
        """Lance un point d'entrée Python arbitraire sans contrôle de socket de module.

        Cette variante sert notamment à exécuter app_core comme processus
        enfant du noyau. Elle réutilise son entrée de registre lors des relances,
        afin de conserver une ligne logique stable et le PID courant.
        """
        script = Path(script_path).expanduser().resolve()
        if not script.is_file():
            error = FileNotFoundError(str(script))
            self.system.errors.report(
                error,
                code=ErrorCodes.KERNEL_PROCESS_SCRIPT_NOT_FOUND,
                component="masterkernel.process",
                operation="run_script",
                context={"process_name": name, "script_path": str(script)},
            )
            raise error

        current = self.process_registry.get(name)
        if current is not None and current.poll() is None:
            raise RuntimeError(f"Le processus géré {name!r} est déjà actif (PID {current.pid}).")

        entry = self.entry_registry.get(name)
        if entry is None:
            entry = self.system.registre.creer_subprocess(
                nom=entry_name or name,
                chemin_exec=str(script),
                terminal=False,
                parent_entry_id=parent_entry_id,
            )
            self.entry_registry[name] = entry
        else:
            entry.path_exec = str(script)
            entry.parent_entry_id = parent_entry_id
            if parent_entry_id:
                entry.ajouter_relation(parent_entry_id)
            entry.pid = None
            entry.ppid = None
            entry.en_cours = False
            entry.en_ligne = False
            entry.demarrage = True
            entry.set_desired("RUNNING")
            entry.set_state("STARTING")

        entry.source = f"masterkernel.{name}"
        entry.restart_count = restart_count
        entry.meta.update({
            "managed_by": "MasterKernel.process_manager",
            "entrypoint": str(script),
            "restart_count": restart_count,
            "expected_exit_codes": list(expected_exit_codes),
            "kill_descendants": bool(kill_descendants),
        })
        if model_role is not None:
            entry.meta["model_role"] = model_role
        try:
            child_env = os.environ.copy()
            # Les secrets du parent ne sont jamais transmis implicitement aux enfants.
            child_env.pop("MASTERLIB_BUS_AUTHORITY_KEY", None)
            child_env.pop("MASTERLIB_BUS_CREDENTIAL", None)
            child_env.pop("MASTERLIB_WEB_TRACE_CREDENTIAL", None)
            child_env.pop("MASTERLIB_WEB_TRACE_CONTROL_CREDENTIAL", None)
            child_env.pop("MASTERLIB_WEB_UML_CREDENTIAL", None)
            bus_endpoint = getattr(self.system, "masterbus_endpoint", None)
            node_id = getattr(self.system, "uuid_noeud", None)
            app_name = getattr(self.system, "app_name", None)
            if bus_endpoint:
                child_env["MASTERLIB_BUS_ENDPOINT_FILE"] = str(bus_endpoint)
            if node_id:
                child_env["MASTERLIB_NODE_ID"] = str(node_id)
            if app_name:
                child_env["MASTERLIB_COMPONENT_ID"] = f"{app_name}.{name}"
            if env:
                child_env.update({str(key): str(value) for key, value in env.items()})

            # Les scripts enfants sont exécutés par chemin : Python ne place pas
            # automatiquement le dossier src de MasterLib dans leur chemin d'import.
            masterlib_src = str(Path(__file__).resolve().parents[2])
            inherited_pythonpath = child_env.get("PYTHONPATH")
            child_env["PYTHONPATH"] = os.pathsep.join(
                path for path in (masterlib_src, inherited_pythonpath) if path
            )
            process = subprocess.Popen(
                [self.system.python_path, str(script)],
                cwd=str(Path(cwd).resolve() if cwd else script.parent),
                stdin=subprocess.DEVNULL,
                start_new_session=(os.name != "nt"),
                env=child_env,
            )
        except Exception as exc:
            entry.en_cours = False
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_PROCESS_START_FAILED,
                component="masterkernel.process",
                operation="run_script",
                entry=entry,
                state="CRASHED",
                context={"process_name": name, "script_path": str(script)},
            )
            raise

        entry.pid = process.pid
        entry.ppid = self._get_parent_pid(process.pid)
        entry.en_cours = True
        entry.en_ligne = True
        entry.demarrage = False
        entry.meta["manager_pid"] = process.pid
        entry.set_desired("RUNNING")
        entry.set_state("RUNNING")
        self._register_process(name, process, entry)
        self.system.logger.info(
            "[🚀] Point d'entrée '%s' démarré (PID %s, PPID %s).",
            entry.nom, process.pid, entry.ppid,
        )
        return process, entry

    def run(
        self, name: str, chemin_module: str = "modules",
        terminal_visible: bool = False, *, parent_entry_id: str | None = None,
    ):
        """
        Démarre un subprocess identifié par `name` (ex: vpn), dans le dossier modules/
        - chemin_module est résolu via system.chemin_absolu() sauf si None
        - terminal_visible permet d'ouvrir un terminal dédié pour le débogage
        """

        # ✅ Protection renforcée contre les doublons
        if name in self.process_registry:
            proc = self.process_registry[name]
            if proc and proc.poll() is None:
                self.system.logger.info(f"[⛔] Processus '{name}' déjà lancé (PID {proc.pid}) — lancement ignoré.")
                return
            else:
                self.system.logger.warning(f"[⚠️] Processus '{name}' enregistré mais terminé — relancement autorisé.")
        
        #chemin du script
        entry = None
        try:
            if os.path.isabs(chemin_module):
                base_path = chemin_module
            else:
                base_path = self.system.chemin_absolu(chemin_module)

            chemin_script = os.path.join(base_path, f"{name}.py")

            if not os.path.exists(chemin_script):
                self.system.errors.report(
                    FileNotFoundError(chemin_script),
                    code=ErrorCodes.KERNEL_PROCESS_SCRIPT_NOT_FOUND,
                    component="masterkernel.process",
                    operation="run",
                    context={"process_name": name, "script_path": chemin_script},
                )
                return
            
            # Relie le sous-processus au thread créateur ou, à défaut, au noyau.
            thread_manager = getattr(self.system, "thread_manager", None)
            creator_entry = (
                thread_manager.get_current_entry() if thread_manager else None
            )
            resolved_parent_id = (
                creator_entry.id if creator_entry is not None
                else parent_entry_id
            )
            if not resolved_parent_id:
                kernel_entries = self.system.registre.get_by_type("kernel")
                resolved_parent_id = kernel_entries[0].id if kernel_entries else None

            # Création de l'entrée avant le lancement pour ne pas perdre l'origine.
            entry = self.system.registre.creer_subprocess(
                nom=name,
                chemin_exec=chemin_script,
                terminal=terminal_visible,
                parent_entry_id=resolved_parent_id,
            )
            if parent_entry_id and parent_entry_id != resolved_parent_id:
                entry.ajouter_relation(parent_entry_id)
            self.entry_registry[name] = entry
            
            # lancement du subprocess
            if terminal_visible:
                proc = subprocess.Popen([
                    "gnome-terminal", "--",
                    self.system.python_path, chemin_script
                ])
                self.system.logger.info(f"[🖥️] Processus '{name}' lancé dans un terminal visible.")
            else:
                proc = subprocess.Popen([self.system.python_path, chemin_script])
                self.system.logger.info(f"[🚀] Processus '{name}' lancé silencieusement.")
            

            # Mise à jour de l'entrée dans le registre
            entry.pid = proc.pid
            entry.en_cours = True
            entry.set_desired("RUNNING")
            entry.set_state("RUNNING")
            entry.meta["manager_pid"] = proc.pid
            entry.ppid = self._get_parent_pid(entry.pid)
            self._register_process(name, proc, entry)

            #Attente confirmation socket
            self.system.logger.info(f"[⏳] Attente de confirmation via socket pour '{name}'...")
            entry.en_ligne = self._verifier_socket_module(name)
            if not entry.en_ligne:
                readiness_error = TimeoutError("Le sous-processus n'a pas confirmé son démarrage via socket.")
                self.system.errors.report(
                    readiness_error,
                    code=ErrorCodes.KERNEL_PROCESS_STARTUP_UNCONFIRMED,
                    component="masterkernel.process",
                    operation="readiness_check",
                    entry=entry,
                    state="ERROR",
                    severity="warning",
                    retryable=True,
                    context={"process_name": name, "pid": proc.pid},
                )

            # 🆕 Récupération du vrai PID via socket
            true_pid = self._obtenir_pid_via_socket(name)
            if true_pid:
                entry.pid = int(true_pid)
                entry.meta["pid_module"] = int(true_pid)
                entry.ppid = self._get_parent_pid(entry.pid)
                self.system.logger.info(f"[🔎] PID réel reçu via socket : {true_pid}")
            else:
                self.system.logger.warning(f"[❌] Impossible d’obtenir le PID réel de '{name}' via socket.")

            self.system.logger.info(f"🔗 Registre utilisé ici (ID): {id(self.system.registre)}")
     
            """
            if not self._verifier_socket_module(name):
                proc.terminate()
                return
            """

            # ✅ enregistrement du processus dans le registre
            self.system.logger.debug(f"[🧾] Processus '{name}' enregistré avec PID {proc.pid}")

        except Exception as e:
            if entry is not None:
                entry.en_cours = False
            self.system.errors.report(
                e,
                code=ErrorCodes.KERNEL_PROCESS_START_FAILED,
                component="masterkernel.process",
                operation="run",
                entry=entry,
                state="CRASHED",
                context={"process_name": name},
            )

    def _register_process(self, name: str, process: subprocess.Popen, entry: SubprocessEntry) -> None:
        """Publie un nouveau lancement et réarme le suivi pour cette instance."""
        with self._state_lock:
            self._reported_exit_processes.pop(name, None)
            self.process_registry[name] = process
            self.entry_registry[name] = entry

    def stop(self, name: str):
        """Arrête un subprocess sans concurrence avec les sondages runtime."""
        with self._state_lock:
            self._stop_locked(name)

    def _stop_locked(self, name: str):
        """Arrête le subprocess en tenant le verrou d'état."""
        proc = self.process_registry.get(name)
        entry = self.entry_registry.get(name)
        if proc is None:
            self.system.logger.warning(
                "Arrêt subprocess '%s' : aucune référence Popen dans le registre.", name
            )
        else:
            self.system.logger.info(
                "Arrêt subprocess '%s' (PID %s) : returncode avant arrêt=%s.",
                name, proc.pid, proc.poll(),
            )
        # Une sortie antérieure à la demande d'arrêt doit rester un échec.
        if (proc is not None and proc.poll() is not None and entry
                and entry.desired_state != "STOPPED" and entry.state not in ("CRASHED", "ERROR")):
            self.is_alive(name)
        if entry:
            entry.set_desired("STOPPED")
            if proc and proc.poll() is None:
                entry.set_state("STOPPING")

        try:
            if entry and entry.meta.get("pid_module"):
                try:
                    os.kill(int(entry.meta["pid_module"]), signal.SIGTERM)
                except ProcessLookupError:
                    pass
            if proc and proc.poll() is None:
                if entry and entry.meta.get("kill_descendants"):
                    self._terminate_descendants(proc.pid)
                proc.terminate()
                self.system.logger.info(
                    "Arrêt subprocess '%s' (PID %s) : SIGTERM envoyé.", name, proc.pid
                )
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    self.system.logger.warning(
                        "Arrêt subprocess '%s' (PID %s) : délai SIGTERM dépassé; SIGKILL envoyé.",
                        name, proc.pid,
                    )
                    proc.kill()
                    proc.wait(timeout=2)
                self.system.logger.info(
                    "Arrêt subprocess '%s' (PID %s) terminé : returncode=%s.",
                    name, proc.pid, proc.returncode,
                )
            if entry and (proc is None or proc.poll() is not None):
                entry.en_cours = False
                entry.en_ligne = False
                # Une sortie déjà constatée en échec reste visible.
                if entry.state not in ("CRASHED", "ERROR"):
                    entry.set_state("STOPPED")
        except Exception as exc:
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_PROCESS_STOP_FAILED,
                component="masterkernel.process",
                operation="stop",
                entry=entry,
                state="CRASHED",
                context={"process_name": name},
            )
        finally:
            # Conserver le handle d'un processus encore vivant en cas d'échec.
            # Il reste ainsi observable et un nouvel arrêt peut être tenté.
            if proc is None or proc.poll() is not None:
                self.process_registry.pop(name, None)
                self._reported_exit_processes.pop(name, None)

    def alive_names(self) -> list[str]:
        """Retourne les processus supervisés dont la sortie n'est pas confirmée."""
        with self._state_lock:
            return sorted(name for name, proc in self.process_registry.items()
                          if proc.poll() is None)

    @staticmethod
    def _terminate_descendants(pid: int) -> None:
        """Arrête les descendants d'un worker avant de fermer son processus parent."""
        try:
            parent = psutil.Process(pid)
            children = parent.children(recursive=True)
        except (psutil.Error, TypeError, ValueError):
            return
        for child in reversed(children):
            try:
                child.terminate()
            except psutil.Error:
                continue
        _gone, alive = psutil.wait_procs(children, timeout=2)
        for child in alive:
            try:
                child.kill()
            except psutil.Error:
                pass


    def stop_all(self):
        """Arrête tous les subprocess gérés."""
        with self._state_lock:
            names = list(self.process_registry)
            snapshot = [
                (name, process.pid, process.poll())
                for name, process in self.process_registry.items()
            ]
        self.system.logger.info(
            "process_manager.stop_all(): processus enregistrés=%s", snapshot
        )
        # Les dépendants démarrés en dernier s'arrêtent en premier :
        # app_core et les modules gardent MasterBus disponible pendant leur arrêt.
        for name in reversed(names):
            self.stop(name)
        self.system.logger.info("process_manager.stop_all(): arrêt terminé.")

    def is_alive(self, name: str) -> bool:
        """
        Observe l'état du processus géré et publie sa fin une seule fois.
        Les processus lancés dans un terminal visible gardent le contrôle
        secondaire par psutil après la fermeture du lanceur de terminal.
        """
        with self._state_lock:
            proc = self.process_registry.get(name)
            entry = self.entry_registry.get(name)

            if proc:
                return_code = proc.poll()
                if return_code is None:
                    if entry:
                        entry.en_cours = True
                        entry.set_state("RUNNING")
                    return True

                # Toute sortie non sollicitée est inattendue, code 0 compris.
                expected_exit_codes = (
                    entry.meta.get("expected_exit_codes", []) if entry else []
                )
                expected_exit = return_code in expected_exit_codes
                stopped_as_requested = bool(
                    entry and (entry.desired_state == "STOPPED" or expected_exit)
                )
                if entry:
                    if expected_exit:
                        entry.set_desired("STOPPED")
                    entry.en_cours = False
                    entry.en_ligne = False
                    entry.set_state(
                        "STOPPED" if stopped_as_requested else "CRASHED",
                        error=None if stopped_as_requested else f"code retour {return_code}",
                    )

                already_reported = self._reported_exit_processes.get(name) is proc
                if not already_reported:
                    self._reported_exit_processes[name] = proc
                    if entry and not stopped_as_requested:
                        self.system.errors.report(
                            RuntimeError(f"Processus terminé avec le code {return_code}"),
                            code=ErrorCodes.KERNEL_PROCESS_UNEXPECTED_EXIT,
                            component="masterkernel.process",
                            operation="monitor_exit",
                            entry=entry,
                            state="CRASHED",
                            context={
                                "process_name": name,
                                "return_code": return_code,
                                "pid": proc.pid,
                            },
                        )
                    self.system.logger.warning(
                        "[⚠️] Processus '%s' terminé (code %s, PID %s).",
                        name, return_code, proc.pid,
                    )

                # Popen est la source de vérité pour un processus directement
                # lancé. N'identifie pas un autre processus par sous-chaîne.
                if not entry or not entry.terminal:
                    return False

            # psutil reste utile pour les lanceurs graphiques et les entrées
            # historiques pour lesquelles aucun Popen n'est enregistré.
            for process in psutil.process_iter(["pid", "cmdline"]):
                try:
                    cmd = process.info["cmdline"]
                    if (
                        cmd
                        and any(name in part for part in cmd)
                        and (self.system.python_path in cmd[0] or "python" in cmd[0])
                    ):
                        self.system.logger.debug(
                            "[🔍] Processus Python '%s' toujours actif via psutil (PID %s)",
                            name, process.pid,
                        )
                        if entry:
                            entry.pid = process.pid
                            entry.ppid = process.ppid()
                            entry.en_cours = True
                            entry.set_state("RUNNING")
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue

            return False

    @staticmethod
    def _get_parent_pid(pid: int | None) -> int | None:
        """Lit le PPID réel du processus suivi, sans faire échouer son lancement."""
        if pid is None:
            return None
        try:
            return psutil.Process(int(pid)).ppid()
        except (psutil.Error, TypeError, ValueError):
            return None

    def refresh_status(self) -> None:
        """Observe les processus; chaque fin ne produit qu'une transition."""
        with self._state_lock:
            names = list(self.process_registry)
        for name in names:
            self.is_alive(name)

    def est_enregistre_et_vivant(self, name: str) -> bool:
        """Retourne vrai si le processus est enregistré et actif."""
        return name in self.process_registry and self.is_alive(name)

    def list(self):
        """Retourne l’état de tous les subprocess enregistrés."""
        return {
            name: "✅ actif" if self.is_alive(name) else "❌ terminé"
            for name in self.process_registry
        }

    def _verifier_socket_module(self, module_name, timeout=5) -> bool:
        """Tente de se connecter à la socket du module pour vérifier qu’il répond"""
        socket_path = f"/tmp/masterapp_{module_name}.sock"
        debut = time.time()

        while time.time() - debut < timeout:
            if os.path.exists(socket_path):
                try:
                    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                        client.connect(socket_path)
                        client.sendall(b"status")
                        reponse = client.recv(1024).decode().strip()
                        return "en cours" in reponse.lower()
                except Exception:
                    pass
            time.sleep(0.2)

        return False

    def _obtenir_pid_via_socket(self, module_name: str, timeout=5):
        """Demande le PID réel du module via sa socket UNIX"""
        socket_path = f"/tmp/masterapp_{module_name}.sock"
        debut = time.time()

        while time.time() - debut < timeout:
            if os.path.exists(socket_path):
                try:
                    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
                        client.connect(socket_path)
                        client.sendall(b"pid")
                        return client.recv(1024).decode().strip()
                except Exception:
                    pass
            time.sleep(0.2)

        return None
