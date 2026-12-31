"""`dadaia doctor` over an explicit ``--specs-dir`` needs no
instance around it.

CI runs the doctor over a bare checkout (``dadaia doctor --specs-dir specs``): there
is no ``.dadaia/states/`` above the runner's cwd. The `specs` and `ledgers` sections
read the tree they were pointed at; the `workspace` section, with no instance to
walk, is empty (0/0) — never a refusal. With NOTHING to read (no instance, no
explicit tree) the run still refuses with the one initialization message.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from dadaia_workspace.cli.main import app
from dadaia_workspace.core.platform import PLATFORM
from dadaia_workspace.core.specs_version import state
from dadaia_workspace.features.specs.canon import scaffold
from tests.helpers.oslib import write_text

_runner = CliRunner()
_REPO_ROOT = Path(__file__).resolve().parents[3]
_TEMPLATES_DIR = _REPO_ROOT / "dadaia_workspace" / "public" / "templates"


@pytest.fixture
def no_instance(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DADAIA_CONTEXT", raising=False)
    return tmp_path


@pytest.mark.medium
def test_explicit_specs_dir_is_read_with_no_instance_around(no_instance: Path) -> None:
    specs = no_instance / "specs"
    scaffold(specs, project_name="bare", force=False, public_dir=_TEMPLATES_DIR.parent)

    run = _runner.invoke(app, ["doctor", "--json", "--specs-dir", str(specs)])

    payload = json.loads(run.output)
    assert set(payload["sections"]) == {"workspace", "specs", "ledgers"}, run.output
    assert payload["sections"]["workspace"]["findings"] == []
    assert "specs" in payload["sections"] and "ledgers" in payload["sections"]
    assert run.exit_code == 0, run.output


@pytest.mark.medium
def test_an_absent_specs_dir_is_one_finding_and_its_fix_clears_the_doctor(
    no_instance: Path,
) -> None:
    specs = no_instance / "specs"

    run = _runner.invoke(app, ["doctor", "--json", "--specs-dir", str(specs)])

    sections = json.loads(run.output)["sections"]
    found = [f for section in sections.values() for f in section["findings"]]
    assert [f["fix"] for f in found] == [state(specs)[1]], run.output
    assert run.exit_code == 1
    assert _runner.invoke(app, ["specs", "init", "--specs-dir", str(specs)]).exit_code == 0
    assert _runner.invoke(app, ["doctor", "--specs-dir", str(specs)]).exit_code == 0


@pytest.mark.medium
@pytest.mark.parametrize("kind", ["file", "fifo"])
def test_a_non_directory_at_the_specs_dir_is_one_finding_and_moving_it_aside_clears_the_doctor(
    kind: str, no_instance: Path
) -> None:
    specs = no_instance / "specs"
    if kind == "fifo":
        if PLATFORM.windows:
            pytest.skip("a FIFO needs POSIX")
        os.mkfifo(specs)
    else:
        write_text(specs, "")

    run = _runner.invoke(app, ["doctor", "--json", "--specs-dir", str(specs)])

    sections = json.loads(run.output)["sections"]
    found = [f for section in sections.values() for f in section["findings"]]
    assert [(f["code"], f["fix"]) for f in found] == [
        ("SPECS-ABSENT", f"Agent action: move {specs} aside, it is not a directory")
    ], run.output
    assert run.exit_code == 1
    specs.rename(no_instance / "moved-aside")
    assert _runner.invoke(app, ["specs", "init", "--specs-dir", str(specs)]).exit_code == 0
    assert _runner.invoke(app, ["doctor", "--specs-dir", str(specs)]).exit_code == 0


@pytest.mark.medium
@pytest.mark.parametrize("flags", [[], ["--fix"]], ids=["plain", "fix"])
@pytest.mark.parametrize(
    ("kind", "step", "constitution"),
    [
        ("upgradable", "specs", "---\nspecs_pattern_version: 13\n---\n"),
        ("foreign", "specs", "# Constitution\n"),
        ("foreign", "specs", None),
        ("malformed", "constitution", "---\ngitflow: {principal: main\n---\n"),
    ],
    ids=["upgradable", "unstamped", "no-constitution", "malformed"],
)
def test_a_tree_that_is_not_canonical_is_one_next_step_and_nothing_in_it_is_judged_or_written(
    kind: str, step: str, constitution: str | None, flags: list[str], no_instance: Path
) -> None:
    specs = no_instance / "specs"
    scaffold(specs, project_name="bare", force=False, public_dir=_TEMPLATES_DIR.parent)
    (specs / "bugs" / "AGENTS.md").unlink()
    (specs / "constitution.md").unlink()
    if constitution is not None:
        write_text(specs / "constitution.md", constitution)
    before = {p: p.read_bytes() for p in specs.rglob("*") if p.is_file()}

    run = _runner.invoke(app, ["doctor", "--json", *flags, "--specs-dir", str(specs)])

    assert state(specs)[0] == kind
    sections = json.loads(run.output)["sections"]
    found = [f for section in sections.values() for f in section["findings"]]
    assert [(f["code"], f["verdict"], f["step"], f["fix"]) for f in found] == [
        ("ONBOARDING", "info", step, state(specs)[1])
    ], run.output
    assert found[0]["message"].endswith(f"specs tree {specs} is {kind}"), run.output
    assert run.exit_code == 0
    assert {p: p.read_bytes() for p in specs.rglob("*") if p.is_file()} == before


def test_nothing_to_read_refuses_with_one_fix(no_instance: Path) -> None:
    run = _runner.invoke(app, ["doctor"])

    assert run.exit_code == 1
    assert run.output.count("\nfix: ") == 1


def test_two_trees_is_a_usage_error_before_any_resolution(no_instance: Path) -> None:
    run = _runner.invoke(app, ["doctor", "--context", "ctx", "--specs-dir", str(no_instance)])

    assert run.exit_code == 2, run.output
    # Rich box-wraps the usage error at the runner's width and may split a token across
    # lines: strip ANSI codes and box glyphs before asserting the tokens are named.
    clean = re.sub(r"\x1b\[[0-9;]*m", "", run.output)
    clean = re.sub(r"[\u2500-\u257f\n ]", "", clean)
    assert "--context" in clean and "--specs-dir" in clean, run.output
