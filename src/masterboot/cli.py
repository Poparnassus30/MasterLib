#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
masterboot/cli.py

RÔLE
----
Point d'entrée CLI officiel du socle (repo MasterLib).

Ce module expose la commande console `master` (définie dans pyproject.toml)
et sert d'interface humaine/OS vers le processus de contrôle `masterboot`.

RESPONSABILITÉS
---------------
- Parser les arguments de ligne de commande.
- Déléguer start/stop/status/init à ProjectController.
- Soumettre un job de module au contrôleur du Kernel par MasterBus et afficher son résultat.
- Résoudre le contexte local (répertoire et endpoint du projet), sans exécuter le module
  directement dans le processus CLI.

RÈGLES D'OR
-----------
- Le CLI ne contient ni logique métier ni registre Kernel.
- Les modules restent exécutés et supervisés par MasterKernel.
- Le CLI reste stateless : il envoie la demande, attend le résultat, puis sort.

SÉQUENCE (résumé)
-----------------
Instance : utilisateur -> `master start/stop/status` -> ProjectController -> MasterKernel
Job : utilisateur -> `master <module> <commande>` -> MasterBus -> contrôleur MasterModule
      -> processus module supervisé par MasterKernel

EXEMPLES
--------
- master start
- master start reinerouge
- master status
- master reboot [--upgrade]
- master stop
- master pyreverse pyreverse.analyze --source ~/github/reinerouge --format svg
- master help
- master help pyreverse

NOTES
-----
Ce fichier est volontairement simple. Toute complexité (reconnexion, idempotence,
démarrage kernel, supervision) vit dans masterboot/controller.py.
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import shutil
import sys
import time
import uuid
from pathlib import Path
from masterservice.errors import ErrorCodes


def _discover_module_catalog():
    """Lit le catalogue installé, sans importer ni démarrer de module."""
    from mastermodule.catalog import ModuleCatalog

    catalog = ModuleCatalog.installed()
    return catalog.discover(), catalog.errors


def _module_help_epilog() -> str:
    """Présente le catalogue déclaré, sans modifier l'admission des jobs."""
    from io import StringIO
    from rich import box
    from rich.console import Console
    from rich.table import Table
    from rich.text import Text

    lines = ["Jobs module : master <module_id> [commande] [options]",
             "Modules déclarés dans les manifestes :"]
    modules, errors = _discover_module_catalog()
    if modules:
        # Argparse attend un epilog texte : rendu sans couleur, compatible
        # avec une redirection et adapté à la largeur du terminal.
        buffer = StringIO()
        width = shutil.get_terminal_size(fallback=(100, 24)).columns
        compact = width < 76
        console = Console(file=buffer, width=width, color_system=None, force_terminal=False)
        table = Table(box=box.ROUNDED, show_lines=True, padding=(0, 1))
        table.add_column("Module")
        if compact:
            table.add_column("Détails")
        else:
            table.add_column("Mode / admission")
            table.add_column("Commande(s)")
            table.add_column("Description")
        for module_id, (manifest, _) in sorted(modules.items()):
            state = "disponible" if manifest.job_available else "non admis"
            identity = module_id
            if manifest.name.casefold() != module_id.casefold():
                identity += f"\n{manifest.name}"
            identity += f"\nv{manifest.version}"
            mode = f"{manifest.execution_mode}\n{state}"
            commands = "\n".join(
                command.name + (" (défaut)" if command.name == manifest.default_command else "")
                for command in manifest.commands
            ) if manifest.job_available else "—"
            cells = (identity, mode, commands, manifest.description)
            if compact:
                cells = (identity, f"{mode}\n{commands}\n{manifest.description}")
            # Les chaînes d'un manifeste sont du texte, jamais du balisage Rich.
            table.add_row(*(Text(cell) for cell in cells))
        console.print(table)
        lines.append(buffer.getvalue().rstrip("\n"))
        lines.append("Aide détaillée : master help <module_id>")
        lines.append("Admission déclarative ; état et droits de l’instance non vérifiés.")
    else:
        lines.append("  Aucun module déclaré.")
    for error in errors:
        lines.append(f"  Manifeste refusé : {error}")
    return "\n".join(lines)


def _command_parser(manifest, command):
    parser = argparse.ArgumentParser(prog=f"master {manifest.module_id} {command.name}",
                                     description=command.description, allow_abbrev=False)
    for argument in command.arguments:
        argument.add_cli_argument(parser)
    parser.add_argument("--timeout-seconds", type=int, default=300,
                        help="Durée maximale du job : 1 à 1800 secondes (défaut 300).")
    parser.add_argument("--project-root", default=None, help="Racine du projet actif (défaut : dossier courant).")
    parser.add_argument("--project-name", default=None, help="Nom de l’instance active.")
    return parser


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="master",
        description="CLI MasterLib : cycle de vie du projet et soumission de jobs module.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=_module_help_epilog(),
    )

    sub = p.add_subparsers(dest="command", required=True)

    # --- start ---
    p_start = sub.add_parser(
        "start",
        help="Démarre ou reconnecte un projet (via masterboot).",
    )
    p_start.add_argument(
        "project_name",
        nargs="?",
        default=None,
        help="Nom du projet à démarrer (optionnel si config_projet.ini existe dans le dossier courant).",
    )
    p_start.add_argument(
        "--config",
        dest="config_path",
        default=None,
        help="Chemin explicite vers un fichier config_projet.ini (optionnel).",
    )
    p_start.add_argument(
        "--project-root",
        dest="project_root",
        default=None,
        help="Dossier racine du projet (par défaut: dossier courant).",
    )
    p_start.add_argument(
        "--debug",
        action="store_true",
        help="Active un mode debug côté masterboot (logs plus verbeux).",
    )

    # --- reboot, update et upgrade ---
    p_reboot = sub.add_parser(
        "reboot",
        help="Arrête le projet, prépare la mise à jour et redémarre.",
    )
    p_reboot.add_argument("project_name", nargs="?", default=None)
    p_reboot.add_argument("--project-root", default=None, help="Racine du projet.")
    p_reboot.add_argument("--config", dest="config_path", default=None)
    p_reboot.add_argument(
        "--upgrade", action="store_true",
        help="Appelle aussi le point d’entrée upgrade après update.",
    )
    for name in ("update", "upgrade"):
        maintenance = sub.add_parser(name, help=f"Point d’entrée {name}, non implémenté.")
        maintenance.add_argument("project_name", nargs="?", default=None)
        maintenance.add_argument("--project-root", default=None, help="Racine du projet.")
        maintenance.add_argument("--config", dest="config_path", default=None)

    # --- status ---
    p_status = sub.add_parser(
        "status",
        help="Affiche l'état du projet (via masterboot/kernel).",
    )
    p_status.add_argument(
        "project_name",
        nargs="?",
        default=None,
        help="Nom du projet (optionnel si lancé depuis le dossier projet).",
    )
    p_status.add_argument(
        "--config",
        dest="config_path",
        default=None,
        help="Chemin explicite vers un fichier config_projet.ini (optionnel).",
    )
    p_status.add_argument(
        "--project-root",
        dest="project_root",
        default=None,
        help="Dossier racine du projet (par défaut: dossier courant).",
    )

    # --- stop ---
    p_stop = sub.add_parser(
        "stop",
        help="Demande l'arrêt du projet (via masterboot/kernel).",
    )
    p_stop.add_argument(
        "project_name",
        nargs="?",
        default=None,
        help="Nom du projet (optionnel si lancé depuis le dossier projet).",
    )
    p_stop.add_argument(
        "--config",
        dest="config_path",
        default=None,
        help="Chemin explicite vers un fichier config_projet.ini (optionnel).",
    )
    p_stop.add_argument(
        "--project-root",
        dest="project_root",
        default=None,
        help="Dossier racine du projet (par défaut: dossier courant).",
    )

    # --- web ---
    p_web = sub.add_parser("web", help="Affiche le lien privé de l’IHM web locale.")
    p_web.add_argument("project_name", nargs="?", default=None)
    p_web.add_argument("--project-root", default=None)

    # --- monitor ---
    p_monitor = sub.add_parser(
        "monitor",
        help="Affiche le registre local dans l'IHM Rich (lecture seule).",
    )
    p_monitor.add_argument("project_name", nargs="?", default=None)
    p_monitor.add_argument(
        "--project-root",
        dest="project_root",
        default=None,
        help="Dossier racine du projet (par défaut: dossier courant).",
    )
    p_monitor.add_argument(
        "--once",
        action="store_true",
        help="Affiche un seul snapshot puis quitte.",
    )

    # --- init (optionnel mais pratique) ---
    p_init = sub.add_parser(
        "init",
        help="Initialise un dossier projet (crée config_projet.ini + data/).",
    )
    p_init.add_argument(
        "project_name",
        nargs="?",
        default=None,
        help="Nom du projet (optionnel si dossier courant).",
    )
    p_init.add_argument(
        "--project-root",
        dest="project_root",
        default=None,
        help="Dossier racine du projet (par défaut: dossier courant).",
    )

    # --- help ---
    p_help = sub.add_parser(
        "help",
        help="Affiche l'aide MasterLib et les modules installés.",
    )
    p_help.add_argument(
        "module_id",
        nargs="?",
        help="Identifiant d'un module pour afficher son aide détaillée.",
    )

    return p


def _resolve_project_root(arg_project_root: str | None) -> Path:
    if arg_project_root:
        return Path(arg_project_root).expanduser().resolve()
    return Path.cwd().resolve()


def _resolve_config_path(project_root: Path, arg_config_path: str | None) -> Path | None:
    if arg_config_path:
        return Path(arg_config_path).expanduser().resolve()
    # Convention : config_projet.ini à la racine du projet
    candidate = project_root / "config_projet.ini"
    return candidate if candidate.exists() else None


def _set_boot_env(debug: bool) -> None:
    """
    Passe des flags simples à masterboot via variables d'environnement.
    (le CLI reste stateless, pas d'objet global).
    """
    if debug:
        os.environ["MASTERBOOT_DEBUG"] = "1"


def _cmd_start(args: argparse.Namespace) -> int:
    _set_boot_env(bool(args.debug))

    project_root = _resolve_project_root(args.project_root)
    config_path = _resolve_config_path(project_root, args.config_path)
    project_name = args.project_name

    # Import tardif : évite de charger masterboot si on ne l'utilise pas,
    # et réduit les effets de bord éventuels.
    from masterboot.controller import ProjectController  # type: ignore

    ctl = ProjectController(
        project_root=project_root,
        project_name=project_name,
        config_path=config_path,
    )

    try:
        return ctl.start()
    except Exception as e:
        envelope = ctl._error_manager().report(
            e,
            code=ErrorCodes.BOOT_COMMAND_FAILED,
            component="masterboot.cli",
            operation="start",
            context={"project_root": str(project_root)},
        )
        print(f"[BOOT] ❌ {envelope.code} error_id={envelope.error_id}: {envelope.message}")
        return 1

def _cmd_reboot_or_maintenance(args: argparse.Namespace) -> int:
    """Délègue la séquence de cycle de vie au contrôleur de projet."""
    from masterboot.controller import ProjectController

    project_root = _resolve_project_root(args.project_root)
    ctl = ProjectController(
        project_root=project_root,
        project_name=args.project_name,
        config_path=_resolve_config_path(project_root, args.config_path),
    )
    try:
        if args.command in {"update", "upgrade"}:
            result = ctl.update() if args.command == "update" else ctl.upgrade()
            return 2 if result is None else result

        return ctl.reboot(upgrade=args.upgrade)
    except Exception as exc:
        envelope = ctl._error_manager().report(
            exc, code=ErrorCodes.BOOT_COMMAND_FAILED, component="masterboot.cli",
            operation=args.command, context={"project_root": str(project_root)},
        )
        print(f"[BOOT] {envelope.code} error_id={envelope.error_id}: {envelope.message}")
        return 1


def _cmd_status(args: argparse.Namespace) -> int:
    project_root = _resolve_project_root(args.project_root)
    config_path = _resolve_config_path(project_root, args.config_path)
    project_name = args.project_name

    from masterboot.controller import ProjectController  # type: ignore

    ctl = ProjectController(
        project_root=project_root,
        project_name=project_name,
        config_path=config_path,
    )
    info = ctl.status()

    # Affichage volontairement simple (ASCII).
    # Rich viendra plus tard dans masterkernel/ihm ou un module dédié.
    print(info)
    return 0


def _cmd_stop(args: argparse.Namespace) -> int:
    project_root = _resolve_project_root(args.project_root)
    config_path = _resolve_config_path(project_root, args.config_path)
    project_name = args.project_name or project_root.name

    from masterboot.controller import ProjectController  # type: ignore

    ctl = ProjectController(
        project_root=project_root,
        project_name=project_name,
        config_path=config_path,
    )
    return ctl.stop()


def _cmd_web(args: argparse.Namespace) -> int:
    from masterihm.web.endpoint import endpoint_path, read_endpoint
    from masterkernel.paths import build_paths

    root = _resolve_project_root(args.project_root)
    name = args.project_name or root.name
    paths = build_paths(name, app_root=str(root), mode="local")
    bus_endpoint = paths.master_endpoint.with_name(f"{name}.bus.endpoint.json")
    try:
        data = read_endpoint(endpoint_path(bus_endpoint))
        os.kill(data["pid"], 0)
    except (OSError, ValueError):
        print("[MASTER] IHM web indisponible. Vérifier master status et les logs du noyau.", file=sys.stderr)
        return 1
    print(f"http://127.0.0.1:{data['port']}/#{data['token']}")
    return 0


def _cmd_monitor(args: argparse.Namespace) -> int:
    project_root = _resolve_project_root(args.project_root)
    project_name = args.project_name or project_root.name

    from masterihm.console.kernel_ihm import KernelIhm
    from masterkernel.paths import build_paths

    paths = build_paths(project_name, app_root=str(project_root), mode="local")
    bus_endpoint = paths.master_endpoint.with_name(
        f"{project_name}.bus.endpoint.json"
    )
    monitor_pid_file = None if args.once else paths.runtime_dir / f"rich-monitor.{os.getpid()}.pid"

    def stop_monitor(_signum, _frame):
        raise KeyboardInterrupt

    previous_sigterm = signal.signal(signal.SIGTERM, stop_monitor)
    try:
        return KernelIhm(
            bus_endpoint,
            app_name=project_name,
            monitor_pid_file=monitor_pid_file,
        ).run(once=args.once)
    finally:
        signal.signal(signal.SIGTERM, previous_sigterm)


def _cmd_init(args: argparse.Namespace) -> int:
    project_root = _resolve_project_root(args.project_root)
    project_name = args.project_name or project_root.name

    from masterboot.controller import ProjectController  # type: ignore

    ctl = ProjectController(
        project_root=project_root,
        project_name=project_name,
        config_path=None,
    )
    return ctl.init_project()


def _cmd_help(args: argparse.Namespace) -> int:
    """Affiche l'aide générale ou les informations d'un module découvert."""
    module_id = args.module_id
    if not module_id:
        _build_parser().print_help()
        return 0

    try:
        modules, errors = _discover_module_catalog()
    except Exception as exc:
        print(f"[MASTER] Catalogue de modules indisponible : {exc}", file=sys.stderr)
        return 1

    module = modules.get(module_id)
    if module is None:
        available = ", ".join(sorted(modules)) or "aucun"
        print(
            f"[MASTER] Module inconnu : {module_id}. Modules déclarés : {available}.",
            file=sys.stderr,
        )
        return 2

    manifest, _module_root = module
    print(f"Module : {manifest.name} ({manifest.module_id})")
    print(f"Mode : {manifest.execution_mode}")
    print(f"Version : {manifest.version}")
    print(f"Description : {manifest.description}")
    if manifest.capabilities:
        print(f"Capacités : {', '.join(manifest.capabilities)}")

    if manifest.job_available:
        for command in manifest.commands:
            if command.name == manifest.default_command:
                print(f"Commande par défaut : {command.name}")
            _command_parser(manifest, command).print_help()
    else:
        print("Module découvert, non admis pour les jobs.")
    return 0


def _copy_manual_module_result(project_root: Path, module_id: str, job_id: str, result: dict) -> Path:
    """Copie les artefacts d’un job CLI dans un espace distinct identifié par job_id."""
    if str(uuid.UUID(job_id)) != job_id:
        raise ValueError("Identifiant du job invalide.")
    source_dir = project_root / "data" / "reports" / module_id / job_id
    workspace_root = project_root / "tmp" / "module" / module_id
    if source_dir.resolve() != source_dir or workspace_root.resolve() != workspace_root:
        raise ValueError("Chemin de résultats ou de copie non autorisé.")
    destination = workspace_root / job_id
    staging = workspace_root / f".{job_id}.partial"

    workspace_root.mkdir(parents=True, exist_ok=True)
    if destination.exists() or staging.exists():
        raise FileExistsError(f"Le dossier de copie du job {job_id} existe déjà.")
    staging.mkdir()
    try:
        artifacts = result.get("artifacts")
        if not isinstance(artifacts, list) or not artifacts:
            raise ValueError("Le résultat du job ne contient aucun artefact.")
        copied_names = set()
        for artifact in artifacts:
            if not isinstance(artifact, dict):
                raise ValueError("Un artefact module est invalide.")
            name = artifact.get("name")
            if not isinstance(name, str) or Path(name).name != name or name in {"", ".", ".."}:
                raise ValueError("Le nom d’un artefact module est invalide.")
            source = source_dir / name
            if source.is_symlink() or not source.is_file():
                raise FileNotFoundError(f"Artefact du job absent : {source}")
            shutil.copy2(source, staging / name)
            copied_names.add(name)

        manifest = source_dir / "job_manifest.json"
        if manifest.is_file() and not manifest.is_symlink():
            shutil.copy2(manifest, staging / manifest.name)
            copied_names.add(manifest.name)
        if not copied_names:
            raise ValueError("Aucun fichier module n’a pu être copié.")
        staging.rename(destination)
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)
        raise
    return destination


def _cmd_module(argv: list[str]) -> int:
    """Soumet un job via MasterBus et attend son événement final."""
    module_id, *rest = argv
    modules, errors = _discover_module_catalog()
    entry = modules.get(module_id)
    if entry is None:
        print(f"[MASTER] Module inconnu : {module_id}.", file=sys.stderr)
        for error in errors:
            print(f"[MASTER] Manifeste refusé : {error}", file=sys.stderr)
        return 2
    manifest, _ = entry
    if not manifest.job_available:
        print(f"[MASTER] Module non admis : {module_id}.", file=sys.stderr)
        return 2
    if rest and not rest[0].startswith("-"):
        command_name = rest.pop(0)
    elif rest in (["--help"], ["-h"]) or not rest and manifest.default_command is None:
        return _cmd_help(argparse.Namespace(module_id=module_id))
    else:
        command_name = manifest.default_command
    try:
        command = manifest.command(command_name)
    except ValueError as exc:
        print(f"[MASTER] {exc} Consulter master help {module_id}.", file=sys.stderr)
        return 2
    parser = _command_parser(manifest, command)
    args = parser.parse_args(rest)
    raw = vars(args).copy()
    raw.pop("project_root")
    raw.pop("project_name")
    try:
        arguments = command.validate_arguments(raw)
    except (OSError, RuntimeError, TypeError, ValueError, OverflowError) as exc:
        parser.error(str(exc))

    project_root = _resolve_project_root(args.project_root)
    project_name = args.project_name or project_root.name
    client = None
    job_id = None
    try:
        from masterbus import MasterBusClient
        from masterbus.security import load_local_credential
        from masterservice.errors import MasterLibError
        from masterkernel.paths import build_paths

        paths = build_paths(project_name, app_root=str(project_root), mode="local")
        bus_endpoint = paths.master_endpoint.with_name(
            f"{project_name}.bus.endpoint.json"
        )
        client = MasterBusClient(
            bus_endpoint,
            f"masterboot.cli.module.{os.getpid()}.{uuid.uuid4().hex}",
            credential=load_local_credential(bus_endpoint, "cli"),
            timeout=5.0,
        )
        client.connect(("module.job.completed", "module.job.failed"))

        acceptance = client.request(
            "masterkernel.service.manager.bus",
            "masterservice.module.job.submit",
            {
                "module_id": module_id,
                "command": command.name,
                "arguments": arguments,
                "request_context": {"origin": "user.manual"},
            },
            timeout=10.0,
        )
        if not acceptance.get("accepted"):
            print(
                f"[MASTER] Job refusé : {acceptance.get('error', 'raison inconnue')}",
                file=sys.stderr,
            )
            return 1

        job_id = acceptance.get("job_id")
        if not isinstance(job_id, str) or not job_id:
            raise RuntimeError("MasterKernel a accepté le job sans fournir son identifiant.")

        print(f"[MASTER] Job accepté : {job_id}; attente du résultat.")
        deadline = time.monotonic() + args.timeout_seconds + 45.0
        final_topic = None
        final_payload = None
        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            try:
                message = client.receive(timeout=remaining)
            except (MasterLibError, OSError):
                break
            if message is None:
                break
            if message.kind != "event" or message.topic not in {
                "module.job.completed", "module.job.failed",
            }:
                continue
            if message.payload.get("job_id") != job_id:
                continue
            final_topic, final_payload = message.topic, message.payload
            break

        if final_payload is None:
            from mastermodule.client import query_job_status
            try:
                status = query_job_status(client, job_id)
            except Exception as exc:
                raise TimeoutError(f"État final du job {job_id} indisponible.") from exc
            if not status.get("found") or status.get("state") not in {"COMPLETED", "FAILED", "CANCELLED"}:
                raise TimeoutError(f"Aucun résultat final reçu pour le job {job_id}.")
            final_topic = (
                "module.job.completed" if status["state"] == "COMPLETED" else "module.job.failed"
            )
            final_payload = {key: value for key, value in status.items() if key != "found"}

        output_payload = {"topic": final_topic, **final_payload}
        if (
            final_topic == "module.job.completed"
            and command.copy_artifacts
        ):
            try:
                result = final_payload.get("result")
                if not isinstance(result, dict):
                    raise ValueError("Le résultat module est absent ou invalide.")
                workspace_copy = _copy_manual_module_result(
                    project_root, module_id, job_id, result,
                )
                output_payload["workspace_copy_directory"] = str(workspace_copy)
                print(
                    f"[MASTER] Copie utilisateur disponible : {workspace_copy}",
                    file=sys.stderr,
                )
            except Exception as exc:
                output_payload["workspace_copy_error"] = str(exc)
                print(
                    f"[MASTER] Job terminé, mais copie vers tmp impossible : {exc}",
                    file=sys.stderr,
                )
        print(json.dumps(
            output_payload,
            ensure_ascii=False,
            indent=2,
        ))
        return 0 if final_topic == "module.job.completed" else 1

    except KeyboardInterrupt:
        suffix = f" ({job_id})" if job_id else ""
        print(
            f"\n[MASTER] Attente interrompue{suffix}; le Kernel conserve la supervision du job.",
            file=sys.stderr,
        )
        return 130
    except Exception as exc:
        if job_id:
            print(f"[MASTER] Job {job_id} accepté ; résultat final non confirmé : {exc}",
                  file=sys.stderr)
        else:
            print(f"[MASTER] Échec de la demande de job : {exc}", file=sys.stderr)
        return 1
    finally:
        if client is not None:
            try:
                client.close()
            except Exception as exc:
                print(f"[MASTER] Fermeture du client MasterBus échouée : {exc}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    command_argv = list(sys.argv[1:] if argv is None else argv)
    from mastermodule.manifest import BUILTIN_COMMANDS
    built_in_commands = BUILTIN_COMMANDS
    if (
        command_argv
        and command_argv[0] not in built_in_commands
        and not command_argv[0].startswith("-")
    ):
        return _cmd_module(command_argv)

    parser = _build_parser()
    ns = parser.parse_args(command_argv)

    if ns.command == "start":
        return _cmd_start(ns)
    if ns.command in {"reboot", "update", "upgrade"}:
        return _cmd_reboot_or_maintenance(ns)
    if ns.command == "status":
        return _cmd_status(ns)
    if ns.command == "stop":
        return _cmd_stop(ns)
    if ns.command == "web":
        return _cmd_web(ns)
    if ns.command == "monitor":
        return _cmd_monitor(ns)
    if ns.command == "init":
        return _cmd_init(ns)
    if ns.command == "help":
        return _cmd_help(ns)

    # Normalement impossible grâce à required=True sur subparsers
    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
