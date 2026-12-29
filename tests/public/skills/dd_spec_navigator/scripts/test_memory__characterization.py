"""Characterization net for the three public memory seams."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from tests.fixtures.harness_env import suite_env
from tests.helpers.oslib import run, write_text
from tests.helpers.skill_scripts import stage_skill_scripts

pytestmark = pytest.mark.slow(reason="runs the public scripts over a real Git repository")

_ATOM = """\
---
slug: alpha
title: Alpha
tldr: Alpha feature.
summary: Fixture.
tags: [one, two]
sources:
  - src/alpha/**
---

# Alpha

Tracks [[beta]].
"""


def _run(script: Path, repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return run(
        [sys.executable, str(script), *args], cwd=repo, env=suite_env(os.environ, repo), check=False
    )


def _git(repo: Path, *args: str) -> str:
    result = run(
        [
            "git",
            "-c",
            "user.name=fixture",
            "-c",
            "user.email=fixture@example.invalid",
            *args,
        ],
        cwd=repo,
        env=suite_env(os.environ, repo),
        check=True,
    )
    return result.stdout.strip()


def test_drift_pins_exit_and_output(tmp_path: Path) -> None:
    script = (
        stage_skill_scripts("dd-spec-navigator", tmp_path / "skills/dd-spec-navigator/scripts")
        / "memory.py"
    )
    repo = tmp_path / "repo"
    atom = repo / "specs/memory/product/platform/alpha.md"
    atom.parent.mkdir(parents=True)
    write_text(atom, _ATOM)
    source = repo / "src/alpha/core.py"
    source.parent.mkdir(parents=True)
    write_text(source, "value = 1\n")
    _git(repo.parent, "init", "-q", str(repo))

    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "base")
    base = _git(repo, "rev-parse", "HEAD")
    write_text(source, "value = 2\n")
    _git(repo, "commit", "-qam", "change alpha")

    drifted = _run(
        script,
        repo,
        "drift",
        "--since",
        base,
        "--json",
        "--specs",
        str(repo / "specs"),
    )

    assert (drifted.returncode, drifted.stderr) == (1, "")
    assert json.loads(drifted.stdout) == {
        "since": base,
        "atoms": [
            {
                "slug": "alpha",
                "path": "specs/memory/product/platform/alpha.md",
                "matched": ["src/alpha/core.py"],
            }
        ],
        "uncovered": [],
        "files": [
            {
                "slug": "alpha",
                "path": "specs/memory/product/platform/alpha.md",
                "delete": [],
                "thin": [],
            }
        ],
    }
