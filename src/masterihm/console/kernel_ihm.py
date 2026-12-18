#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IHM Rich locale en lecture seule, cliente du MasterBus."""

from __future__ import annotations

import os
import time
from datetime import datetime
from pathlib import Path

import psutil

from rich.cells import cell_len
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from masterbus import MasterBusClient
from masterihm.service_ihm import ServiceIhm
from masterihm.synchronization import SnapshotSync
from masterservice.errors.exceptions import MasterLibError


class _ServiceIhmError(Exception):
    def __init__(self, error: dict) -> None:
        self.error = error
        super().__init__(error.get("message", "Erreur ServiceIhm"))


class KernelIhm:
    """Affiche un snapshot du registre; ne lit pas le clavier et n'envoie pas d'action."""

    def __init__(
        self,
        endpoint_file: str | Path,
        app_name: str = "MasterLib",
        monitor_pid_file: str | Path | None = None,
    ) -> None:
        self.endpoint_file = Path(endpoint_file)
        self.app_name = app_name
        self.monitor_pid_file = Path(monitor_pid_file) if monitor_pid_file else None
        self._monitor_start_time: float | None = None
        self.console = Console()
        self.client: MasterBusClient | None = None

    def _register_monitor_process(self) -> None:
        if self.monitor_pid_file is None:
            return
        self.monitor_pid_file.parent.mkdir(parents=True, exist_ok=True)
        self._monitor_start_time = psutil.Process(os.getpid()).create_time()
        temporary = self.monitor_pid_file.with_suffix(self.monitor_pid_file.suffix + ".tmp")
        temporary.write_text(
            f"{os.getpid()}\n{self._monitor_start_time:.6f}\n",
            encoding="utf-8",
        )
        try:
            os.chmod(temporary, 0o600)
        except OSError:
            pass
        temporary.replace(self.monitor_pid_file)

    def _unregister_monitor_process(self) -> None:
        if self.monitor_pid_file is None or self._monitor_start_time is None:
            return
        try:
            fields = self.monitor_pid_file.read_text(encoding="utf-8").splitlines()
            if (int(fields[0]) == os.getpid()
                    and abs(float(fields[1]) - self._monitor_start_time) <= 1.0):
                self.monitor_pid_file.unlink(missing_ok=True)
        except (OSError, ValueError, IndexError):
            pass
        self._monitor_start_time = None

    def _snapshot(self) -> dict:
        if self.client is None:
            self.client = MasterBusClient(
                self.endpoint_file,
                component_id=f"masterihm.rich.{os.getpid()}",
                credential_profile="rich",
                timeout=0.25,
            )
            self.client.connect((ServiceIhm.TOPIC_CHANGED, ServiceIhm.TOPIC_METRICS))
        response = self.client.request(
            ServiceIhm.COMPONENT_ID,
            ServiceIhm.TOPIC,
            {},
            timeout=1.5,
        )
        if not response.get("ok"):
            error = response.get("error")
            if isinstance(error, dict):
                raise _ServiceIhmError(error)
            raise RuntimeError(str(error or "Snapshot de supervision indisponible"))
        return response

    def close(self) -> None:
        """Désenregistre proprement le moniteur Rich lorsqu'il se ferme."""
        if self.client is None:
            return
        try:
            self.client.close()
        except Exception:
            pass
        self.client = None

    def generer_affichage(self, state: dict | None = None):
        try:
            state = state if state is not None else self._snapshot()
            snapshot = state.get("snapshot", {})
        except _ServiceIhmError as exc:
            error = exc.error
            return Panel(
                f"[bold]{error.get('code', 'MLIB.KERNEL.IHM.SNAPSHOT_UNAVAILABLE')}[/bold]\n"
                f"{error.get('message', 'Snapshot de supervision indisponible.')}\n"
                f"Identifiant : {error.get('error_id', '—')}",
                title=f"{self.app_name} — supervision Rich",
                border_style="red",
            )
        except MasterLibError as exc:
            return Panel(
                f"[bold]{exc.code}[/bold]\n{exc.message}",
                title=f"{self.app_name} — supervision Rich",
                border_style="red",
            )
        except Exception as exc:
            return Panel(
                f"Transport local indisponible : {exc}\n\nVérifie que le noyau est démarré.",
                title=f"{self.app_name} — supervision Rich",
                border_style="red",
            )

        status = snapshot.get("kernel", {})
        identity = snapshot.get("identity", {})
        transport = snapshot.get("transport", {})
        metrics = state.get("metrics", {})
        resources = metrics.get("system", {})
        entries = snapshot.get("registry", {}).get("entries", {})
        errors = snapshot.get("errors", [])
        process_summary = snapshot.get("process_summary", {})
        pid_count = process_summary.get("active_pid_count")
        monitor_count = process_summary.get("rich_monitor_count")
        pid_label = str(pid_count) if isinstance(pid_count, int) else "indéterminé"
        monitor_label = str(monitor_count) if isinstance(monitor_count, int) else "indéterminé"

        def formater_pourcentage(value) -> str:
            return f"{value:.1f}%" if isinstance(value, (int, float)) else "—"

        def formater_octets(value) -> str:
            if not isinstance(value, (int, float)):
                return "—"
            if value >= 1024 ** 3:
                return f"{value / (1024 ** 3):.1f} GiB"
            return f"{value / (1024 ** 2):.1f} MiB"

        memory_used = resources.get("memory_used_bytes")
        memory_total = resources.get("memory_total_bytes")
        memory_available = resources.get("memory_available_bytes")
        if isinstance(memory_used, (int, float)) and isinstance(memory_total, (int, float)):
            memory_summary = (
                f"{formater_octets(memory_used)} / {formater_octets(memory_total)} "
                f"({formater_pourcentage(resources.get('memory_percent'))}; "
                f"disponible {formater_octets(memory_available)})"
            )
        else:
            memory_summary = "—"
        header = Panel(
            f"État : [bold green]{status.get('state', 'inconnu')}[/bold green]   "
            f"PID : {status.get('pid', '—')}   "
            f"Démarré : {status.get('started_at') or '—'}\n"
            f"Transport : {transport.get('name', '—')} — {transport.get('endpoint', self.endpoint_file)}\n"
            f"Ressources système : CPU {formater_pourcentage(resources.get('cpu_percent'))}   "
            f"RAM {memory_summary}\n"
            f"UUID instance : {identity.get('node_id', '—')}\n"
            f"PID actifs connus : {pid_label}   Moniteurs Rich : {monitor_label}",
            title=f"{snapshot.get('app', self.app_name)} — MasterKernel",
            border_style="cyan",
        )

        entry_names = {
            entry_id: f"{entry.get('type', '—')}/{entry.get('nom', '—')}"
            for entry_id, entry in entries.items()
        }
        children = {}
        roots = []
        for entry_id, entry in entries.items():
            parent_id = entry.get("parent_entry_id")
            if parent_id in entries and parent_id != entry_id:
                children.setdefault(parent_id, []).append(entry_id)
            else:
                roots.append(entry_id)

        ordered_entries = []
        visited = set()

        def visit(
            entry_id: str,
            depth: int,
            indent: str = "",
            branch: str = "",
            is_last: bool = True,
        ) -> None:
            if entry_id in visited:
                return
            visited.add(entry_id)
            ordered_entries.append(
                (entry_id, entries[entry_id], depth, indent + branch)
            )
            child_ids = children.get(entry_id, [])
            child_indent = (
                indent + ("    " if is_last else "│   ")
                if branch else ""
            )
            for index, child_id in enumerate(child_ids):
                child_branch = "└── " if index == len(child_ids) - 1 else "├── "
                visit(
                    child_id,
                    depth + 1,
                    child_indent,
                    child_branch,
                    index == len(child_ids) - 1,
                )

        for root_id in roots:
            visit(root_id, 0)
        # Garde visibles les entrées orphelines ou les relations cycliques mal formées.
        for entry_id in entries:
            visit(entry_id, 0)

        # La largeur cible suit le chemin le plus long et la taille courante du terminal.
        longest_element = max(
            (
                cell_len(f"[{entry.get('type', '—')}] ")
                + cell_len(tree_prefix)
                + cell_len(str(entry.get("nom", "—")))
                + (cell_len(f" ({entry.get('execution_mode')})") if entry.get("execution_mode") else 0)
                for _entry_id, entry, _depth, tree_prefix in ordered_entries
            ),
            default=cell_len("Élément"),
        )
        fixed_columns_width = 73  # PID, TID, PPID, CPU, mémoire, durée et souhaité
        flexible_headers_width = cell_len("État / diagnostic") + cell_len("Relations")
        table_frame_width = 2 * 10 + 11  # padding des cellules et bordures Rich
        element_width_limit = max(
            cell_len("Élément"),
            self.console.size.width
            - fixed_columns_width
            - flexible_headers_width
            - table_frame_width,
        )
        element_width = min(longest_element, element_width_limit)

        def raccourcir_prefixe_arbre(prefix: str, largeur: int) -> str:
            """Compresse les niveaux anciens en gardant la branche la plus proche."""
            if cell_len(prefix) <= largeur:
                return prefix
            branche = next(
                (suffixe for suffixe in ("├── ", "└── ") if prefix.endswith(suffixe)),
                "",
            )
            if not branche:
                return "…" if largeur else ""
            if largeur < cell_len(branche):
                return "…" * largeur
            ancetres = prefix[:-len(branche)]
            budget_ancetres = largeur - cell_len(branche)
            if cell_len(ancetres) <= budget_ancetres:
                return prefix
            if budget_ancetres == 0:
                return branche
            groupes_a_garder = max(0, (budget_ancetres - 1) // 4)
            suffixe_ancetres = ancetres[-groupes_a_garder * 4:] if groupes_a_garder else ""
            return "…" + suffixe_ancetres + branche

        def formater_duree(entry: dict) -> str:
            """Affiche la durée depuis le dernier passage à RUNNING."""
            started_at = entry.get("started_at")
            if not started_at:
                return "—"
            try:
                debut = datetime.fromisoformat(started_at)
                fin_brute = entry.get("finished_at")
                fin = datetime.fromisoformat(fin_brute) if fin_brute else None
                if debut.tzinfo is None:
                    fin = fin.replace(tzinfo=None) if fin and fin.tzinfo else fin
                    maintenant = datetime.utcnow()
                else:
                    fin = fin.astimezone(debut.tzinfo) if fin else None
                    maintenant = datetime.now(debut.tzinfo)
                secondes = max(0, int(((fin or maintenant) - debut).total_seconds()))
            except (TypeError, ValueError, OverflowError):
                return "—"
            jours, reste = divmod(secondes, 86400)
            heures, reste = divmod(reste, 3600)
            minutes, secondes = divmod(reste, 60)
            horloge = f"{heures:02}:{minutes:02}:{secondes:02}"
            return f"{jours}j {horloge}" if jours else horloge

        # L'arbre porte la hiérarchie : pas de quadrillage entre ses lignes.
        # Le tableau est reconstruit à chaque snapshot, donc sa largeur suit aussi
        # les redimensionnements du terminal.
        table = Table(title="Registre local", expand=True)
        table.add_column(
            "Élément", width=element_width, no_wrap=True, overflow="ellipsis"
        )
        table.add_column("PID", justify="right", width=10, no_wrap=True)
        table.add_column("TID", justify="right", width=10, no_wrap=True)
        table.add_column("PPID", justify="right", width=10, no_wrap=True)
        # Colonnes réservées aux métriques système ajoutées dans une étape suivante.
        table.add_column("CPU", justify="right", width=8, no_wrap=True)
        table.add_column("Mémoire", justify="right", width=10, no_wrap=True)
        table.add_column(
            "État / diagnostic", ratio=2, no_wrap=True, overflow="ellipsis"
        )
        table.add_column("Durée active", justify="right", width=13, no_wrap=True)
        table.add_column("Souhaité", width=12, no_wrap=True)
        table.add_column(
            "Relations", style="dim", ratio=2, no_wrap=True, overflow="ellipsis"
        )

        for entry_id, entry, depth, tree_prefix in ordered_entries:
            pid = entry.get("pid")
            tid = entry.get("tid", entry.get("ident"))
            parent_id = entry.get("parent_entry_id")
            process_resources = metrics.get("processes", {}).get(entry_id, {})
            element = Text()
            type_label = f"[{entry.get('type', '—')}] "
            prefix_budget = max(
                0,
                element_width
                - cell_len(type_label)
                - cell_len(str(entry.get("nom", "—")))
                - (cell_len(f" ({entry.get('execution_mode')})") if entry.get("execution_mode") else 0),
            )
            element.append(
                raccourcir_prefixe_arbre(tree_prefix, prefix_budget),
                style="dim cyan",
            )
            # La branche commence au même bord pour tous les types d'entrée.
            element.append(type_label, style="magenta")
            element.append(str(entry.get("nom", "—")), style="cyan")
            execution_mode = entry.get("execution_mode")
            if execution_mode:
                element.append(f" ({execution_mode})", style="bold blue")
            structural_relations = {parent_id, *children.get(entry_id, [])}
            relations = ", ".join(
                entry_names.get(relation_id, relation_id)
                for relation_id in entry.get("relations", [])
                if relation_id not in structural_relations
            ) or "—"
            state_value = str(entry.get("state", "—"))
            state_style = {
                "RUNNING": "green",
                "STARTING": "yellow",
                "RESTARTING": "bold yellow",
                "STOPPING": "yellow",
                "STOPPED": "dim",
                "CRASHED": "bold red",
                "ERROR": "bold red",
                "UNKNOWN": "yellow",
            }.get(state_value, "white")
            state_text = Text(state_value, style=state_style)
            error_code = entry.get("last_error_code")
            if error_code and state_value in {"CRASHED", "ERROR"}:
                state_text.append(f" · {error_code}", style="bold red")
            table.add_row(
                element,
                str(pid if pid is not None else "—"),
                str(tid if tid is not None else "—"),
                str(entry.get("ppid") if entry.get("ppid") is not None else "—"),
                formater_pourcentage(process_resources.get("cpu_percent")),
                formater_octets(process_resources.get("memory_rss_bytes")),
                state_text,
                formater_duree(entry),
                str(entry.get("desired_state", "—")),
                relations,
            )

        error_table = Table(title="Incidents récents", expand=True)
        error_table.add_column("Heure", width=20, no_wrap=True)
        error_table.add_column("Code", width=43, no_wrap=True, overflow="ellipsis")
        error_table.add_column("Composant", width=28, no_wrap=True, overflow="ellipsis")
        error_table.add_column("Opération", width=22, no_wrap=True, overflow="ellipsis")
        error_table.add_column("Diagnostic", ratio=2, overflow="ellipsis")
        error_table.add_column("ID", width=36, no_wrap=True, overflow="ellipsis")
        for error in reversed(errors[-8:]):
            error_table.add_row(
                str(error.get("occurred_at", "—")),
                str(error.get("code", "—")),
                str(error.get("component", "—")),
                str(error.get("operation") or "—"),
                str(error.get("message", "—")),
                str(error.get("error_id", "—")),
            )
        if not errors:
            error_table.add_row("—", "Aucun incident récent", "—", "—", "—", "—")

        return Group(header, table, error_table)

    def _connection_display(self, state: dict, error: Exception):
        """Affiche la déconnexion et conserve le dernier snapshot comme données périmées."""
        notice = Panel(
            f"{error}\n\nNouvelle tentative de connexion à MasterBus en cours…",
            title=f"{self.app_name} — noyau déconnecté",
            border_style="red",
        )
        if state.get("snapshot"):
            return Group(notice, self.generer_affichage(state))
        return notice

    def run(self, refresh_seconds: float = 1.0, once: bool = False) -> int:
        """Suit le flux et recharge un snapshot après une perte ou une reconnexion."""
        sync = SnapshotSync(ServiceIhm.SNAPSHOT_SCHEMA_VERSION)
        state: dict = {}
        try:
            if once:
                try:
                    state = sync.install(self._snapshot())
                except Exception as exc:
                    self.console.print(self._connection_display(state, exc))
                    return 1
                self.console.print(self.generer_affichage(state))
                return 0

            self._register_monitor_process()
            retry_seconds = 0.5
            connected = False
            generation = 0
            last_metrics = 0.0
            with Live(
                Panel(
                    "Connexion à MasterBus et attente du snapshot ServiceIhm…",
                    title=f"{self.app_name} — supervision Rich",
                    border_style="yellow",
                ),
                refresh_per_second=1,
                auto_refresh=False,
                console=self.console,
                screen=True,
            ) as live:
                while True:
                    if not connected:
                        try:
                            state = sync.install(self._snapshot())
                            generation = self.client.connection_generation
                            last_metrics = time.monotonic()
                            connected = True
                            retry_seconds = 0.5
                            live.update(self.generer_affichage(state), refresh=True)
                        except Exception as exc:
                            self.close()
                            live.update(self._connection_display(state, exc), refresh=True)
                            time.sleep(retry_seconds)
                            retry_seconds = min(retry_seconds * 2.0, 5.0)
                            continue

                    try:
                        message = self.client.receive(timeout=1.0)
                        if self.client.connection_generation != generation:
                            raise RuntimeError("MasterBus a réinscrit le moniteur.")
                        if time.monotonic() - last_metrics > 5.0:
                            raise RuntimeError("Les métriques de ServiceIhm ne sont plus reçues.")
                        if message is None:
                            continue
                        if (
                            message.kind != "event"
                            or (message.topic == ServiceIhm.TOPIC_CHANGED
                                and message.source_component_id != ServiceIhm.COMPONENT_ID)
                            or (message.topic == ServiceIhm.TOPIC_METRICS
                                and message.source_component_id != ServiceIhm.METRICS_COMPONENT_ID)
                            or message.topic not in (ServiceIhm.TOPIC_CHANGED, ServiceIhm.TOPIC_METRICS)
                        ):
                            self.client.ignore(message)
                            continue
                        with self.client.processing(message):
                            if message.topic == ServiceIhm.TOPIC_CHANGED:
                                outcome = sync.apply_change(message.payload)
                            else:
                                outcome = sync.apply_metrics(message.payload)
                                if outcome == "applied":
                                    last_metrics = time.monotonic()
                        if outcome == "resync":
                            raise RuntimeError("Le flux de supervision a changé ou présente un écart.")
                        if outcome == "applied":
                            live.update(self.generer_affichage(state), refresh=True)
                    except Exception as exc:
                        connected = False
                        self.close()
                        live.update(self._connection_display(state, exc), refresh=True)
                        time.sleep(retry_seconds)
                        retry_seconds = min(retry_seconds * 2.0, 5.0)
        except KeyboardInterrupt:
            self.console.print("\n[dim]Supervision Rich fermée; le noyau continue.[/dim]")
            return 0
        finally:
            self.close()
            self._unregister_monitor_process()
