"""A constitution that is not UTF-8 makes the tree malformed: `dadaia doctor` judges nothing in
it, names the next step with the act that re-encodes it, exits 0 and never raises."""

from __future__ import annotations

from pathlib import Path

import json

import pytest
from typer.testing import CliRunner

from dadaia_workspace.cli.main import app
from tests.features.specs.test_doctor import _make_clean_specs_tree
from tests.features.specs.test_doctor__non_utf8_document import _CP1252

pytestmark = pytest.mark.medium


def test_a_non_utf8_constitution_is_one_next_step_and_never_a_crash(tmp_path: Path) -> None:
    _make_clean_specs_tree(tmp_path)
    path = (tmp_path / "specs" / "constitution.md").resolve()
    path.write_bytes(_CP1252)

    run = CliRunner().invoke(app, ["doctor", "--json", "--specs-dir", str(path.parent)])

    sections = json.loads(run.output)["sections"]
    findings = [f for section in sections.values() for f in section["findings"]]
    assert run.exit_code == 0, run.output
    assert [(f["code"], f["fix"]) for f in findings if str(path) in f["fix"]] == [
        (
            "ONBOARDING",
            f"Agent action: re-encode line 1 of {path} as UTF-8 in place; every other line stays",
        )
    ]
