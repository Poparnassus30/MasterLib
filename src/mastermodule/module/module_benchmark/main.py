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
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", args.phase):
            raise ValueError("Identifiant de phase invalide.")
        if args.output.exists() or args.output.is_symlink() or not args.output.parent.is_dir():
            raise ValueError("La sortie doit être un fichier nouveau dans un dossier existant.")
        probe = None
        if args.web_endpoint is not None:
            # Load the existing endpoint validator from this source checkout only.
            sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
            if __package__ in (None, ""):
                from module_benchmark.masterlib_profile import MasterLibSnapshotProbe
            else:
                from .masterlib_profile import MasterLibSnapshotProbe
            probe = MasterLibSnapshotProbe(args.web_endpoint)
        result = run_campaign(args.pid, phase=args.phase, duration=args.duration,
                              interval=args.interval, repositories=args.repo, probe=probe)
        write_report(args.output, result)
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
