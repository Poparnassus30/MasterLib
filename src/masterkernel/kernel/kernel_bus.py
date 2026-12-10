#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# masterkernel/kernel/kernel_bus.py

# Descripteur: KernelBus (bus de communication du MasterKernel)
"""
   kernel_bus.py — KernelBus (bus de communication du MasterKernel)

   *Édité le 10/12/2026 — clarification du périmètre actuel.*

   Rôle actuel
   ------------
   KernelBus route vers les handlers enregistrés par MasterKernel les messages
   reçus via le transport IPC local du Kernel. Les handlers présents sont
   `kernel.ping`, `kernel.status`, `registry.snapshot` et `kernel.shutdown`.
   Le contrôleur `masterboot` utilise notamment ce canal pour consulter l'état
   du noyau et demander son arrêt.

   KernelBus n'est pas le broker de communication entre processus métier.
   MasterBus est un processus enfant distinct, démarré et supervisé par le
   Kernel ; les processus locaux s'y inscrivent via `MasterBusClient`.
   `ServiceIhm` et le moniteur Rich échangent leur snapshot via MasterBus.

   Les fonctionnalités réseau et de messagerie métier ci-dessous restent des
   idées d'évolution ; elles ne sont pas implémentées par les handlers actuels.

   Objectifs d'évolution
   ---------------------
   - Unifier la communication Kernel <-> Services (même format, mêmes erreurs, même trace)
   - Centraliser : logs, traçabilité (request_id), sécurité/politiques, et routage
   - Découpler : les services n'importent jamais le Kernel, ils parlent au bus via contrat
   - Supporter 2 styles :
   - Event (asynchrone) : health, logs, hotkeys, découvertes DHT/LAN…
   - Request/Response (synchrone) : job.run -> job.result

   Responsabilités envisagées (non implémentées)
   ----------------------------------------------
   1) Réception : lire des messages depuis un ou plusieurs transports, y compris
      éventuellement IPC local, LAN ou DHT.
   2) Validation / normalisation : vérifier api_version, request_id et la
      structure des données.
   3) Routage : appeler les handlers correspondant aux tâches demandées.
   4) Émission : transmettre des commandes aux services, par exemple shutdown,
      job.run ou scan.start.
   5) Intégration Kernel : mettre à jour le registre, notifier l'IHM et, selon
      les politiques à définir, déclencher ping, relance ou escalade.

   Interfaces envisagées
   ----------------------
   Le transport actuellement attaché à KernelBus est `TransportIpc`, limité au
   loopback local. Les transports LAN/DHT et les contrats de messages décrits
   ici restent à concevoir avant toute mise en œuvre.
   - Transport(s) envisagés : `recv() -> dict|Message`, `send(message) -> None`
     et, au besoin, `name`, `close()` ou `is_alive()`.
   - Contrat de requête envisagé :
     {api_version, request_id, task, payload, options, context, trace}
   - Contrat de réponse envisagé :
     {api_version, request_id, status, result, artifacts, metrics, trace, error}

   Handlers envisagés (non implémentés)
   --------------------------------------
   - "health"                 : état du service / ping
   - "registry.register"      : annonce d'un service (capabilities, endpoint)
   - "registry.heartbeat"     : heartbeat + charge
   - "log.append"             : logs remontés par service
   - "hotkey.event"           : combinaisons clavier détectées
   - "job.run" / "job.result" : exécution et retour de job
   - "net.lan.discovered"     : découverte LAN
   - "net.dht.discovered"     : découverte DHT

   Règles d'architecture
   ----------------------
   - Le KernelBus ne contient **aucune logique métier** (ex: segmentation U-Net).
   - Aucun service n'importe MasterKernel. Communication uniquement via bus+contrat.
   - Le bus peut fonctionner en thread dédié, ou en boucle principale non-bloquante.

   Notes d'évolution
   ------------------
   - Ajouter une politique de routage (local d'abord, remote fallback)
   - Ajouter authentification/signature des messages (node_id, clés)
   - Ajouter QoS/priorités (events vs jobs)

   Logging — Convention & Rappel d'usage
   ------------------------------------
   Source de vérité :
   - Le logger racine est initialisé UNE SEULE FOIS par `System` (system.py -> setup_logger()).
   - `System` crée le logger nommé `<app_name>` et lui attache les handlers (console + fichier).
   - Donc : aucune classe "métier" (KernelBus, services, etc.) ne crée de FileHandler/StreamHandler.
   - Référence : System.setup_logger() crée logging.getLogger(self.app_name) et ajoute les handlers. 

   Convention de nommage :
   - Logger racine : <app_name>
   - Sous-loggers (via getChild) :
   - Kernel        : <app_name>.kernel
   - Bus           : <app_name>.bus
   - Registre      : <app_name>.registre
   - Threads       : <app_name>.thread
   - Subprocess    : <app_name>.subprocess
   - Config        : <app_name>.config
   - IHM           : <app_name>.ihm

   Rappel — Comment l'utiliser (pattern obligatoire) :
   - Le composant reçoit le logger depuis System, et crée un sous-logger :
   - self.logger = system.logger.getChild("bus")     # => <app_name>.bus
   - Le composant loggue uniquement via self.logger.* (info/warning/error/debug).
   - Si on veut un fichier dédié (ex: logs/kernel_bus.log), ça se fait côté System/LoggingManager
   en ajoutant un handler filtré sur <app_name>.bus — jamais dans KernelBus.

"""


from __future__ import annotations
from typing import Any, Dict, Callable, Optional
import time, uuid
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError

Handler = Callable[[Dict[str, Any]], Dict[str, Any]]

class KernelBus:
    def __init__(self, system, registre=None):
        self.system = system
        self.registre = registre
        self.node_id = getattr(system, "uuid_noeud", None)
        self.logger = system.logger.getChild("bus")

        self._handlers: dict[str, Handler] = {}
        self._transports = []
        self._running = False

    # --------- Public API ----------
    def register_handler(self, topic: str, handler: Handler) -> None:
        self._handlers[topic] = handler

    def register_transport(self, transport: Any) -> None:
        # transport = BaseTransport (duck typing)
        if self._running:
            raise MasterLibError(
                ErrorCodes.KERNEL_BUS_TRANSPORT_START_FAILED,
                "Les transports doivent être enregistrés avant le démarrage du bus.",
                component="masterkernel.bus",
                operation="register_transport",
            )
        self._transports.append(transport)

    def start(self) -> None:
        if self._running:
            return
        started = []
        try:
            for t in self._transports:
                t.start(self.handle)   # handler = bus.handle
                started.append(t)
                self.logger.info("🔌 Transport démarré: %s", getattr(t, "name", t.__class__.__name__))
        except Exception as exc:
            for transport in reversed(started):
                try:
                    transport.stop()
                except Exception as stop_exc:
                    self.system.errors.report(
                        stop_exc,
                        code=ErrorCodes.KERNEL_BUS_TRANSPORT_STOP_FAILED,
                        component="masterkernel.bus",
                        operation="rollback_transport_start",
                        severity="critical",
                        context={"transport": getattr(transport, "name", type(transport).__name__)},
                    )
            self.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_BUS_TRANSPORT_START_FAILED,
                component="masterkernel.bus",
                operation="start",
                context={"transports_started": [getattr(t, "name", type(t).__name__) for t in started]},
            )
            raise

        self._running = True
        self.logger.info("🧠 KernelBus démarré (%s transport(s))", len(started))

    def stop(self) -> None:
        self._running = False
        for t in self._transports:
            try:
                t.stop()
            except Exception as exc:
                self.system.errors.report(
                    exc,
                    code=ErrorCodes.KERNEL_BUS_TRANSPORT_STOP_FAILED,
                    component="masterkernel.bus",
                    operation="stop",
                    context={"transport": getattr(t, "name", type(t).__name__)},
                )
        self.logger.info("🛑 KernelBus stop")

    def publish(self, topic: str, data: Optional[dict] = None, source: str = "kernel") -> Dict[str, Any]:
        msg = {
            "type": "event",
            "topic": topic,
            "source": source,
            "source_node_id": self.node_id,
            "id": str(uuid.uuid4()),
            "ts": time.time(),
            "data": data or {},
        }
        return self.handle(msg)

    # --------- Core dispatch ----------
    def handle(self, msg: Dict[str, Any]) -> Dict[str, Any]:
        """Route les messages du transport IPC vers les handlers du KernelBus.

        Ce dispatch interne au noyau ne reçoit pas les messages interprocessus
        métier : ils sont routés par le subprocess MasterBus.
        """
        if not isinstance(msg, dict):
            error = TypeError("Le message KernelBus doit être un objet.")
            response = self.system.errors.to_response(
                error,
                code=ErrorCodes.KERNEL_BUS_MESSAGE_INVALID,
                component="masterkernel.bus",
                operation="handle",
            )
            response["node_id"] = self.node_id
            return response
        msg = self._normalize(msg)
        topic = msg["topic"]

        handler = self._handlers.get(topic)
        if handler is None:
            error = LookupError(f"Aucun handler enregistré pour le sujet '{topic}'.")
            response = self.system.errors.to_response(
                error,
                code=ErrorCodes.KERNEL_BUS_HANDLER_UNAVAILABLE,
                component="masterkernel.bus",
                operation="dispatch",
                severity="warning",
                context={"topic": topic, "source": msg.get("source")},
            )
            response["id"] = msg["id"]
            response["node_id"] = self.node_id
            return response

        try:
            resp = handler(msg) or {}
            return {"ok": True, "id": msg["id"], "node_id": self.node_id, **resp}
        except Exception as exc:
            response = self.system.errors.to_response(
                exc,
                code=ErrorCodes.KERNEL_BUS_HANDLER_FAILED,
                component="masterkernel.bus",
                operation="dispatch",
                correlation_id=msg.get("id"),
                context={"topic": topic, "source": msg.get("source")},
            )
            response["id"] = msg["id"]
            response["node_id"] = self.node_id
            return response

    def _normalize(self, msg: Dict[str, Any]) -> Dict[str, Any]:
        # garde-fous (contract stable)
        out = dict(msg)
        out.setdefault("type", "event")
        out.setdefault("topic", "unknown")
        out.setdefault("source", "unknown")
        out.setdefault("source_node_id", self.node_id)
        out.setdefault("id", str(uuid.uuid4()))
        out.setdefault("ts", time.time())
        out.setdefault("data", {})
        return out
