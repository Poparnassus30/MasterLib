"""Bounded machine-readable reports and nearest-rank statistics."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path


def statistics(values):
    known = sorted(v for v in values if v is not None)
    if not known:
        return {"count": 0, "min": None, "p50": None, "p95": None, "max": None}
    def percentile(q):
        return known[max(0, math.ceil(len(known) * q) - 1)]
    return {"count": len(known), "min": known[0], "p50": percentile(.5),
            "p95": percentile(.95), "max": known[-1]}


def summarize(samples):
    rss, cpu, threads = [], [], []
    probes = []
    for sample in samples:
        processes = sample["processes"]
        complete = (sample["roots_present"] == sample["roots_expected"]
                    and sample["read_errors"] == 0 and bool(processes))
        rss.append(sum(p["rss_bytes"] for p in processes) if complete else None)
        threads.append(sum(p["threads"] for p in processes) if complete else None)
        values = [p["cpu_percent_one_core"] for p in processes]
        cpu.append(sum(values) if complete and all(v is not None for v in values) else None)
        if "web_snapshot" in sample:
            probes.append(sample["web_snapshot"])
    success = [p for p in probes if p["error"] is None and p["status"] == 200]
    return {
        "samples": len(samples),
        "incomplete_samples": sum(v is None for v in rss),
        "target_rss_sum_bytes": statistics(rss),
        "target_threads": statistics(threads),
        "target_cpu_percent_one_core": statistics(cpu),
        "observer_cpu_percent_one_core": statistics(
            s["observer"]["cpu_percent_one_core"] for s in samples),
        "web": {"requests": len(probes), "successful": len(success),
                "failed": len(probes) - len(success),
                "fresh": sum(p["snapshot"]["connected"] and not p["snapshot"]["stale"] for p in success),
                "successful_latency_ms": statistics(p["latency_ms"] for p in success),
                "successful_response_bytes": statistics(p["response_bytes"] for p in success)},
    }


def write_report(path: Path, report: dict):
    """Create only, not overwrite a report. Files are private by default."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(report, file, ensure_ascii=False, indent=2, allow_nan=False)
            file.write("\n")
    except BaseException:
        path.unlink(missing_ok=True)
        raise
