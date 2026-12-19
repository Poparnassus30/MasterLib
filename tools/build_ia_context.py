#!/usr/bin/env python3
"""Offline entry point for MasterContext, without installing MasterLib."""
import argparse
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from mastercontext import AIContextBuilder, ContextBuildError


def _output_dir(root):
    out = root.resolve()
    for component in ("build", "ia_context"):
        out = out / component
        if out.is_symlink() or (out.exists() and not out.is_dir()):
            raise ContextBuildError(f"Répertoire de sortie non sûr : {out}")
        out.mkdir(exist_ok=True)
    return out


def _write(path, content):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ContextBuildError(f"Sortie non régulière : {path}")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        try:
            handle.write(content)
            handle.close()
            tmp.replace(path)
        finally:
            tmp.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", action="append", type=Path, help="Racine Git, répétable (défaut : MasterLib)")
    parser.add_argument("--diagnostic", help="Ex. D17 : index et documents ciblés")
    parser.add_argument("--max-chars", type=int, default=65_000, help="Budget Markdown en caractères, pas en tokens")
    parser.add_argument("--json", action="store_true", help="Écrire également le contexte structuré JSON")
    parser.add_argument("--timestamped", action="store_true", help="Conserver une copie Markdown horodatée en UTC")
    args = parser.parse_args(argv)
    repos = args.repo or [ROOT]
    try:
        context = AIContextBuilder().build(repos, diagnostic=args.diagnostic, max_chars=args.max_chars)
        out = _output_dir(repos[0])
        markdown = context.to_markdown()
        target = out / "agent_ia.md"
        _write(target, markdown)
        if args.json:
            _write(out / "agent_ia.json", context.to_json())
        if args.timestamped:
            stamp = context.generated_at[:19].replace("-", "").replace(":", "").replace("T", "_")
            _write(out / f"ia_context_{stamp}Z.md", markdown)
        print(f"{target}: {len(markdown)} caractères, {len(context.sections)} sections, {len(context.omitted)} omissions")
        for warning in context.warnings:
            print(f"Attention : {warning}", file=sys.stderr)
        return 0
    except (ContextBuildError, OSError) as exc:
        print(f"Contexte non généré : {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
