"""Direct CLI; requires Python and psutil, not an installed or running MasterLib."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys

# Import the local module itself without importing the MasterModule framework.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from module_benchmark.runner import run_campaign
    from module_benchmark.report import write_report
else:
    from .runner import run_campaign
    from .report import write_report

import psutil


def _measure(*, pids, phase, duration, interval, repositories, web_endpoint, output,
             job_context=None):
    """Single measurement and report path for both entrypoints."""
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", phase):
        raise ValueError("Identifiant de phase invalide.")
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        raise ValueError("La sortie doit être un fichier nouveau dans un dossier existant.")
    probe = None
    if web_endpoint is not None:
        # The optional profile reuses the existing endpoint validator.
        sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
        if __package__ in (None, ""):
            from module_benchmark.masterlib_profile import MasterLibSnapshotProbe
        else:
            from .masterlib_profile import MasterLibSnapshotProbe
        probe = MasterLibSnapshotProbe(Path(web_endpoint))
    result = run_campaign(pids, phase=phase, duration=duration,
                          interval=interval, repositories=repositories, probe=probe)
    if job_context is not None:
        result["job_context"] = job_context
    write_report(output, result)
    return result


def execute(payload, *, logger):
    """Adapt the admitted MasterModule job, without duplicating sampling."""
    output = Path(payload["output_directory"]) / "benchmark.json"
    job_context = {key: payload[key] for key in
                   ("job_id", "module_id", "command", "request_context")}
    duration = payload["duration"]
    if duration >= payload["timeout_seconds"]:
        raise ValueError("Le délai du job doit dépasser la durée demandée (préparation et collecte incluses).")
    try:
        result = _measure(pids=payload["pid"], phase=payload["phase"],
                          duration=duration, interval=payload["interval"],
                          repositories=payload["repo"], web_endpoint=payload.get("web_endpoint"),
                          output=output, job_context=job_context)
    except (ValueError, OSError, psutil.Error, subprocess.SubprocessError) as exc:
        # Runtime logs exceptions and sends their messages over the bus.
        # Do not propagate raw endpoint data, credentials or command output.
        raise RuntimeError(
            f"Benchmark non terminé ({type(exc).__name__}) ; vérifier PID, paramètres, droits et sortie."
        ) from None
    logger.info("Campagne Benchmark terminée : %s relevés.", result["summary"]["samples"])
    return {
        "job_id": job_context["job_id"],
        "phase": result["phase"],
        "requested_duration_seconds": result["requested_duration_seconds"],
        "actual_elapsed_seconds": result["actual_elapsed_seconds"],
        "summary": result["summary"],
        "artifacts": [{"name": output.name, "path": str(output), "format": "json"}],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int, action="append", required=True, help="PID racine, répétable")
    parser.add_argument("--phase", required=True, help="Identifiant de phase sans espace")
    parser.add_argument("--duration", type=float, default=30)
    parser.add_argument("--interval", type=float, default=1)
    parser.add_argument("--repo", type=Path, action="append", default=[], help="Racine Git, répétable")
    parser.add_argument("--web-endpoint", type=Path, help="Endpoint web MasterLib privé (optionnel)")
    parser.add_argument("--output", type=Path, required=True, help="Nouveau fichier JSON, jamais écrasé")
    args = parser.parse_args(argv)
    try:
        result = _measure(pids=args.pid, phase=args.phase, duration=args.duration,
                          interval=args.interval, repositories=args.repo,
                          web_endpoint=args.web_endpoint, output=args.output)
        print(f"Rapport : {args.output} — {result['summary']['samples']} relevés")
        return 0
    except (ValueError, OSError, psutil.Error, subprocess.SubprocessError) as exc:
        # Do not display credentials, raw endpoint data, or response text.
        print(f"Benchmark non terminé ({type(exc).__name__}) ; vérifier PID, paramètres, droits et sortie.", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Campagne interrompue ; aucun signal envoyé à la cible.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
