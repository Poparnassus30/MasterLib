"""Optional D17 read-only sampling of the existing authenticated web snapshot."""
from __future__ import annotations

import http.client
import json
import math
import time
from pathlib import Path

import psutil

MAX_RESPONSE_BYTES = 4 * 1024 * 1024


def _number(value):
    return value if type(value) in (int, float) and math.isfinite(value) and value >= 0 else None


def _aggregate(values):
    values = [_number(v) for v in values]
    known = [v for v in values if v is not None]
    return {"sum": sum(known) if known else None, "known": len(known), "total": len(values)}


def summarize_snapshot(data):
    """Keep whitelisted measurements only; no payload, token, identity or path."""
    metrics = data.get("metrics", {})
    if not isinstance(metrics, dict):
        raise ValueError("Métriques absentes.")
    processes = metrics.get("processes", {})
    if not isinstance(processes, dict):
        raise ValueError("Processus métriques invalides.")
    rows = [v for v in processes.values() if isinstance(v, dict)]
    system = metrics.get("system", {})
    availability = data.get("availability", {})
    # The HTTP envelope separates supervision state (snapshot) from metrics.
    snapshot = data.get("snapshot")
    registry = snapshot.get("registry") if isinstance(snapshot, dict) else None
    entries = registry.get("entries") if isinstance(registry, dict) else None
    return {
        "revision": _number(data.get("revision")),
        "metrics_sequence": _number(metrics.get("metrics_sequence")),
        "host_cpu_percent": _number(system.get("cpu_percent")),
        "host_memory_used_bytes": _number(system.get("memory_used_bytes")),
        "registry_entries": len(entries) if isinstance(entries, dict) else None,
        "registered_cpu_percent_one_core": _aggregate(r.get("cpu_percent") for r in rows),
        "registered_rss_bytes": _aggregate(r.get("memory_rss_bytes") for r in rows),
        "connected": availability.get("connected") is True,
        "stale": availability.get("stale") is not False,
    }


class MasterLibSnapshotProbe:
    """Use the existing private endpoint helper and only GET /api/snapshot."""

    def __init__(self, endpoint: Path):
        # Only the optional profile imports the framework's existing validator.
        from masterihm.web.endpoint import read_endpoint
        self._read_endpoint = read_endpoint
        self.endpoint = endpoint
        self._read_endpoint(endpoint)  # fail before the campaign on invalid credentials

    def sample(self, processes: list[dict]) -> dict:
        started = time.monotonic()
        result = {"status": None, "response_bytes": None, "snapshot": None, "error": None}
        conn = None
        try:
            endpoint = self._read_endpoint(self.endpoint)
            target = next((p for p in processes if p["pid"] == endpoint["pid"]), None)
            if (target is None or psutil.Process(endpoint["pid"]).create_time()
                    != target["created_at_epoch"]):
                raise ValueError("Serveur web hors des processus mesurés.")
            conn = http.client.HTTPConnection("127.0.0.1", endpoint["port"], timeout=2)
            conn.request("GET", "/api/snapshot",
                         headers={"Authorization": "Bearer " + endpoint["token"]})
            response = conn.getresponse()
            result["status"] = response.status
            body = response.read(MAX_RESPONSE_BYTES + 1)
            result["response_bytes"] = len(body)
            if len(body) > MAX_RESPONSE_BYTES:
                result["error"] = "response_limit"
            elif response.status == 200:
                result["snapshot"] = summarize_snapshot(json.loads(body))
            else:
                result["error"] = "http_status"
        except (OSError, ValueError, TypeError, AttributeError, http.client.HTTPException, psutil.Error):
            # Never include exception text that might contain credentials or response data.
            result["error"] = "probe_failed"
        finally:
            if conn is not None:
                conn.close()
            result["latency_ms"] = 1000 * (time.monotonic() - started)
        return result
