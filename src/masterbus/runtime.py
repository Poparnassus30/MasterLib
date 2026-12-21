"""Point d'entrée du subprocess broker MasterBus géré par le Kernel."""

from __future__ import annotations

import logging
import os
import signal

from masterbus.broker import MasterBusBroker
from masterbus.security import BusAuthority


def main() -> int:
    """Démarre le broker avec sa configuration transmise par le Kernel."""
    endpoint = os.environ.get("MASTERLIB_BUS_ENDPOINT_FILE")
    node_id = os.environ.get("MASTERLIB_NODE_ID")
    if not endpoint or not node_id:
        logging.basicConfig(level=logging.INFO)
        logging.getLogger("MasterBus").error("Configuration du broker MasterBus absente.")
        return 2

    logging.basicConfig(
        level=os.environ.get("MASTERLIB_LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s [MasterBus] %(message)s",
    )
    try:
        authority = BusAuthority(node_id, os.environ["MASTERLIB_BUS_AUTHORITY_KEY"])
    except (KeyError, ValueError):
        logging.getLogger("MasterBus").error("Autorité locale MasterBus absente ou invalide.")
        return 2
    broker = MasterBusBroker(endpoint, node_id, authority=authority,
                             trace_enabled=os.environ.get("MASTERLIB_TRACE_ENABLED", "0") == "1")
    signal.signal(signal.SIGTERM, lambda *_args: broker.stop())
    signal.signal(signal.SIGINT, lambda *_args: broker.stop())
    broker.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
