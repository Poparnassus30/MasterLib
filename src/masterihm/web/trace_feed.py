"""Lecture à la demande du journal MasterBus par une identité web dédiée."""

from __future__ import annotations

import logging
import time
from uuid import UUID

from masterbus import MasterBusClient


class WebTraceReader:
    """Aucune lecture du journal avant une demande HTTP authentifiée."""

    IDLE_SECONDS = 5.0

    def __init__(self, endpoint, component_id: str, credential: str):
        self.endpoint = endpoint
        self.component_id = component_id
        self._credential = credential
        self._client = None
        self._last_read = 0.0

    @staticmethod
    def _valid_cursor(after, session_id) -> bool:
        if type(after) is not int or not 0 <= after <= 2**53 - 1:
            return False
        try:
            return isinstance(session_id, str) and str(UUID(session_id)) == session_id
        except ValueError:
            return False

    def read(self, after=None, session_id=None) -> dict:
        """Commence au dernier événement ou poursuit le curseur propre à l'onglet."""
        if (after is None) != (session_id is None) or (
            after is not None and not self._valid_cursor(after, session_id)
        ):
            raise ValueError("Curseur de trace invalide.")
        try:
            if self._client is None:
                client = MasterBusClient(self.endpoint, self.component_id,
                                         credential=self._credential, timeout=1.5)
                try:
                    client.connect(())
                except Exception:
                    self._close_client(client)
                    raise
                self._client = client
            if after is None:
                page = self._client.read_trace(limit=1)
                # Le premier relevé marque le début de l'observation de cet onglet.
                page.update(events=[], next_cursor=page["latest_sequence"], gap=False, has_more=False)
            else:
                page = self._client.read_trace(after=after, session_id=session_id, limit=100)
            self._last_read = time.monotonic()
            return page
        except Exception:
            self.close()
            raise

    @staticmethod
    def _close_client(client) -> None:
        try:
            client.close()
        except Exception:
            logging.getLogger(__name__).debug("Fermeture du lecteur de trace impossible.")

    def expire(self) -> None:
        if self._client is not None and time.monotonic() - self._last_read >= self.IDLE_SECONDS:
            self.close()

    def close(self) -> None:
        client, self._client = self._client, None
        if client is not None:
            self._close_client(client)
