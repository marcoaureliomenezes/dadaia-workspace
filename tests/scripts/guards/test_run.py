"""``scripts/guards/run.py`` given check ids runs those checks alone, and refuses an unknown id.

Size: MEDIUM (spawns the runner over the checkout).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from tests.helpers.oslib import run

pytestmark = pytest.mark.medium
_ROOT = Path(__file__).resolve().parents[3]
_IDS = ["no-model-api-in-ci", "workflow-never-rules"]


def _guards(*argv: str) -> subprocess.CompletedProcess[str]:
    return run([sys.executable, "scripts/guards/run.py", *argv], cwd=_ROOT, check=False)


def test_two_ids_run_exactly_those_two_checks() -> None:
    done = _guards(*_IDS)

    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.splitlines() == ["PASS no-model-api-in-ci", "PASS workflow-never-rules"]


def test_an_unknown_id_exits_2_and_names_the_known_ids() -> None:
    done = _guards("no-such-check")

    assert done.returncode == 2
    assert "'no-such-check'" in done.stderr
    assert all(cid in done.stderr for cid in _IDS)
    assert done.stdout == ""
