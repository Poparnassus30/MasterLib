"""Contrôleur de cycle de vie des modules, exécuté dans le processus Kernel."""

from __future__ import annotations

from pathlib import Path
import threading
import time
import uuid

from masterbus import MasterBusClient
from masterkernel.system.system_registre import DesiredState, EntryState, JobEntry, ModuleEntry
from masterservice.errors import ErrorCodes
from mastermodule.catalog import ModuleCatalog


class ModuleController:
    """Supervise les processus module et relaie leurs commandes via MasterBus."""

    COMPONENT_ID = "masterkernel.modules"
    READY_TOPIC = "module.runtime.ready"
    SUBMIT_TOPIC = "module.job.submit"
    STATUS_TOPIC = "module.job.status"
    UML_REFRESH_TOPIC = "module.uml.refresh"
    EXECUTE_TOPIC = "module.job.execute"
    COMPLETED_TOPIC = "module.job.completed"
    FAILED_TOPIC = "module.job.failed"
    MAX_CONCURRENT_JOBS = 4
    REQUEST_ORIGINS = frozenset({
        "user.manual", "system.manual", "system.ai", "system.sequence",
    })

    def __init__(self, system, paths, kernel_entry, bus_endpoint) -> None:
        self.system = system
        self.paths = paths
        self.kernel_entry = kernel_entry
        self.bus_endpoint = bus_endpoint
        self.client: MasterBusClient | None = None
        self.entry = self.system.registre.creer_composant_runtime(
            "masterkernel.modules", "service", source="kernel",
            parent_id=kernel_entry.id,
            meta={"managed_by": "MasterKernel", "transport": "MasterBus"},
        )
        catalog = ModuleCatalog.installed()
        self.modules = catalog.discover()
        for error in catalog.errors:
            self.system.logger.warning("Manifeste module refusé : %s", error)
        self.module_entries: dict[str, ModuleEntry] = {}
        self._register_catalog()
        self._stop_event = threading.Event()
        self._cancel_event = threading.Event()
        self._state_lock = threading.Lock()
        self._thread = None
        self._ready_lock = threading.Lock()
        self._ready_events: dict[str, threading.Event] = {}
        self._slots = threading.BoundedSemaphore(self.MAX_CONCURRENT_JOBS)
        self._thread_manager = None
        self._job_clients: dict[str, MasterBusClient] = {}
        self._job_clients_lock = threading.Lock()
        self._module_locks = {module_id: threading.Lock() for module_id in self.modules}
        self._last_bus_error: tuple[str, str] | None = None

    @property
    def is_running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())

    def _register_catalog(self) -> None:
        """Expose les modules déclarés dans le registre sans démarrer leur code."""
        for module_id, (manifest, module_root) in self.modules.items():
            existing = self.system.registre.get_by_name(manifest.name)
            if existing:
                entry = next((item for item in existing if item.type == "module"), None)
            else:
                entry = None
            if entry is None:
                entry = ModuleEntry(manifest.name, module_id, execution_mode=manifest.execution_mode)
                entry.source = "masterkernel.module_catalog"
                entry.parent_entry_id = self.kernel_entry.id
                entry.ajouter_relation(self.kernel_entry.id)
                entry.set_desired(DesiredState.STOPPED)
                entry.set_state(EntryState.STOPPED)
                entry.meta.update({
                    "version": manifest.version,
                    "model_module_dir": module_root.name,
                    "description": manifest.description,
                    "capabilities": list(manifest.capabilities),
                    "job_available": manifest.job_available,
                    "commands": [command.name for command in manifest.commands],
                })
                self.system.registre.ajouter(entry)
            else:
                # Le registre peut contenir une entrée persistée d'une version
                # antérieure : le manifeste courant reste l'autorité descriptive.
                entry.module_nom = module_id
                entry.execution_mode = manifest.execution_mode
                entry.meta.update({
                    "version": manifest.version,
                    "model_module_dir": module_root.name,
                    "description": manifest.description,
                    "capabilities": list(manifest.capabilities),
                    "job_available": manifest.job_available,
                    "commands": [command.name for command in manifest.commands],
                })
                entry.touch()
            self.module_entries[module_id] = entry

    def start(self, thread_manager, *, parent_entry_id: str | None = None) -> None:
        """Inscrit le contrôleur au bus et démarre son consommateur supervisé."""
        if self.is_running:
            return
        client = MasterBusClient(
            self.bus_endpoint, self.COMPONENT_ID,
            credential=self.system.bus_authority.issue(self.COMPONENT_ID, "controller"),
            node_id=str(self.system.uuid_noeud), timeout=2.0,
        )
        client.connect((self.READY_TOPIC,))
        self.client = client
        self._thread_manager = thread_manager
        self._stop_event.clear()
        self._cancel_event.clear()
        self.entry.set_desired(DesiredState.RUNNING)
        self.entry.set_state(EntryState.RUNNING)
        try:
            self._thread = thread_manager.run(
                "masterkernel.modules.bus", self._serve,
                owner_name="kernel", parent_entry_id=parent_entry_id,
            )
        except Exception:
            self.client = None
            try:
                client.close()
            except Exception:
                pass
            self.entry.set_state(EntryState.CRASHED)
            raise

    def stop(self) -> None:
        """Arrête le consommateur et laisse ManagerSubprocess fermer les jobs."""
        # Publier la demande avant de libérer le consommateur : il peut
        # terminer pendant wake() et doit rester l'auteur de l'état terminal.
        with self._state_lock:
            if self._stop_event.is_set():
                return
            self.entry.set_desired(DesiredState.STOPPED)
            if self.entry.state not in (EntryState.STOPPED.value,
                                        EntryState.CRASHED.value, EntryState.ERROR.value):
                self.entry.set_state(EntryState.STOPPING if self.is_running else EntryState.STOPPED)
            self._stop_event.set()
        client = self.client
        if client is not None:
            try:
                client.wake()
            except Exception:
                pass
        self._cancel_jobs()

    def _cancel_jobs(self) -> None:
        """Ferme l'admission et réveille les jobs, sans fermer leur canal de résultat."""
        with self._state_lock:
            if self._cancel_event.is_set():
                return
            self._cancel_event.set()
        with self._ready_lock:
            for ready in self._ready_events.values():
                ready.set()
        with self._job_clients_lock:
            job_clients = tuple(self._job_clients.values())
        for job_client in job_clients:
            try:
                job_client.wake()
            except Exception:
                pass

    def drain_jobs(self, timeout: float = 8.0) -> bool:
        """Annule les jobs admis et attend leur sortie, avec MasterBus encore actif."""
        deadline = time.monotonic() + timeout
        self._cancel_jobs()
        acquired = 0
        try:
            # L'admission est désormais fermée. Chaque slot libéré correspond
            # à un job finalisé et nettoyé (ou à une admission abandonnée).
            for _ in range(self.MAX_CONCURRENT_JOBS):
                if not self._slots.acquire(timeout=max(0.0, deadline - time.monotonic())):
                    self.system.logger.warning("Délai de finalisation des jobs atteint; arrêt supervisé poursuivi.")
                    return False
                acquired += 1
            return True
        finally:
            for _ in range(acquired):
                self._slots.release()

    def _serve(self) -> None:
        """Attend les commandes et notifications de préparation sans polling à vide."""
        client = self.client
        if client is None:
            return
        try:
            while not self._stop_event.is_set():
                try:
                    message = client.receive()
                except Exception as exc:
                    if self._stop_event.is_set():
                        break
                    self._report_bus_error(exc)
                    self._stop_event.wait(0.2)
                    try:
                        client.connect((self.READY_TOPIC,))
                    except Exception:
                        continue
                    continue
                if message is None:
                    continue
                if message.kind == "event" and message.topic == self.READY_TOPIC:
                    with client.processing(message):
                        job_id = message.payload.get("job_id")
                        if isinstance(job_id, str):
                            with self._ready_lock:
                                ready = self._ready_events.get(job_id)
                            if ready is not None:
                                ready.set()
                    continue
                if message.kind == "request" and message.topic == self.SUBMIT_TOPIC:
                    with client.processing(message):
                        self._accept_job(client, message)
                elif message.kind == "request" and message.topic == self.UML_REFRESH_TOPIC:
                    with client.processing(message):
                        self._accept_uml_refresh(client, message)
                elif message.kind == "request" and message.topic == self.STATUS_TOPIC:
                    try:
                        with client.processing(message):
                            client.reply(message, self._job_status(message.payload))
                    except Exception as exc:
                        self._report_bus_error(exc)
                else:
                    client.ignore(message)
        finally:
            try:
                client.close()
            except Exception:
                pass
            self.client = None
            with self._state_lock:
                if self._stop_event.is_set():
                    self.entry.set_state(EntryState.STOPPED)
                else:
                    self.entry.set_state(EntryState.CRASHED)

    def _job_status(self, payload: dict) -> dict:
        """Relit un job encore présent dans le registre de cette instance."""
        job_id = payload.get("job_id") if isinstance(payload, dict) else None
        if not isinstance(job_id, str) or not 0 < len(job_id) <= 128:
            return {"found": False}
        for entry in self.system.registre.get_by_type("job"):
            if entry.meta.get("job_id") != job_id:
                continue
            status = entry.status.upper()
            terminal = (
                status in {"COMPLETED", "FAILED", "CANCELLED"}
                and entry.state in {EntryState.STOPPED.value, EntryState.ERROR.value, EntryState.CRASHED.value}
            )
            result = {
                "found": True, "job_id": job_id, "module_id": entry.meta.get("module_id"),
                "state": status if terminal or status in {"ACCEPTED", "STARTING", "RUNNING"} else "RUNNING",
                "request_context": entry.meta.get("request_context"),
            }
            if terminal:
                if entry.meta.get("output_directory"):
                    result["output_directory"] = entry.meta["output_directory"]
                if status == "COMPLETED":
                    result["result"] = entry.result
                elif isinstance(entry.result, dict):
                    result["error"] = entry.result.get("error")
            return result
        return {"found": False}

    def _accept_uml_refresh(self, client: MasterBusClient, message) -> None:
        """Adaptateur d'action fixe : admission et périmètre appartiennent au noyau."""
        actor = f"{self.system.app_name}.masterihm.web.uml"
        if (message.source_component_id != "masterkernel.service.manager.forwarder"
                or message.payload != {"actor_id": actor}):
            client.reply(message, {"accepted": False, "error": "Action UML non autorisée."})
            return
        # Le consommateur du contrôleur sérialise les admissions ; ni le serveur HTTP
        # ni un onglet ne sont l'autorité de la déduplication.
        for entry in self.system.registre.get_by_type("job"):
            if (entry.meta.get("action") == "uml.refresh"
                    and not (entry.status in {"completed", "failed", "cancelled"}
                             and entry.state in {EntryState.STOPPED.value,
                                                 EntryState.ERROR.value, EntryState.CRASHED.value})):
                client.reply(message, {"accepted": True, "reused": True,
                                       "job_id": entry.meta.get("job_id"),
                                       "state": entry.status.upper()})
                return
        self._accept_job(client, message, action_payload={
            "module_id": "pyreverse", "command": "pyreverse.analyze",
            "arguments": {"source_path": str(self.paths.app_root), "mode": "full"},
            "request_context": {"origin": "user.manual", "actor_id": actor},
        })

    def _accept_job(self, client: MasterBusClient, message, *, action_payload=None) -> None:
        """Valide le job, répond vite au demandeur puis délègue le travail."""
        payload = message.payload if action_payload is None else action_payload
        if not isinstance(payload, dict):
            client.reply(message, {"accepted": False, "error": "Demande invalide."})
            return
        module_id = payload.get("module_id")
        command = payload.get("command")
        module = self.modules.get(module_id) if isinstance(module_id, str) else None
        try:
            if module is None:
                raise ValueError("Module inconnu ou non admis.")
            spec = module[0].command(command)
            arguments = spec.validate_arguments(payload.get("arguments"))
        except (OSError, RuntimeError, TypeError, ValueError, OverflowError) as exc:
            client.reply(message, {"accepted": False, "error": str(exc)})
            return

        requester_component_id = str(
            getattr(message, "source_component_id", "") or ""
        )
        raw_context = payload.get("request_context")
        if raw_context is None:
            # Compatibilité : les anciennes commandes CLI restent attribuées
            # à l’utilisateur ; les autres clients sont des demandeurs système.
            origin = (
                "user.manual"
                if requester_component_id.startswith("masterboot.cli.module.")
                else "system.manual"
            )
            actor_id = requester_component_id or "unknown"
        elif not isinstance(raw_context, dict):
            client.reply(message, {
                "accepted": False,
                "error": "request_context doit être un objet.",
            })
            return
        else:
            origin = raw_context.get("origin")
            actor_id = raw_context.get("actor_id", requester_component_id or "unknown")
            if not isinstance(origin, str) or origin not in self.REQUEST_ORIGINS:
                client.reply(message, {
                    "accepted": False,
                    "error": "request_context.origin n’est pas reconnu.",
                })
                return
            if not isinstance(actor_id, str) or not actor_id.strip():
                client.reply(message, {
                    "accepted": False,
                    "error": "request_context.actor_id doit être une chaîne non vide.",
                })
                return
        request_context = {
            "origin": origin,
            "actor_id": actor_id,
            "requester_component_id": requester_component_id or None,
        }
        with self._state_lock:
            if self._cancel_event.is_set() or self._stop_event.is_set():
                refusal = "Arrêt du contrôleur en cours."
            elif not self._slots.acquire(blocking=False):
                refusal = "La file de jobs MasterModule est pleine."
            else:
                refusal = None
        if refusal:
            client.reply(message, {"accepted": False, "error": refusal})
            return

        job_id = str(uuid.uuid4())
        job_entry = JobEntry(f"{module_id}:{job_id[:8]}", command)
        job_entry.parent_entry_id = self.module_entries[module_id].id
        job_entry.ajouter_relation(self.module_entries[module_id].id)
        job_entry.status = "accepted"
        job_entry.meta.update({
            "job_id": job_id,
            "module_id": module_id,
            "request_context": request_context,
        })
        if action_payload is not None:
            job_entry.meta["action"] = "uml.refresh"
        self.system.registre.ajouter(job_entry)
        try:
            client.reply(message, {
                "accepted": True,
                "job_id": job_id,
                "module_id": module_id,
                "state": "ACCEPTED",
                "request_context": request_context,
            })
        except Exception:
            self.system.registre.supprimer(job_entry.id)
            self._slots.release()
            return
        try:
            self._thread_manager.run(
                f"module.job.{job_id[:8]}", self._run_job,
                job_id, module_id, command, arguments,
                request_context, job_entry, message,
                owner_name="kernel", parent_entry_id=self.entry.id,
            )
        except Exception as exc:
            error = {"type": type(exc).__name__, "message": str(exc)}
            job_entry.status = "failed"
            job_entry.result = {"error": error}
            job_entry.set_desired(DesiredState.STOPPED)
            job_entry.set_state(EntryState.ERROR, error=str(exc))
            job_entry.touch()
            self._slots.release()
            self._publish_final(self.FAILED_TOPIC, {
                "job_id": job_id, "module_id": module_id,
                "state": "FAILED", "request_context": request_context, "error": error,
            }, parent=message)

    def _run_job(
        self, job_id, module_id, command, arguments,
        request_context, job_entry, parent_message=None,
    ) -> None:
        """Démarre le processus module, lui livre le job par MasterBus et publie le résultat."""
        module_lock = self._module_locks[module_id]
        module_lock.acquire()
        process_key = f"module.{module_id}.{job_id}"
        ready = threading.Event()
        module_entry = self.module_entries[module_id]
        try:
            if self._cancel_event.is_set():
                error = {"type": "Cancelled", "message": "Arrêt demandé avant le démarrage du job."}
                job_entry.status = "cancelled"
                job_entry.result = {"error": error}
                job_entry.set_desired(DesiredState.STOPPED)
                job_entry.set_state(EntryState.STOPPED)
                job_entry.touch()
                self._publish_final(self.FAILED_TOPIC, {
                    "job_id": job_id, "module_id": module_id, "state": "CANCELLED",
                    "request_context": request_context, "error": error,
                }, parent=parent_message)
                return
            _manifest, module_root = self.modules[module_id]
            component_id = f"{self.system.app_name}.{process_key}"
            with self._ready_lock:
                if self._cancel_event.is_set():
                    raise RuntimeError("Arrêt demandé avant le lancement du processus module.")
                self._ready_events[job_id] = ready
            job_entry.status = "starting"
            job_entry.set_state(EntryState.STARTING)
            job_entry.touch()
            module_entry.set_desired(DesiredState.RUNNING)
            module_entry.set_state(EntryState.STARTING)
            output_dir = self.paths.data_dir / "reports" / module_id / job_id
            if output_dir.exists() and any(output_dir.iterdir()):
                raise RuntimeError(
                    f"Le dossier de sortie du job {job_id} n’est pas vide."
                )
            output_dir.mkdir(parents=True, exist_ok=True)
            job_entry.meta["output_directory"] = str(output_dir)
            job_entry.touch()
            log_file = self.paths.logs_dir / "modules" / f"{module_id}.log"
            timeout = int(arguments.get("timeout_seconds", 300))
            process, process_entry = self.system.process_manager.run_script(
                process_key,
                Path(__file__).resolve().parent / "runtime.py",
                entry_name=f"module.{module_id}",
                cwd=self.paths.app_root,
                parent_entry_id=module_entry.id,
                env={
                    "MASTERLIB_MODULE_ID": module_id,
                    "MASTERLIB_JOB_ID": job_id,
                    "MASTERLIB_MODULE_ROOT": str(module_root),
                    "MASTERLIB_MODULE_LOG_FILE": str(log_file),
                    "MASTERLIB_COMPONENT_ID": component_id,
                    "MASTERLIB_BUS_CREDENTIAL": self.system.bus_authority.issue(component_id, "module"),
                },
                # Le runtime renvoie 0 après un job traité, même en échec
                # applicatif (l'échec est livré dans la réponse MasterBus).
                # Une sortie 1 signifie que le runtime lui-même a planté.
                expected_exit_codes=(0,),
                kill_descendants=True,
            )
            process_entry.meta.update({"module_id": module_id, "job_id": job_id})
            if not ready.wait(timeout=10.0):
                raise TimeoutError("Le processus module ne s'est pas inscrit auprès de MasterBus.")
            if self._cancel_event.is_set():
                raise RuntimeError("Arrêt demandé pendant l'inscription du module.")
            if process.poll() is not None:
                raise RuntimeError(f"Le processus module a quitté avant la commande (code {process.returncode}).")

            job_entry.status = "running"
            job_entry.set_state(EntryState.RUNNING)
            job_entry.touch()
            module_entry.set_state(EntryState.RUNNING)
            requester_id = f"masterkernel.module.job.{job_id}"
            requester = MasterBusClient(
                self.bus_endpoint, requester_id,
                credential=self.system.bus_authority.issue(requester_id, "job"),
                node_id=str(self.system.uuid_noeud), timeout=2.0,
            )
            try:
                requester.connect()
                with self._job_clients_lock:
                    if self._cancel_event.is_set():
                        raise RuntimeError("Arrêt demandé avant l'envoi du job.")
                    self._job_clients[job_id] = requester
                response = requester.request(
                    component_id,
                    self.EXECUTE_TOPIC,
                    {
                        "job_id": job_id,
                        "module_id": module_id,
                        "command": command,
                        **arguments,
                        "output_directory": str(output_dir),
                        "request_context": request_context,
                    },
                    timeout=min(max(timeout + 30, 30), 1860), parent=parent_message,
                )
            finally:
                with self._job_clients_lock:
                    self._job_clients.pop(job_id, None)
                try:
                    requester.close()
                except Exception:
                    # La réponse, si elle a été reçue, reste le résultat du job.
                    self.system.logger.exception("Échec de fermeture du client du job %s.", job_id)

            if response.get("ok"):
                job_entry.status = "completed"
                job_entry.result = response.get("result")
                job_entry.set_desired(DesiredState.STOPPED)
                job_entry.set_state(EntryState.STOPPED)
                event = {
                    "job_id": job_id, "module_id": module_id,
                    "state": "COMPLETED",
                    "request_context": request_context,
                    "output_directory": str(output_dir),
                    "result": response.get("result"),
                }
                topic = self.COMPLETED_TOPIC
            else:
                error = response.get("error") or {}
                job_entry.status = "failed"
                job_entry.result = {"error": error}
                job_entry.set_desired(DesiredState.STOPPED)
                job_entry.set_state(EntryState.ERROR, error=str(error.get("message", "Échec du job")))
                self.system.errors.report(
                    RuntimeError(str(error.get("message", "Échec du job module"))),
                    code=ErrorCodes.KERNEL_MODULE_SCAN_FAILED,
                    component=f"mastermodule.{module_id}", operation=command,
                    entry=job_entry, state=EntryState.ERROR.value,
                    context={"job_id": job_id, "module_id": module_id},
                )
                event = {
                    "job_id": job_id, "module_id": module_id, "state": "FAILED",
                    "request_context": request_context,
                    "output_directory": str(output_dir), "error": error,
                }
                topic = self.FAILED_TOPIC
            job_entry.touch()
            self._publish_final(topic, event, parent=parent_message)
            try:
                if process.poll() is None:
                    try:
                        process.wait(timeout=5)
                    except Exception:
                        self.system.process_manager.stop(process_key)
            except Exception:
                # Le résultat est déjà publié. Un échec de nettoyage ne doit
                # pas transformer un job terminé en second événement final.
                self.system.logger.exception("Échec du nettoyage du processus %s.", process_key)
        except Exception as exc:
            cancelled = self._cancel_event.is_set()
            error = ({"type": "Cancelled", "message": "Arrêt demandé pendant le job."}
                     if cancelled else {"type": type(exc).__name__, "message": str(exc)})
            job_entry.result = {"error": error}
            job_entry.status = "cancelled" if cancelled else "failed"
            job_entry.set_desired(DesiredState.STOPPED)
            job_entry.set_state(
                EntryState.STOPPED if cancelled else EntryState.ERROR,
                error=None if cancelled else str(exc),
            )
            job_entry.touch()
            if not cancelled:
                self.system.errors.report(
                    exc, code=ErrorCodes.KERNEL_MODULE_SCAN_FAILED,
                    component=f"mastermodule.{module_id}", operation="execute_job",
                    entry=job_entry, state=EntryState.ERROR.value,
                    context={"job_id": job_id, "module_id": module_id},
                )
            event = {
                "job_id": job_id, "module_id": module_id,
                "state": "CANCELLED" if cancelled else "FAILED",
                "request_context": request_context,
                "error": error,
            }
            if job_entry.meta.get("output_directory"):
                event["output_directory"] = job_entry.meta["output_directory"]
            self._publish_final(self.FAILED_TOPIC, event, parent=parent_message)
            try:
                self.system.process_manager.stop(process_key)
            except Exception:
                self.system.logger.exception("Échec de l'arrêt du processus module %s.", process_key)
        finally:
            with self._ready_lock:
                self._ready_events.pop(job_id, None)
            module_entry.set_desired(DesiredState.STOPPED)
            if module_entry.state != EntryState.CRASHED.value:
                module_entry.set_state(EntryState.STOPPED)
            self._slots.release()
            module_lock.release()

    def _publish_final(self, topic: str, payload: dict, *, parent=None) -> None:
        """Diffuse l'événement final sans interrompre le suivi du processus."""
        client = self.client
        if client is None:
            self.system.logger.warning("Événement final indisponible pour le job %s.", payload.get("job_id"))
            return
        try:
            if parent is None:
                client.publish(topic, payload)
            else:
                client.publish(topic, payload, parent=parent)
        except Exception as exc:
            self._report_bus_error(exc)

    def _report_bus_error(self, exc: Exception) -> None:
        """Évite de créer un incident par répétition d'une panne du broker."""
        code = getattr(exc, "code", ErrorCodes.KERNEL_BUS_HANDLER_FAILED)
        signature = (type(exc).__name__, str(code))
        if signature == self._last_bus_error:
            return
        self._last_bus_error = signature
        self.system.errors.report(
            exc, code=code, component="masterkernel.modules",
            operation="masterbus_receive", severity="warning",
        )
