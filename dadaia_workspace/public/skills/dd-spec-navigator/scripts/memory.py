#!/usr/bin/env python3
"""What a commit window left stale in product memory, and which atom does not read.

Stdlib only; it writes nothing.

``memory.py <verb> --specs <path>``. `drift` reports the atoms a commit window left stale and
what code no atom covers; `check` reports each way the atoms do not read.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# A projected skill folder is not a package dir to litter: the sibling modules below
# import without leaving a `__pycache__` beside them.
sys.dont_write_bytecode = True
#: One bootstrap statement: this folder and the kernel, at the front.
sys.path[:0] = [
    str(Path(__file__).resolve().parent),
    str(Path(__file__).resolve().parents[2] / "dd-bug-resolution" / "scripts"),
]

import _findings
import _memory_drift as dft
from _memory_check import check
from _platform import use_utf8_stdio
from _refusal import Refusal
from _specs import find_specs, refuse


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="verb", required=True)
    drift = sub.add_parser("drift", help="what a commit window left stale, and what no atom covers")
    drift.add_argument("--since", required=True, help="the window start: a commit sha")
    validate = sub.add_parser("check", help="validate that every atom reads")
    for command in (drift, validate):
        command.add_argument("--json", action="store_true", help="emit the result as JSON")
    for command in (drift, validate):
        command.add_argument("--specs", type=Path, default=None, help="path to the specs/ tree")
    return parser


def _drift(args: argparse.Namespace, specs: Path) -> int:
    """The worklist for the window, exit 1 while either list is non-empty."""
    report = dft.report(specs, args.since)
    print(json.dumps(report, indent=2) if args.json else dft.render(report))
    return 1 if report["atoms"] or report["uncovered"] else 0


def main(argv: list[str] | None = None) -> int:
    use_utf8_stdio()
    args = _parser().parse_args(argv)
    specs = find_specs(args.specs, ledger=None)
    if args.verb == "check":
        return _findings.run_check(check(specs), as_json=args.json)
    try:
        return _drift(args, specs)
    except Refusal as refusal:
        return refuse(refusal, specs)


if __name__ == "__main__":
    raise SystemExit(main())
