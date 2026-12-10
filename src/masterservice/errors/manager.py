"""Normalisation, corrélation et journalisation des erreurs MasterLib."""

from __future__ import annotations

import json
import logging
import threading
from collections import deque
from typing import Any

from masterstruct.schemas.errors import ErrorEnvelope
from .codes import ErrorCodes
from .exceptions import MasterLibError


class ErrorManager:
    """Point commun pour transformer une exception en incident exploitable.

    ``report`` écrit le code et l'identifiant de l'incident dans les logs et,
    si une entrée du registre est fournie, associe le même incident à celle-ci.
    ``to_response`` expose exactement la même enveloppe sur le KernelBus/IPC.
    """

    def __init__(self, logger: logging.Logger, component: str = "masterlib") -> None:
        self.logger = logger
        self.component = component
        self._recent_errors = deque(maxlen=200)
        self._lock = threading.RLock()
        self._change_listeners = set()

    def add_change_listener(self, listener) -> None:
        """Abonne un consommateur aux nouveaux incidents enregistrés."""
        with self._lock:
            self._change_listeners.add(listener)

    def remove_change_listener(self, listener) -> None:
        """Retire un consommateur précédemment abonné aux incidents."""
        with self._lock:
            self._change_listeners.discard(listener)

    def snapshot(self, limit: int = 50) -> list[dict[str, Any]]:
        """Retourne les incidents récents pour les snapshots de supervision."""
        if limit <= 0:
            return []
        with self._lock:
            events = list(self._recent_errors)
        return [event.to_dict() for event in events[-limit:]]

    @staticmethod
    def _json_safe_context(context: dict[str, Any] | None) -> dict[str, Any]:
        """Évite qu'une valeur non JSON casse la remontée de l'erreur elle-même."""
        try:
            return json.loads(json.dumps(context or {}, ensure_ascii=False, default=str))
        except (TypeError, ValueError):
            return {"context_encoding_failed": True}

    def report(
        self,
        error: Exception,
        *,
        code: str | None = None,
        operation: str | None = None,
        correlation_id: str | None = None,
        component: str | None = None,
        severity: str | None = None,
        retryable: bool | None = None,
        context: dict[str, Any] | None = None,
        cause: Exception | None = None,
        entry: Any = None,
        state: str = "ERROR",
    ) -> ErrorEnvelope:
        """Rapporte une occurrence et retourne son enveloppe stable.

        Les exceptions métier ``MasterLibError`` portent déjà leur code et leurs
        métadonnées. Une exception Python non typée reçoit le code de secours,
        sauf si le composant fournit le code précis de l'opération.
        """
        previously_reported = getattr(error, "_masterlib_error_envelope", None)
        if isinstance(previously_reported, ErrorEnvelope):
            if entry is not None and hasattr(entry, "set_state"):
                entry.set_state(
                    state,
                    error=previously_reported.message,
                    error_code=previously_reported.code,
                    error_id=previously_reported.error_id,
                )
            return previously_reported

        if isinstance(error, MasterLibError):
            resolved_code = code or error.code
            message = error.message
            resolved_severity = severity or error.severity
            resolved_retryable = error.retryable if retryable is None else retryable
            details = {**error.context, **(context or {})}
            resolved_component = component or error.component
            resolved_operation = operation or error.operation
        else:
            resolved_code = code or ErrorCodes.INTERNAL_UNHANDLED_EXCEPTION
            # Le message transmis à l'IPC/Rich reste stable et documenté ; le
            # détail brut de l'exception demeure dans le journal local.
            message = ErrorCodes.describe(resolved_code)
            resolved_severity = severity or "error"
            resolved_retryable = bool(retryable)
            details = {"exception_type": type(error).__name__, **(context or {})}
            resolved_component = component or self.component
            resolved_operation = operation

        envelope = ErrorEnvelope(
            code=resolved_code,
            severity=resolved_severity,
            message=message,
            component=resolved_component,
            operation=resolved_operation,
            correlation_id=correlation_id,
            retryable=resolved_retryable,
            context=self._json_safe_context(details),
        )
        with self._lock:
            self._recent_errors.append(envelope)
            listeners = tuple(self._change_listeners)

        for listener in listeners:
            try:
                listener()
            except Exception as exc:
                self.logger.warning("Observateur des incidents en échec : %s", exc)

        log_method = (
            self.logger.warning if resolved_severity == "warning"
            else self.logger.critical if resolved_severity == "critical"
            else self.logger.error
        )
        logged_error = cause or error
        log_method(
            "[%s] error_id=%s component=%s operation=%s message=%s detail=%s",
            envelope.code,
            envelope.error_id,
            envelope.component,
            envelope.operation or "-",
            envelope.message,
            str(logged_error),
            exc_info=(type(logged_error), logged_error, logged_error.__traceback__)
            if logged_error.__traceback__ else None,
        )

        if entry is not None and hasattr(entry, "set_state"):
            entry.set_state(
                state,
                error=envelope.message,
                error_code=envelope.code,
                error_id=envelope.error_id,
            )
            if hasattr(entry, "meta"):
                entry.meta["last_error_component"] = envelope.component
                entry.meta["last_error_operation"] = envelope.operation

        try:
            setattr(error, "_masterlib_error_envelope", envelope)
        except (AttributeError, TypeError):
            pass

        return envelope

    def to_response(
        self,
        error: Exception,
        *,
        operation: str | None = None,
        correlation_id: str | None = None,
        component: str | None = None,
        cause: Exception | None = None,
        code: str | None = None,
        context: dict[str, Any] | None = None,
        severity: str | None = None,
        retryable: bool | None = None,
        entry: Any = None,
        state: str = "ERROR",
    ) -> dict[str, Any]:
        """Retourne une réponse bus JSON-compatible avec le contrat commun."""
        envelope = self.report(
            error,
            code=code,
            operation=operation,
            correlation_id=correlation_id,
            component=component,
            cause=cause,
            context=context,
            severity=severity,
            retryable=retryable,
            entry=entry,
            state=state,
        )
        return {"ok": False, "error": envelope.to_dict()}
