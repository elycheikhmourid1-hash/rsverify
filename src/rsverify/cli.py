"""Command-line interface: rsverify PATH [--format markdown|json] [--output FILE] [--run-tests]."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .checks import audit
from .report import to_json, to_markdown


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="rsverify",
        description="Audit a research software repository for verification and reproducibility practices.",
    )
    p.add_argument("path", nargs="?", default=".", help="repository to audit (default: current directory)")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown")
    p.add_argument("--output", "-o", help="write the report to this file instead of stdout")
    p.add_argument("--name", help="display name for the repository in the report")
    p.add_argument("--run-tests", action="store_true",
                   help="also execute the repository's Python tests with pytest (runs code from the repository)")
    p.add_argument("--fail-on-gap", action="store_true", help="exit with status 2 if any check is a gap")
    p.add_argument("--version", action="version", version=f"rsverify {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.path)
    if not root.is_dir():
        print(f"rsverify: not a directory: {root}", file=sys.stderr)
        return 1
    findings = audit(root, execute_tests=args.run_tests)
    text = to_json(root.resolve(), findings) if args.format == "json" else to_markdown(root.resolve(), findings, args.name)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    if args.fail_on_gap and any(f.status == "gap" for f in findings):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
