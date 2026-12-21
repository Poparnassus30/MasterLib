"""Références de code des entrées supervisées connues, sans nouvel état.

Les noms/types sont les identités réservées par les gestionnaires du noyau.
La racine métier et la localisation des modules sont déclarées par leurs
gestionnaires, pas déduites d'un nom de fichier ou d'une chaîne de trace.
"""
from __future__ import annotations

import re

_FIXED = {
    ("system", "system"): "masterkernel/system/system.py",
    ("config", "config"): "masterkernel/system/system_config.py",
    ("kernel", "kernel"): "masterkernel/kernel/masterkernel.py",
    ("thread", "kernel.main"): "masterkernel/kernel/masterkernel.py",
    ("thread", "kernel.observers"): "masterkernel/kernel/masterkernel.py",
    ("thread", "watch_config"): "masterkernel/system/system_config.py",
    ("transport", "transport.ipc"): "masterservice/transport/ipc/transport_ipc.py",
    ("thread", "transport.ipc"): "masterservice/transport/ipc/transport_ipc.py",
    ("subprocess", "masterbus"): "masterbus/broker.py",
    ("thread", "masterbus.transport.ipc"): "masterbus/broker.py",
    ("service", "service.ihm"): "masterihm/service_ihm.py",
    ("thread", "service.ihm.bus"): "masterihm/service_ihm.py",
    ("thread", "service.ihm.notify"): "masterihm/service_ihm.py",
    ("thread", "service.ihm.metrics"): "masterihm/service_ihm.py",
    ("subprocess", "masterihm.web"): "masterihm/web/server.py",
    ("observer", "ihm.rich"): "masterihm/console/kernel_ihm.py",
    ("service", "masterservice"): "masterservice/masterservice.py",
    ("thread", "masterservice.bus"): "masterservice/masterservice.py",
    ("service", "masterkernel.modules"): "mastermodule/controller.py",
    ("thread", "masterkernel.modules.bus"): "mastermodule/controller.py",
}


def project_model_links(raw: dict, projected: dict) -> None:
    """Ajoute uniquement des références relatives, sans exposer meta/path_exec."""
    for entry_id, entry in projected.items():
        kind, name = entry.get("type"), entry.get("nom")
        if not isinstance(kind, str) or not isinstance(name, str):
            continue
        meta = raw[entry_id].get("meta") if isinstance(raw.get(entry_id), dict) else None
        meta = meta if isinstance(meta, dict) else {}
        ref = None
        if kind == "subprocess" and meta.get("model_role") == "app_core":
            ref = {"scope": "application", "path": ""}
        elif kind == "module":
            directory = meta.get("model_module_dir")
            if (isinstance(directory, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", directory)
                    and directory not in {".", ".."}):
                ref = {"scope": "masterlib", "path": "mastermodule/module/" + directory}
        elif (kind, name) in _FIXED:
            ref = {"scope": "masterlib", "path": _FIXED[kind, name]}
        elif kind == "thread" and re.fullmatch(r"module\.job\.[0-9a-f]{8}", name):
            parent_id = entry.get("parent_entry_id")
            parent = projected.get(parent_id, {}) if isinstance(parent_id, str) else {}
            relations = entry.get("relations")
            services = (projected.get(r, {}) for r in relations if isinstance(r, str)) if isinstance(relations, list) else ()
            # ManagerThread conserve le créateur réel (thread bus) comme parent
            # et la relation au service contrôleur demandée par ModuleController.
            if ((parent.get("type") == "service" and parent.get("nom") == "masterkernel.modules")
                    or ((parent.get("type"), parent.get("nom")) == ("thread", "masterkernel.modules.bus")
                        and any((r.get("type"), r.get("nom")) == ("service", "masterkernel.modules")
                                for r in services))):
                ref = {"scope": "masterlib", "path": "mastermodule/controller.py"}
        if ref is not None:
            entry["model_ref"] = ref

    # Les jobs et processus modules sont enfants de l'entrée catalogue réelle.
    # Exiger les deux identités : ni rapprochement lexical ni préfixe de dossier.
    for entry in projected.values():
        if entry.get("type") not in ("job", "subprocess") or not isinstance(entry.get("module_id"), str):
            continue
        parent_id = entry.get("parent_entry_id")
        parent = projected.get(parent_id, {}) if isinstance(parent_id, str) else {}
        if (parent.get("type") == "module" and parent.get("module_nom") == entry["module_id"]
                and "model_ref" in parent):
            entry["model_ref"] = dict(parent["model_ref"])
