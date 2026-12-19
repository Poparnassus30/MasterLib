"""Finite passive campaign, no control or signals sent to the target."""
from __future__ import annotations

from datetime import datetime, timezone
import math
import platform
from pathlib import Path
import subprocess
import time

import psutil

from .collectors import ProcessCollector
from .report import summarize


def git_reference(path: Path):
    def git(*args):
        return subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-C", str(path), *args],
            capture_output=True, check=True, text=True, timeout=5).stdout.strip()
    root = Path(git("rev-parse", "--show-toplevel")).resolve()
    if root != path.resolve():
        raise ValueError("Indiquer la racine du dépôt Git.")
    return {"project": root.name, "commit": git("rev-parse", "HEAD"),
            "dirty": bool(git("status", "--porcelain"))}


def run_campaign(pids, *, phase, duration, interval, repositories=(), probe=None):
    if (not math.isfinite(duration) or not math.isfinite(interval)
            or not .25 <= interval <= 60 or not interval <= duration <= 600
            or duration / interval > 2400):
        raise ValueError("Durée : intervalle à 600 s ; intervalle 0,25 à 60 s ; 2400 relevés max.")
    collector = ProcessCollector(pids)
    revisions = [git_reference(Path(p)) for p in repositories]
    samples = []
    started_at = datetime.now(timezone.utc).isoformat()
    start = time.monotonic()
    index = 0
    missed = 0
    while index * interval < duration:
        planned = start + index * interval
        now = time.monotonic()
        if now >= start + duration:
            break
        if planned > now:
            time.sleep(planned - now)
        if time.monotonic() >= start + duration:
            break
        begin = time.monotonic()
        sample = collector.sample()
        sample["elapsed_seconds"] = begin - start
        if probe is not None:
            sample["web_snapshot"] = probe.sample(sample["processes"])
        sample["collection_seconds"] = time.monotonic() - begin
        samples.append(sample)
        index += 1
        while index * interval < duration and start + index * interval < time.monotonic():
            index += 1
            missed += 1
    return {
        "schema_version": 1, "phase": phase, "started_at_utc": started_at,
        "requested_duration_seconds": duration, "actual_elapsed_seconds": time.monotonic() - start,
        "interval_seconds": interval, "missed_intervals": missed,
        "target_pids": list(dict.fromkeys(pids)), "repositories": revisions,
        "environment": {"os": platform.platform(), "architecture": platform.machine(),
                        "python": platform.python_version(), "psutil": psutil.__version__,
                        "logical_cpus": psutil.cpu_count(),
                        "memory_total_bytes": psutil.virtual_memory().total},
        "summary": summarize(samples), "samples": samples,
        "limits": ["RSS sums may count shared pages multiple times.",
                   "Processes that start and exit between samples may be missed.",
                   "A newly observed process has no CPU delta yet.",
                   "Snapshot probing adds HTTP traffic; it is not browser rendering.",
                   "No thresholds or load/saturation scenario are asserted."],
    }
