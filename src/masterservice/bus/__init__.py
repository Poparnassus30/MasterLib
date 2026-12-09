"""API publique de communication interprocessus de MasterLib."""

from masterservice.bus.envelope import BusEnvelope
from masterservice.bus.client import MasterBusClient

__all__ = ["BusEnvelope", "MasterBusClient"]
