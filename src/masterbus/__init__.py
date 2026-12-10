"""API publique de communication interprocessus de MasterLib."""

from .envelope import BusEnvelope
from .client import MasterBusClient

__all__ = ["BusEnvelope", "MasterBusClient"]
