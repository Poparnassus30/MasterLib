#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Transport IPC local portable, avec protocole JSON lignes sur TCP loopback."""

from __future__ import annotations

import hmac
import json
import os
import secrets
import socket
import threading
from pathlib import Path
from typing import Any, Callable
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError


BusHandler = Callable[[dict[str, Any]], dict[str, Any]]
MAX_MESSAGE_BYTES = 1024 * 1024


class TransportIpc:
    """Relie des clients locaux au KernelBus, sans dépendre du Kernel."""

    name = "ipc.tcp_loopback"

    def __init__(self, endpoint_file: str | Path, *, thread_manager,
                 parent_entry_id: str | None = None, timeout: float = 2.0) -> None:
        self.endpoint_file = Path(endpoint_file)
        self.timeout = timeout
        self.thread_manager = thread_manager
        self.parent_entry_id = parent_entry_id
        self.socket: socket.socket | None = None
        self.handler: BusHandler | None = None
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._ready = threading.Event()
        self._token: str | None = None

    def start(self, handler: BusHandler) -> None:
        if self.is_ready():
            return

        self.handler = handler
        self._stop_event.clear()
        self.endpoint_file.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.chmod(self.endpoint_file.parent, 0o700)
        except OSError as exc:
            self.thread_manager.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_IPC_PERMISSIONS_FAILED,
                component="masterservice.transport.ipc",
                operation="secure_endpoint_directory",
                severity="warning",
                context={"path": str(self.endpoint_file.parent)},
            )
        self._remove_stale_endpoint()

        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(("127.0.0.1", 0))
            server.listen(16)
            server.settimeout(0.5)
            host, port = server.getsockname()
            self._token = secrets.token_urlsafe(32)
            self._write_endpoint(host, port, self._token)
        except Exception as exc:
            server.close()
            self.endpoint_file.unlink(missing_ok=True)
            self.thread_manager.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_IPC_START_FAILED,
                component="masterservice.transport.ipc",
                operation="bind_listener",
                context={"endpoint": str(self.endpoint_file)},
            )
            raise

        self.socket = server
        self._ready.set()
        try:
            self._thread = self.thread_manager.run(
                "transport.ipc", self._serve_managed,
                owner_name="kernel", parent_entry_id=self.parent_entry_id,
            )
        except Exception as exc:
            self._ready.clear()
            self.socket = None
            server.close()
            self.endpoint_file.unlink(missing_ok=True)
            self.thread_manager.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_IPC_START_FAILED,
                component="masterservice.transport.ipc",
                operation="start_managed_thread",
                context={"endpoint": str(self.endpoint_file)},
            )
            raise

    def _write_endpoint(self, host: str, port: int, token: str) -> None:
        payload = json.dumps({"host": host, "port": port, "token": token})
        temporary = self.endpoint_file.with_suffix(self.endpoint_file.suffix + ".tmp")
        temporary.write_text(payload, encoding="utf-8")
        try:
            os.chmod(temporary, 0o600)
        except OSError as exc:
            self.thread_manager.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_IPC_PERMISSIONS_FAILED,
                component="masterservice.transport.ipc",
                operation="secure_endpoint_file",
                severity="warning",
                context={"path": str(temporary)},
            )
        temporary.replace(self.endpoint_file)

    def _remove_stale_endpoint(self) -> None:
        if not self.endpoint_file.exists():
            return
        try:
            endpoint = json.loads(self.endpoint_file.read_text(encoding="utf-8"))
            host, port = endpoint["host"], int(endpoint["port"])
            if host != "127.0.0.1":
                raise ValueError("Endpoint IPC hors loopback refusé")
            with socket.create_connection((host, port), timeout=0.25):
                raise MasterLibError(
                    ErrorCodes.KERNEL_IPC_LISTENER_ALREADY_RUNNING,
                    f"Un transport IPC écoute déjà sur {host}:{port}.",
                    component="masterservice.transport.ipc",
                    operation="remove_stale_endpoint",
                    context={"host": host, "port": port},
                )
        except MasterLibError:
            raise
        except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError):
            self.endpoint_file.unlink(missing_ok=True)

    def _serve_managed(self) -> None:
        try:
            self._serve()
        except Exception as exc:
            parent = self.thread_manager.registre.get_by_id(self.parent_entry_id) if self.parent_entry_id else None
            self.thread_manager.system.errors.report(
                exc,
                code=ErrorCodes.KERNEL_IPC_SERVE_FAILED,
                component="masterservice.transport.ipc",
                operation="serve",
                entry=parent,
                state="CRASHED",
                context={"endpoint": str(self.endpoint_file)},
            )
            raise

    def _serve(self) -> None:
        assert self.socket is not None
        while not self._stop_event.is_set():
            try:
                conn, _ = self.socket.accept()
            except socket.timeout:
                continue
            except OSError:
                if self._stop_event.is_set():
                    break
                raise
            with conn:
                conn.settimeout(self.timeout)
                self._handle_client(conn)

    def _handle_client(self, conn: socket.socket) -> None:
        try:
            with conn.makefile("rb") as reader:
                raw = reader.readline(MAX_MESSAGE_BYTES + 1)
            if not raw:
                return
            if len(raw) > MAX_MESSAGE_BYTES:
                raise MasterLibError(
                    ErrorCodes.KERNEL_IPC_MESSAGE_TOO_LARGE,
                    "Message trop volumineux.",
                    component="masterservice.transport.ipc",
                    operation="handle_request",
                    severity="warning",
                )

            message = json.loads(raw.decode("utf-8"))
            if not isinstance(message, dict):
                raise MasterLibError(
                    ErrorCodes.KERNEL_IPC_MESSAGE_INVALID,
                    "Le message doit être un objet JSON.",
                    component="masterservice.transport.ipc",
                    operation="handle_request",
                    severity="warning",
                )
            token = message.pop("auth_token", None)
            if not self._token or not isinstance(token, str) or not hmac.compare_digest(token, self._token):
                raise MasterLibError(
                    ErrorCodes.KERNEL_IPC_AUTH_REJECTED,
                    "Authentification IPC refusée.",
                    component="masterservice.transport.ipc",
                    operation="authenticate",
                    severity="warning",
                    context={"peer": "loopback"},
                )
            if self.handler is None:
                raise MasterLibError(
                    ErrorCodes.KERNEL_IPC_HANDLER_UNAVAILABLE,
                    "Le handler du KernelBus n'est pas initialisé.",
                    component="masterservice.transport.ipc",
                    operation="dispatch",
                )
            response = self.handler(message)
            if not isinstance(response, dict):
                raise MasterLibError(
                    ErrorCodes.KERNEL_IPC_RESPONSE_INVALID,
                    "Le handler IPC a retourné une réponse qui n'est pas un objet.",
                    component="masterservice.transport.ipc",
                    operation="dispatch",
                )
        except MasterLibError as exc:
            response = self.thread_manager.system.errors.to_response(exc)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            error = MasterLibError(
                ErrorCodes.KERNEL_IPC_MESSAGE_INVALID,
                "Le message IPC n'est pas un JSON valide ou n'est pas encodé en UTF-8.",
                component="masterservice.transport.ipc",
                operation="decode_request",
                severity="warning",
            )
            response = self.thread_manager.system.errors.to_response(error, cause=exc)
        except Exception as exc:
            response = self.thread_manager.system.errors.to_response(
                exc,
                code=ErrorCodes.KERNEL_IPC_HANDLER_FAILED,
                component="masterservice.transport.ipc",
                operation="handle_request",
            )

        try:
            payload = json.dumps(response, ensure_ascii=False, default=str).encode("utf-8") + b"\n"
            conn.sendall(payload)
        except (BrokenPipeError, ConnectionResetError, OSError):
            # Le client peut partir pendant sa fermeture : ce n'est pas une panne du noyau.
            return

    def stop(self) -> None:
        self.thread_manager.request_stop("transport.ipc")
        self._stop_event.set()
        self._ready.clear()
        server, self.socket = self.socket, None
        if server is not None:
            server.close()

        self._thread = None
        self.thread_manager.join("transport.ipc", timeout=2)

        try:
            endpoint = json.loads(self.endpoint_file.read_text(encoding="utf-8"))
            if endpoint.get("token") == self._token:
                self.endpoint_file.unlink(missing_ok=True)
        except (OSError, ValueError, json.JSONDecodeError):
            pass
        self._token = None

    def is_ready(self) -> bool:
        return self._ready.is_set() and self.socket is not None

    @staticmethod
    def request(
        endpoint_file: str | Path,
        message: dict[str, Any],
        *,
        timeout: float = 2.0,
    ) -> dict[str, Any]:
        try:
            endpoint = json.loads(Path(endpoint_file).read_text(encoding="utf-8"))
            host, port, token = endpoint["host"], int(endpoint["port"]), endpoint["token"]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_ENDPOINT_INVALID,
                "Le fichier endpoint IPC est absent ou invalide.",
                component="masterservice.transport.ipc",
                operation="read_endpoint",
                context={"endpoint": str(endpoint_file)},
            ) from exc
        if host != "127.0.0.1":
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_ENDPOINT_INVALID,
                "L'endpoint IPC doit rester sur 127.0.0.1.",
                component="masterservice.transport.ipc",
                operation="request",
                context={"host": host},
            )

        request = dict(message)
        request["auth_token"] = token
        payload = json.dumps(request, ensure_ascii=False).encode("utf-8") + b"\n"
        if len(payload) > MAX_MESSAGE_BYTES:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_MESSAGE_TOO_LARGE,
                "Message trop volumineux.",
                component="masterservice.transport.ipc",
                operation="request",
            )

        try:
            with socket.create_connection((host, port), timeout=timeout) as client:
                client.settimeout(timeout)
                client.sendall(payload)
                with client.makefile("rb") as reader:
                    raw = reader.readline(MAX_MESSAGE_BYTES + 1)
        except (OSError, TimeoutError) as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
                "La connexion au transport IPC a échoué.",
                component="masterservice.transport.ipc",
                operation="exchange",
                retryable=True,
                context={"host": host, "port": port},
            ) from exc

        if not raw:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
                "Le serveur IPC a fermé la connexion sans réponse.",
                component="masterservice.transport.ipc",
                operation="read_response",
            )
        if len(raw) > MAX_MESSAGE_BYTES:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_RESPONSE_INVALID,
                "Réponse IPC trop volumineuse.",
                component="masterservice.transport.ipc",
                operation="read_response",
            )
        try:
            response = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_RESPONSE_INVALID,
                "La réponse IPC n'est pas un JSON valide.",
                component="masterservice.transport.ipc",
                operation="decode_response",
            ) from exc
        if not isinstance(response, dict):
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_RESPONSE_INVALID,
                "La réponse IPC n'est pas un objet JSON.",
                component="masterservice.transport.ipc",
                operation="decode_response",
            )
        return response
