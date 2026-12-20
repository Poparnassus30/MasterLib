"""Client public pour soumettre et suivre des jobs MasterModule par MasterBus."""

from __future__ import annotations

import time
import uuid
from typing import Any

from masterbus import MasterBusClient
from masterservice.errors import MasterLibError


def query_job_status(bus: MasterBusClient, job_id: str, *, timeout: float = 5.0) -> dict:
    """Consulte le registre via MasterService après la perte d'une notification."""
    return bus.request(
        "masterkernel.service.manager.bus", "masterservice.module.job.status",
        {"job_id": job_id}, timeout=timeout,
    )


class MasterModuleClient:
    """Soumet les jobs au contrôleur du Kernel et attend leurs événements finaux."""

    CONTROLLER_ID = "masterkernel.service.manager.bus"
    SUBMIT_TOPIC = "masterservice.module.job.submit"
    COMPLETED_TOPIC = "module.job.completed"
    FAILED_TOPIC = "module.job.failed"

    def __init__(self, bus: MasterBusClient) -> None:
        self.bus = bus
        self.bus.connect((self.COMPLETED_TOPIC, self.FAILED_TOPIC))
        self._deferred: list[Any] = []

    @classmethod
    def connect(cls, endpoint_file, component_id: str, *, node_id: str | None = None,
                credential: str | None = None):
        """Crée le client depuis l'endpoint et le jeton du composant."""
        return cls(MasterBusClient(endpoint_file, component_id, node_id=node_id, credential=credential))

    def submit_job(
        self,
        module_id: str,
        command: str,
        arguments: dict[str, Any],
        *,
        timeout: float = 10.0,
    ) -> dict[str, Any]:
        """Demande au Kernel de démarrer le module puis d'y relayer la commande."""
        response = self.bus.request(
            self.CONTROLLER_ID,
            self.SUBMIT_TOPIC,
            {
                "request_id": str(uuid.uuid4()),
                "module_id": module_id,
                "command": command,
                "arguments": arguments,
            },
            timeout=timeout,
        )
        if not response.get("accepted"):
            raise RuntimeError(response.get("error", "Le job module a été refusé."))
        return response

    def wait_job(self, job_id: str, *, timeout: float = 600.0) -> dict[str, Any]:
        """Attend l'événement final d'un job sans interroger le broker en boucle."""
        for index, deferred in enumerate(self._deferred):
            if (deferred.topic in {self.COMPLETED_TOPIC, self.FAILED_TOPIC}
                    and deferred.payload.get("job_id") == job_id):
                message = self._deferred.pop(index)
                with self.bus.processing(message):
                    return message.payload
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()
            try:
                message = self.bus.receive(timeout=remaining)
            except (MasterLibError, OSError):
                # La rupture du transport n'est pas un verdict sur le job.
                # La consultation peut réussir si le broker est revenu.
                break
            if message is None:
                break
            if (message.topic in {self.COMPLETED_TOPIC, self.FAILED_TOPIC}
                    and message.payload.get("job_id") == job_id):
                with self.bus.processing(message):
                    return message.payload
            self._deferred.append(message)
        try:
            status = query_job_status(self.bus, job_id)
        except Exception as exc:
            raise TimeoutError(f"État final du job {job_id} indisponible.") from exc
        if status.get("found") and status.get("state") in {"COMPLETED", "FAILED", "CANCELLED"}:
            return {key: value for key, value in status.items() if key != "found"}
        raise TimeoutError(f"Le job {job_id} n'a pas terminé dans le délai prévu.")

    def close(self) -> None:
        """Ferme proprement l'inscription du client auprès de MasterBus."""
        self.bus.close()
