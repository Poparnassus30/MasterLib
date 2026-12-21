"""Demandes du superviseur au routeur, sans exécution de code métier."""

import logging

from masterbus import MasterBusClient


class WebUmlActions:
    """Identité dédiée, autorisée uniquement à demander une actualisation UML."""

    def __init__(self, endpoint, component_id: str, credential: str):
        self.endpoint = endpoint
        self.component_id = component_id
        self._credential = credential

    def refresh(self) -> dict:
        client = MasterBusClient(self.endpoint, self.component_id,
                                 credential=self._credential, timeout=2.0)
        try:
            client.connect()
            return client.request("masterkernel.service.manager.bus",
                                  "masterservice.uml.refresh", {}, timeout=5.0)
        finally:
            try:
                client.close()
            except Exception:
                logging.getLogger(__name__).debug("Fermeture du demandeur UML impossible.")


class WebTraceActions:
    """Ne possède pas le droit de commander directement le broker."""

    def __init__(self, endpoint, component_id: str, credential: str):
        self.endpoint = endpoint
        self.component_id = component_id
        self._credential = credential

    def set_enabled(self, enabled: bool) -> dict:
        client = MasterBusClient(self.endpoint, self.component_id,
                                 credential=self._credential, timeout=2.0)
        try:
            client.connect()
            return client.request("masterkernel.service.manager.bus",
                                  "masterservice.trace.set", {"enabled": enabled}, timeout=5.0)
        finally:
            try:
                client.close()
            except Exception:
                logging.getLogger(__name__).debug("Fermeture du demandeur trace impossible.")
