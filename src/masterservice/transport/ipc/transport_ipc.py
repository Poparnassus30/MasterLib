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
import time
from pathlib import Path
from typing import Any, Callable
from masterservice.errors.codes import ErrorCodes
from masterservice.errors.exceptions import MasterLibError


BusHandler = Callable[[dict[str, Any]], dict[str, Any]]
MAX_MESSAGE_BYTES = 1024 * 1024


class TransportIpc:
    """Transport JSON local réutilisé par KernelBus et le broker MasterBus."""

    name = "ipc.tcp_loopback"

    def __init__(self, endpoint_file: str | Path, *, thread_manager,
                 parent_entry_id: str | None = None, timeout: float = 2.0,
                 concurrent_clients: bool = False, max_client_workers: int = 64) -> None:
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
        # Le KernelBus garde son traitement séquentiel. Le broker MasterBus peut
        # activer cette option pour isoler les sessions de réception persistantes
        # des commandes des autres composants.
        self.concurrent_clients = concurrent_clients
        self._client_slots = threading.BoundedSemaphore(max_client_workers)
        self._client_lock = threading.Lock()
        self._client_sockets: set[socket.socket] = set()
        self._client_threads: set[threading.Thread] = set()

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
            response = self.request(
                self.endpoint_file,
                {"topic": "bus.ping", "source": "masterservice.transport.ipc", "data": {}},
                timeout=0.25,
            )
            if response.get("ok") and response.get("ready"):
                raise MasterLibError(
                    ErrorCodes.KERNEL_IPC_LISTENER_ALREADY_RUNNING,
                    f"Un broker MasterBus actif écoute déjà sur {host}:{port}.",
                    component="masterservice.transport.ipc",
                    operation="remove_stale_endpoint",
                    context={"host": host, "port": port},
                )
            self.endpoint_file.unlink(missing_ok=True)
        except MasterLibError as exc:
            if exc.code == ErrorCodes.KERNEL_IPC_LISTENER_ALREADY_RUNNING:
                raise
            self.endpoint_file.unlink(missing_ok=True)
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
            if not self.concurrent_clients:
                with conn:
                    conn.settimeout(self.timeout)
                    self._handle_client(conn)
                continue

            if not self._client_slots.acquire(blocking=False):
                self.thread_manager.system.errors.logger.warning(
                    "Limite des connexions IPC MasterBus atteinte."
                )
                conn.close()
                continue
            worker = threading.Thread(
                target=self._serve_client,
                args=(conn,),
                name="transport.ipc.client",
                daemon=True,
            )
            with self._client_lock:
                self._client_sockets.add(conn)
                self._client_threads.add(worker)
            try:
                worker.start()
            except Exception:
                with self._client_lock:
                    self._client_sockets.discard(conn)
                    self._client_threads.discard(worker)
                self._client_slots.release()
                conn.close()
                raise

    def _serve_client(self, conn: socket.socket) -> None:
        """Traite une session IPC; le broker active ce mode pour MasterBus."""
        try:
            with conn:
                conn.settimeout(self.timeout)
                self._handle_client(conn)
        finally:
            with self._client_lock:
                self._client_sockets.discard(conn)
                self._client_threads.discard(threading.current_thread())
            self._client_slots.release()

    def _handle_client(self, conn: socket.socket) -> None:
        try:
            with conn.makefile("rb") as reader:
                while not self._stop_event.is_set():
                    try:
                        raw = reader.readline(MAX_MESSAGE_BYTES + 1)
                    except (OSError, TimeoutError):
                        return
                    if not raw:
                        return
                    response = self._handle_request(raw)
                    payload = json.dumps(
                        response, ensure_ascii=False, default=str
                    ).encode("utf-8") + b"\n"
                    conn.sendall(payload)
                    if not self.concurrent_clients:
                        return
                    # Les clients MasterBus gardent une session de réception
                    # ouverte entre deux messages. Les appels RPC ponctuels
                    # ferment simplement leur socket après la première réponse.
                    conn.settimeout(None)
        except (BrokenPipeError, ConnectionResetError, OSError):
            # Le client peut partir pendant sa fermeture : ce n'est pas une panne du noyau.
            return

    def _handle_request(self, raw: bytes) -> dict[str, Any]:
        """Valide une ligne JSON puis la transmet au handler IPC."""
        try:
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
                    "Le handler IPC n'est pas initialisé.",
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
            return response
        except MasterLibError as exc:
            return self.thread_manager.system.errors.to_response(exc)
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            error = MasterLibError(
                ErrorCodes.KERNEL_IPC_MESSAGE_INVALID,
                "Le message IPC n'est pas un JSON valide ou n'est pas encodé en UTF-8.",
                component="masterservice.transport.ipc",
                operation="decode_request",
                severity="warning",
            )
            return self.thread_manager.system.errors.to_response(error, cause=exc)
        except Exception as exc:
            return self.thread_manager.system.errors.to_response(
                exc,
                code=ErrorCodes.KERNEL_IPC_HANDLER_FAILED,
                component="masterservice.transport.ipc",
                operation="handle_request",
            )

    def stop(self) -> None:
        self.thread_manager.request_stop("transport.ipc")
        self._stop_event.set()
        self._ready.clear()
        server, self.socket = self.socket, None
        if server is not None:
            server.close()

        # Débloque les appels receive encore en attente avant de joindre le
        # listener. Ces workers appartiennent au processus du broker MasterBus.
        with self._client_lock:
            client_sockets = list(self._client_sockets)
            client_threads = list(self._client_threads)
        for client_socket in client_sockets:
            try:
                client_socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            client_socket.close()
        join_deadline = time.monotonic() + 2.0
        for worker in client_threads:
            if worker is not threading.current_thread():
                remaining = join_deadline - time.monotonic()
                if remaining <= 0:
                    break
                worker.join(timeout=remaining)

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
    def open_session(
        endpoint_file: str | Path,
        *,
        timeout: float = 2.0,
    ) -> "TransportIpcSession":
        """Ouvre une session authentifiée pouvant porter plusieurs requêtes."""
        return TransportIpcSession(endpoint_file, timeout=timeout)

    @staticmethod
    def request(
        endpoint_file: str | Path,
        message: dict[str, Any],
        *,
        timeout: float | None = 2.0,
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


class TransportIpcSession:
    """Session JSON lignes persistante pour un consommateur MasterBus."""

    def __init__(self, endpoint_file: str | Path, *, timeout: float = 2.0) -> None:
        self.endpoint_file = Path(endpoint_file)
        self.socket: socket.socket | None = None
        self.reader = None
        try:
            endpoint = json.loads(self.endpoint_file.read_text(encoding="utf-8"))
            host, port, self.token = endpoint["host"], int(endpoint["port"]), endpoint["token"]
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_ENDPOINT_INVALID,
                "Le fichier endpoint IPC est absent ou invalide.",
                component="masterservice.transport.ipc",
                operation="open_session",
                context={"endpoint": str(endpoint_file)},
            ) from exc
        if host != "127.0.0.1":
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_ENDPOINT_INVALID,
                "L'endpoint IPC doit rester sur 127.0.0.1.",
                component="masterservice.transport.ipc",
                operation="open_session",
                context={"host": host},
            )
        try:
            self.socket = socket.create_connection((host, port), timeout=timeout)
            self.socket.settimeout(timeout)
            self.reader = self.socket.makefile("rb")
        except (OSError, TimeoutError) as exc:
            self.close()
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
                "La connexion au transport IPC a échoué.",
                component="masterservice.transport.ipc",
                operation="open_session",
                retryable=True,
                context={"host": host, "port": port},
            ) from exc

    def request(
        self,
        message: dict[str, Any],
        *,
        timeout: float | None = None,
    ) -> dict[str, Any]:
        """Échange une ligne JSON sur la session déjà ouverte."""
        if self.socket is None or self.reader is None:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
                "La session IPC est fermée.",
                component="masterservice.transport.ipc",
                operation="session_request",
                retryable=True,
            )
        request = dict(message)
        request["auth_token"] = self.token
        payload = json.dumps(request, ensure_ascii=False).encode("utf-8") + b"\n"
        if len(payload) > MAX_MESSAGE_BYTES:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_MESSAGE_TOO_LARGE,
                "Message trop volumineux.",
                component="masterservice.transport.ipc",
                operation="session_request",
            )
        try:
            self.socket.settimeout(timeout)
            self.socket.sendall(payload)
            raw = self.reader.readline(MAX_MESSAGE_BYTES + 1)
        except (OSError, TimeoutError) as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
                "La requête sur la session IPC a échoué.",
                component="masterservice.transport.ipc",
                operation="session_exchange",
                retryable=True,
            ) from exc
        if not raw:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_CONNECTION_FAILED,
                "Le serveur IPC a fermé la session sans réponse.",
                component="masterservice.transport.ipc",
                operation="session_read_response",
                retryable=True,
            )
        if len(raw) > MAX_MESSAGE_BYTES:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_RESPONSE_INVALID,
                "Réponse IPC trop volumineuse.",
                component="masterservice.transport.ipc",
                operation="session_read_response",
            )
        try:
            response = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_RESPONSE_INVALID,
                "La réponse IPC n'est pas un JSON valide.",
                component="masterservice.transport.ipc",
                operation="session_decode_response",
            ) from exc
        if not isinstance(response, dict):
            raise MasterLibError(
                ErrorCodes.KERNEL_IPC_RESPONSE_INVALID,
                "La réponse IPC n'est pas un objet JSON.",
                component="masterservice.transport.ipc",
                operation="session_decode_response",
            )
        return response

    def close(self) -> None:
        """Ferme la session sans fermer d'autres connexions IPC."""
        reader, self.reader = self.reader, None
        if reader is not None:
            try:
                reader.close()
            except OSError:
                pass
        client, self.socket = self.socket, None
        if client is not None:
            try:
                client.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            client.close()
