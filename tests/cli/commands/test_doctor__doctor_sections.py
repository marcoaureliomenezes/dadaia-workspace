"""One `dadaia doctor`: three sections over one rule registry.

`dadaia doctor` renders `workspace`, `specs` and
`ledgers` in that order, one line `<CODE> <verdict> <message>` per finding; a release
state defect is release.py check's one finding; and the two commands this one
replaces (`specs doctor`, `backlog doctor`) no longer exist.
Size: SMALL — Typer CliRunner over tmp_path trees plus one in-process run over this
repo's own specs/; no subprocess, no network.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from dadaia_workspace.cli.help_digest import command_paths
from dadaia_workspace.cli.main import app
from dadaia_workspace.core.cli_line import git_line
from dadaia_workspace.core.gitflow import merge_frontmatter
from dadaia_workspace.core.specs_version import CANONICAL_SPECS_VERSION, state
from tests.helpers.cli_root import live_root
from tests.helpers.oslib import read_text, run, write_text
from tests.helpers.oslib import write_text as os_write_text

_runner = CliRunner()
_REPO_ROOT = Path(__file__).resolve().parents[3]
_SECTIONS = ("workspace", "specs", "ledgers")


def _run(*args: str) -> Any:
    return _runner.invoke(app, ["doctor", *args])


def test_every_human_line_is_a_finding_or_its_fix() -> None:
    """Every stdout line is `<CODE> <verdict> <message>` or a `fix: <command>` line —
    no score line, no header, nothing else."""
    result = _run("--specs-dir", str(_REPO_ROOT / "specs"))
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        assert line.startswith("fix: ") or re.match(r"^[A-Za-z][A-Za-z0-9-]+ [a-z]+ ", line), line


def test_json_carries_every_section() -> None:
    result = _run("--specs-dir", str(_REPO_ROOT / "specs"), "--json")
    payload = json.loads(result.stdout)
    assert set(payload["sections"]) == set(_SECTIONS)
    for name in _SECTIONS:
        section = payload["sections"][name]
        for finding in section["findings"]:
            assert set(finding) >= {"code", "verdict", "message"}
    assert "compliance" not in payload
    assert "fixed" in payload


def _live_release(specs: Path, **over: Any) -> Path:
    """A live 0.5.0 in DEFINITION, one field broken by the caller."""
    release_dir = specs / "releases" / "0.5.0"
    release_dir.mkdir(parents=True)
    merge_frontmatter(specs, specs_pattern_version=CANONICAL_SPECS_VERSION)
    state = {"schema": "release-state-v1", "release": "0.5.0", "phase": "DEFINITION",
             "defined": None, "implemented": None, "shipped": None, "log": [], **over}  # fmt: skip
    os_write_text(release_dir / "_RELEASE.json", json.dumps(state, indent=2) + "\n")
    return release_dir / "_RELEASE.json"


def _release_findings(specs: Path) -> tuple[list[dict[str, Any]], list[str]]:
    """(the doctor's findings naming the release state, every specs-section code)."""
    payload = json.loads(_run("--specs-dir", str(specs), "--json").stdout)
    sections = payload["sections"]
    named = [f for s in sections.values() for f in s["findings"] if "_RELEASE.json" in f["message"]]
    return named, [f["code"] for f in sections["specs"]["findings"]]


def test_a_mis_cased_phase_is_one_finding_whose_fix_clears_it(tmp_path: Path) -> None:
    """Phase 'closure' yields exactly one
    finding, whose fix is `Agent action:` naming the file, the keys its message names and the law;
    the repair clears it."""
    state = _live_release(tmp_path / "specs", phase="closure")
    named, _ = _release_findings(tmp_path / "specs")
    assert len(named) == 1 and named[0]["code"] == "LEDGER-RELEASE-SCHEMA", named
    assert named[0]["fix"].startswith(
        f"Agent action: {state.resolve()} fails at the keys this finding names "
    ), named
    log = git_line(state.resolve().parent, "log", "-p", "--", state.name)
    assert f"`{log}`" in named[0]["fix"], named
    os_write_text(state, read_text(state).replace('"closure"', '"CLOSURE"'))
    assert not [f for f in _release_findings(tmp_path / "specs")[0] if "'closure'" in f["message"]]


@pytest.mark.parametrize(
    "over",
    [
        {"release": 5},
        {"extra": 1},
        {"phase": "WORKING"},
        {"defined": {"sha": "x"}},
        {
            "log": [
                {"ts": "2", "agent": "a", "kind": "note", "text": "t"},
                {"ts": "1", "agent": "a", "kind": "note", "text": "t"},
            ]
        },
    ],  # fmt: skip
)
def test_doctor_release_findings_are_the_scripts(tmp_path: Path, over: dict[str, Any]) -> None:
    """The doctor's release findings are release.py check's (LEDGER-RELEASE-SCHEMA) alone."""
    _live_release(tmp_path / "specs", **over)
    named, specs_codes = _release_findings(tmp_path / "specs")
    script = run([sys.executable, str(_REPO_ROOT / "dadaia_workspace/public/skills/dd-release-implementation"
                             "/scripts/release.py"), "check", "--specs", str(tmp_path / "specs"),
         "--json"], check=False)  # fmt: skip
    expected = [f"{f['path']}:{f['line']} {f['message']}" for f in json.loads(script.stdout)]
    assert expected and [f["message"] for f in named] == expected
    assert {f["code"] for f in named} == {"LEDGER-RELEASE-SCHEMA"}
    assert not [
        c
        for c in specs_codes
        if c.startswith("RELEASE-TREE") or c in ("SPEC-DOC-003", "SPEC-DOC-009")
    ]


def test_specs_doctor_and_backlog_doctor_commands_are_gone() -> None:
    """(c) the two replaced commands are DELETED, not aliased — no hidden survivor in
    the Typer tree, and therefore none in the backlog subject registry's CLI anchors."""
    anchors = {" ".join(p) for p in command_paths(live_root())}
    assert "specs doctor" not in anchors
    assert "backlog doctor" not in anchors
    assert "doctor" in anchors
    for group, verb in (("specs", "doctor"), ("backlog", "doctor")):
        result = _runner.invoke(app, [group, verb, "--help"])
        assert result.exit_code != 0, f"`dadaia {group} {verb}` still resolves"


@pytest.mark.parametrize("kind", ["absent", "file"])
def test_a_specs_dir_holding_no_tree_is_one_specs_section_finding_carrying_the_state_fix(
    kind: str, tmp_path: Path
) -> None:
    """The specs section holds the one finding carrying `state()`'s fix, and the payload still
    names the tree the run resolved."""
    specs = tmp_path / "specs"
    if kind == "file":
        write_text(specs, "")

    result = _run("--specs-dir", str(specs), "--json")

    payload = json.loads(result.stdout)
    assert [f["fix"] for f in payload["sections"]["specs"]["findings"]] == [state(specs)[1]]
    assert payload["specs_dir"] == str(specs)
    assert result.exit_code == 1


@pytest.mark.parametrize("kind", ["absent", "file"])
def test_fix_over_a_specs_dir_holding_no_tree_writes_nothing_and_reports_the_same_finding(
    kind: str, tmp_path: Path
) -> None:
    """`--fix` never builds the tree it was pointed at: the file set stays put and the one
    finding is the one the plain run reports."""
    specs = tmp_path / "specs"
    if kind == "file":
        write_text(specs, "")
    before = sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*"))

    result = _run("--specs-dir", str(specs), "--fix", "--json")

    payload = json.loads(result.stdout)
    assert sorted(p.relative_to(tmp_path) for p in tmp_path.rglob("*")) == before
    assert [f["fix"] for f in payload["sections"]["specs"]["findings"]] == [state(specs)[1]]
    assert payload["fixed"] == []
    assert result.exit_code == 1
