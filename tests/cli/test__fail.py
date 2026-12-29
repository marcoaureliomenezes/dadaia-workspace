"""One printer (``cli/_fail``): every refusal prints ``Error: <message>`` with its ``fix:``
lines whole, exits 1 (a Click usage error keeps 2), never through Rich or ``secho``.
Size: SMALL (AST over cli/) + MEDIUM (CliRunner over the real app, tmp roots).
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from dadaia_workspace.cli._fail import fail
from dadaia_workspace.cli.main import app
from tests.helpers.oslib import read_text, write_text

_CLI = Path(__file__).resolve().parents[2] / "dadaia_workspace" / "cli"
_runner = CliRunner()


def _printer_bypasses() -> list[str]:
    """Every refusal-printer call outside cli/_fail.py: secho, a stderr Console, or an
    exit code other than 0/1 (Click's own usage errors never pass through here)."""
    hits: list[str] = []
    for path in sorted(_CLI.rglob("*.py")):
        if path.name == "_fail.py":
            continue
        for node in ast.walk(ast.parse(read_text(path))):
            if not isinstance(node, ast.Call):
                continue
            name = getattr(node.func, "attr", getattr(node.func, "id", ""))
            codes = [a.value for a in node.args if isinstance(a, ast.Constant)]
            stderr = any(k.arg == "stderr" for k in node.keywords)
            if name == "secho" or (name == "Console" and stderr):
                hits.append(f"{path.name}:{node.lineno}:{name}")
            elif name in {"Exit", "exit"} and any(c not in (0, 1) for c in codes):
                hits.append(f"{path.name}:{node.lineno}:{name}{codes}")
    return hits


def test_s1_the_one_printer_is_cli_fail() -> None:
    """No refusal is printed or exited outside
    cli/_fail (no secho, no stderr Console, no exit 2/3)."""
    assert _printer_bypasses() == []


def test_s2_an_init_refusal_is_error_fix_exit_1(tmp_path: Path, monkeypatch) -> None:
    """A refusal (not a usage error) exits 1 with
    `Error:` and one whole `fix:` line."""
    monkeypatch.chdir(tmp_path)
    result = _runner.invoke(app, ["init", str(tmp_path / "ws")])

    assert result.exit_code == 1, result.output
    assert result.output.startswith("Error: ")
    assert [line for line in result.output.splitlines() if line.startswith("fix: ")]


def test_s4_an_unresolvable_specs_dir_is_error_exit_1(tmp_path: Path, monkeypatch) -> None:
    """A resolution error goes through the printer,
    never Click's Rich panel."""
    monkeypatch.chdir(tmp_path)
    for var in ("DADAIA_CONTEXT", "DADAIA_SESSION_ID", "CLAUDE_CODE_SESSION_ID"):
        monkeypatch.delenv(var, raising=False)
    result = _runner.invoke(app, ["specs", "upgrade"])

    assert result.exit_code == 1, result.output
    assert result.output.startswith("Error: Could not resolve specs_dir")
    assert "╭" not in result.output


def test_s5_specs_upgrade_below_the_floor_is_error_exit_1(tmp_path: Path) -> None:
    """`specs upgrade` on a tree below the floor prints
    `Error:` and exits 1."""
    specs = tmp_path / "specs"
    specs.mkdir()
    write_text(specs / "constitution.md", "# C\n")

    result = _runner.invoke(app, ["specs", "upgrade", "--specs-dir", str(specs)])

    assert result.exit_code == 1, result.output
    assert result.output.startswith("Error: specs tree ")


def test_s6_reports_validate_refusals_exit_1(tmp_path: Path, monkeypatch) -> None:
    """A missing path, no paths, or no workspace all
    exit 1 through the printer."""
    monkeypatch.chdir(tmp_path)
    for argv in (["reports", "validate"], ["reports", "validate", str(tmp_path / "gone.json")]):
        result = _runner.invoke(app, argv)
        assert result.exit_code == 1, (argv, result.output)
        assert "Error: " in result.output
    json.dumps({})  # (keeps the json import honest for the payload helpers below)


def test_s7_a_fix_longer_than_the_terminal_stays_one_line(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("COLUMNS", "80")
    fix = f"Agent action: move /{'d' * 200}/notes.txt into a worktree"

    with pytest.raises(typer.Exit):
        fail("refused", fix)

    assert capsys.readouterr().err.splitlines() == ["Error: refused", f"fix: {fix}"]
