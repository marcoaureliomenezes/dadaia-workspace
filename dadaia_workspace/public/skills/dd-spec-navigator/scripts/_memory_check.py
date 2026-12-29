#!/usr/bin/env python3
"""What a readable memory tree is HERE: `product/` exists and every atom parses.

The atoms' schema is the library lint's (the doctor's LINT-1, over this skill's one
grammar).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import _findings
from _memory_drift import atoms, feature
from _memory_schema import CODE, PRODUCT
from _platform import Undecodable, act
from _refusal import Refusal

Finding = dict[str, Any]


@_findings.decodable(CODE)
def check(specs: Path) -> list[Finding]:
    """The one finding that stops the atoms being read, or none."""
    try:
        for path in atoms(specs):
            feature(path, specs)
    except Undecodable:
        raise  # `decodable` names the file
    except Refusal as exc:  # a missing tree keeps the refusal's own fix, which makes it
        fix = exc.fix
        if (specs / PRODUCT).is_dir():
            fix = act("agent", f"correct the source atom — {exc} (specs/memory/AGENTS.md)")
        return [_findings.finding(CODE, PRODUCT, 0, str(exc), fix)]
    return []
