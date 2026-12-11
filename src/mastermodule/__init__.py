"""Contrat et client publics pour les modules de MasterLib."""

from .client import MasterModuleClient
from .manifest import ModuleManifest

__all__ = ["MasterModuleClient", "ModuleManifest"]
