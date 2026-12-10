"""Interfaces homme-machine fournies par MasterLib.

Le service expose un snapshot commun. L’adaptateur console le présente
aujourd’hui; l’adaptateur web viendra ensuite.
"""

from .service_ihm import ServiceIhm

__all__ = ["ServiceIhm"]
