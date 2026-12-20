# system/system_manager_thread.py

import os
import threading
import time

from masterkernel.system.system_registre import (
    DesiredState,
    EntryState,
    ThreadEntry,
)
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError


class ManagerThread:
    """Gestionnaire unique des threads démarrés par MasterLib."""

    def __init__(self, system_ref):
        self.system = system_ref
        self.registre = system_ref.registre
        self.threads = {}
        self.entries = {}
        self._launch_counts = {}
        self._lock = threading.RLock()

    def get_current_entry(self):
        """Retourne l'entrée du thread géré qui appelle actuellement le gestionnaire."""
        current = threading.current_thread()
        with self._lock:
            for name, thread in self.threads.items():
                if thread is current:
                    return self.entries.get(name)
        return None

    def _root_entry_id(self) -> str | None:
        """Retourne le processus noyau comme parent par défaut, s'il est enregistré."""
        entries = self.registre.get_by_type("kernel")
        return entries[0].id if entries else None

    def run(self, name: str, cible, *args, owner_name: str = "system",
            parent_entry_id: str | None = None, daemon: bool = True, **kwargs):
        """Enregistre puis démarre un thread et retourne son handle."""
        with self._lock:
            creator_entry = self.get_current_entry()
            resolved_parent_id = (
                creator_entry.id if creator_entry is not None
                else parent_entry_id or self._root_entry_id()
            )
            managed_name = name
            current = self.threads.get(managed_name)
            if current is not None and current.is_alive():
                current_entry = self.entries.get(managed_name)
                if current_entry and current_entry.parent_entry_id == resolved_parent_id:
                    self.system.logger.warning(f"[⚠️] Thread '{managed_name}' déjà actif.")
                    return current
                parent = self.registre.get_by_id(resolved_parent_id) if resolved_parent_id else None
                scope = parent.nom if parent else owner_name
                base_name = f"{scope}/{name}"
                managed_name = base_name
                suffix = 2
                while managed_name in self.threads and self.threads[managed_name].is_alive():
                    candidate = self.entries.get(managed_name)
                    if candidate and candidate.parent_entry_id == resolved_parent_id:
                        self.system.logger.warning(f"[⚠️] Thread '{managed_name}' déjà actif.")
                        return self.threads[managed_name]
                    managed_name = f"{base_name}#{suffix}"
                    suffix += 1

            # Le handle associé à ce nom va être remplacé. L'ancienne
            # génération reste dans l'historique du registre mais elle n'est
            # plus désirée active, même si sa sortie était un CRASHED/ERROR.
            previous = self.threads.get(managed_name)
            previous_entry = self.entries.get(managed_name)
            if previous is not None and not previous.is_alive() and previous_entry is not None:
                previous_entry.set_desired(DesiredState.STOPPED)

            entry = ThreadEntry(managed_name)
            entry.source = owner_name
            # Le PID est celui du processus hôte; le TID est celui du nouveau thread.
            entry.pid = os.getpid()
            entry.parent_entry_id = resolved_parent_id
            entry.meta.update({"owner": owner_name, "thread_name": managed_name, "requested_name": name})
            if resolved_parent_id:
                entry.ajouter_relation(resolved_parent_id)
            # Conserve aussi le lien au composant demandé par l'appelant, s'il diffère.
            if parent_entry_id and parent_entry_id != resolved_parent_id:
                entry.ajouter_relation(parent_entry_id)
            entry.restart_count = self._launch_counts.get(managed_name, 0)
            self._launch_counts[managed_name] = entry.restart_count + 1
            entry.set_desired(DesiredState.RUNNING)
            entry.set_state(EntryState.STARTING)
            self.registre.ajouter(entry)
            self.entries[managed_name] = entry

            def wrapper():
                entry.tid = threading.get_native_id()
                entry.is_daemon = threading.current_thread().daemon
                entry.set_state(EntryState.RUNNING)
                entry.heartbeat()
                self.system.logger.info(
                    f"[🧵] Thread '{managed_name}' actif (PID {entry.pid}, TID {entry.tid}, propriétaire {owner_name})."
                )
                try:
                    cible(*args, **kwargs)
                except Exception as exc:
                    self.system.errors.report(
                        exc,
                        code=ErrorCodes.KERNEL_THREAD_UNHANDLED_EXCEPTION,
                        component="masterkernel.thread",
                        operation="run",
                        entry=entry,
                        state=EntryState.CRASHED.value,
                        context={"thread_name": managed_name, "owner": owner_name},
                    )
                else:
                    entry.set_desired(DesiredState.STOPPED)
                    entry.set_state(EntryState.STOPPED)

            thread = threading.Thread(target=wrapper, name=managed_name, daemon=daemon)
            # Publie le handle avant start() : le thread enfant peut créer ses propres enfants dès son entrée.
            self.threads[managed_name] = thread
            try:
                thread.start()
            except Exception as exc:
                self.threads.pop(managed_name, None)
                self.system.errors.report(
                    exc,
                    code=ErrorCodes.KERNEL_THREAD_START_FAILED,
                    component="masterkernel.thread",
                    operation="start",
                    entry=entry,
                    state=EntryState.CRASHED.value,
                    context={"thread_name": managed_name, "owner": owner_name},
                )
                raise
            entry.tid = thread.native_id
            self.system.logger.info(
                f"[🧵] Thread '{managed_name}' démarré (PID {entry.pid}, TID {entry.tid})."
            )
            return thread

    def adopt_current(
        self, name: str, *, owner_name: str = "kernel",
        parent_entry_id: str | None = None,
    ) -> ThreadEntry:
        """Enregistre le thread principal déjà créé par Python sans le redémarrer."""
        current = threading.current_thread()
        with self._lock:
            existing = self.threads.get(name)
            if existing is current:
                return self.entries[name]
            if existing is not None and existing.is_alive():
                raise MasterLibError(
                    ErrorCodes.KERNEL_THREAD_NAME_CONFLICT,
                    f"Un thread actif porte déjà le nom '{name}'.",
                    component="masterkernel.thread",
                    operation="adopt_current",
                    context={"thread_name": name},
                )

            entry = ThreadEntry(name)
            entry.source = owner_name
            entry.pid = os.getpid()
            entry.tid = threading.get_native_id()
            entry.is_daemon = current.daemon
            entry.parent_entry_id = parent_entry_id or self._root_entry_id()
            entry.meta.update({
                "owner": owner_name,
                "thread_name": name,
                "adopted": True,
            })
            if entry.parent_entry_id:
                entry.ajouter_relation(entry.parent_entry_id)
            entry.set_desired(DesiredState.RUNNING)
            entry.set_state(EntryState.RUNNING)
            self.registre.ajouter(entry)
            self.threads[name] = current
            self.entries[name] = entry
            return entry

    def finish_current(
        self,
        name: str,
        error: str | None = None,
        error_code: str | None = None,
        error_id: str | None = None,
    ) -> None:
        """Enregistre la fin du thread courant adopté par le gestionnaire."""
        entry = self.entries.get(name)
        if entry and self.threads.get(name) is threading.current_thread():
            entry.set_desired(DesiredState.STOPPED)
            entry.set_state(
                EntryState.CRASHED if error else EntryState.STOPPED,
                error=error,
                error_code=error_code,
                error_id=error_id,
            )

    def alive_names(self, *, exclude_names: set[str] | None = None) -> list[str]:
        """Retourne les threads gérés encore vivants, hors exclusions."""
        excluded = exclude_names or set()
        with self._lock:
            return sorted(name for name, thread in self.threads.items()
                          if name not in excluded and thread.is_alive())

    def is_alive(self, name: str) -> bool:
        thread = self.threads.get(name)
        return bool(thread and thread.is_alive())

    def join(self, name: str, timeout: float | None = None) -> None:
        thread = self.threads.get(name)
        if thread and thread is not threading.current_thread():
            thread.join(timeout=timeout)

    def request_stop(self, name: str) -> None:
        """Signale l'arrêt souhaité; le worker doit sortir coopérativement."""
        entry = self.entries.get(name)
        thread = self.threads.get(name)
        if entry:
            entry.set_desired(DesiredState.STOPPED)
            if thread and thread.is_alive():
                entry.set_state(EntryState.STOPPING)

    def request_stop_owner(self, owner_name: str) -> None:
        with self._lock:
            names = [name for name, entry in self.entries.items()
                     if entry.source == owner_name]
        for name in names:
            self.request_stop(name)

    def join_all(
        self, timeout: float = 5, *, exclude_names: set[str] | None = None,
    ) -> None:
        """Attend les threads connus jusqu'à une échéance globale, hors thread appelant."""
        current = threading.current_thread()
        deadline = time.monotonic() + max(0.0, timeout)
        excluded = exclude_names or set()
        with self._lock:
            threads = list(self.threads.items())
        for name, thread in threads:
            if name in excluded:
                continue
            if not thread.is_alive() or thread is current:
                continue
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                self.system.logger.warning(
                    "Délai global de fermeture des threads atteint; thread encore actif : %s",
                    name,
                )
                break
            self.system.logger.info(f"[🕓] Attente du thread : {name}")
            thread.join(timeout=remaining)

    def join_owner(self, owner_name: str, timeout: float = 5) -> None:
        """Attend les threads appartenant au composant demandé."""
        current = threading.current_thread()
        with self._lock:
            selected = [(name, thread) for name, thread in self.threads.items()
                        if self.entries.get(name)
                        and self.entries[name].source == owner_name]
        for _name, thread in selected:
            if thread.is_alive() and thread is not current:
                thread.join(timeout=timeout)

    def list(self):
        return {name: "✅ actif" if thread.is_alive() else "❌ terminé"
                for name, thread in self.threads.items()}
