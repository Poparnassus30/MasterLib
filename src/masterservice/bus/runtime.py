"""Compatibilité avec l’ancien point d’entrée du broker MasterBus."""

from masterbus.broker import MasterBusBroker
from masterbus.runtime import main

__all__ = ["MasterBusBroker", "main"]

if __name__ == "__main__":
    raise SystemExit(main())
