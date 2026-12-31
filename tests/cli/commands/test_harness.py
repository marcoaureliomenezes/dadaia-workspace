"""`dadaia harness add` — the verb that replaced `public install --target`.

A Claude-only workspace is scaffolded through the real `dadaia init` CLI (the
conftest autouse fixture fakes venv creation, so no real venv is built), then
`harness add codex` — run, as in a real workspace, by a CLI installed inside
`<ws>/.dadaia/.venv` — must project the `.codex/` set, register `codex` in
`.dadaia/states/harness_profile.json`, keep `public doctor` at exit 0, and be a
no-op on re-add.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

import dadaia_workspace
from dadaia_workspace.cli.main import app as cli_app
from dadaia_workspace.core import platform
from dadaia_workspace.core.cli_line import fix_line
from dadaia_workspace.features.spec_context import sweep
from dadaia_workspace.infrastructure import public_assets
from tests.helpers.oslib import link, read_text, write_text

_runner = CliRunner()


def _profile(workspace: Path) -> list[str]:
    data = json.loads(read_text(workspace / ".dadaia" / "states" / "harness_profile.json"))
    harnesses = data["harnesses"]
    assert isinstance(harnesses, list)
    return [str(h) for h in harnesses]


def _claude_only_workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    ws = _workspace(tmp_path, monkeypatch, "claude")
    assert not (ws / ".codex").exists(), "fixture must start Claude-only"
    return ws


def _workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harness: str) -> Path:
    ws = tmp_path / "ws"
    monkeypatch.setenv("KIMI_CODE_HOME", str(tmp_path / "kimi"))
    monkeypatch.chdir(tmp_path)
    result = _runner.invoke(cli_app, ["init", str(ws), "--harness", harness])
    assert result.exit_code == 0, result.output
    monkeypatch.chdir(ws)
    # The package lives under a `.venv`.
    site = ws / ".dadaia" / ".venv" / "site" / "dadaia_workspace"
    site.parent.mkdir(parents=True)
    assert link(str(Path(dadaia_workspace.__file__).parent), site, is_dir=True)
    monkeypatch.setattr(public_assets, "__file__", str(site / "infrastructure" / "x.py"))
    return ws


def test_harness_add_projects_the_set_registers_it_and_is_idempotent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`harness add codex` on a Claude-only workspace yields the
    `.codex/` set, `harness list` shows both, `public doctor` exits 0, and a second
    `add` changes nothing."""
    ws = _claude_only_workspace(tmp_path, monkeypatch)

    added = _runner.invoke(cli_app, ["harness", "add", "codex"])
    assert added.exit_code == 0, added.output

    assert (ws / ".codex" / "agents").is_dir(), ".codex/agents/ not projected by harness add"
    assert (ws / ".codex" / "hooks.json").is_file(), ".codex/hooks.json not projected"
    assert (ws / ".codex" / "config.toml").is_file(), ".codex/config.toml not projected"
    assert (ws / ".claude").is_dir(), "the pre-existing claude projection was destroyed"
    assert _profile(ws) == ["claude", "codex"]

    listed = _runner.invoke(cli_app, ["harness", "list"])
    assert listed.exit_code == 0, listed.output
    assert json.loads(_runner.invoke(cli_app, ["harness", "list", "--json"]).stdout) == {
        "harnesses": ["claude", "codex"]
    }

    doctor = _runner.invoke(cli_app, ["public", "doctor"])
    assert doctor.exit_code == 0, doctor.output

    profile_bytes = (ws / ".dadaia" / "states" / "harness_profile.json").read_bytes()
    again = _runner.invoke(cli_app, ["harness", "add", "codex"])
    assert again.exit_code == 0, again.output
    assert (ws / ".dadaia" / "states" / "harness_profile.json").read_bytes() == profile_bytes
    assert _profile(ws) == ["claude", "codex"]


@pytest.mark.parametrize(
    ("harness", "projected"),
    [
        ("cursor", ".cursor/agents/dd-sw-engineer-sr.md"),
        ("devin", None),
        ("copilot", ".github/agents/dd-sw-engineer-sr.agent.md"),
    ],
)
def test_harness_add_registers_each_newly_recorded_harness(
    harness: str, projected: str | None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`harness add cursor|devin|copilot` exits 0 and leaves `public doctor` at 0.

    `devin` projects no persona view of its own — it reads the shared authored tree —
    so the assertion for it is that the shared set is there and its own directory is
    not fabricated.
    """
    ws = _claude_only_workspace(tmp_path, monkeypatch)

    added = _runner.invoke(cli_app, ["harness", "add", harness])
    assert added.exit_code == 0, added.output
    assert _profile(ws) == ["claude", harness]

    if projected is None:
        assert (ws / ".agents" / "agents" / "dd-sw-engineer-sr.md").exists()
        assert [p.name for p in (ws / ".devin").iterdir()] == ["hooks.v1.json"], (
            "devin reads the authored persona tree natively; its directory carries the "
            "hook registration and nothing else"
        )
    else:
        assert (ws / projected).exists(), f"{projected} not projected by harness add {harness}"

    doctor = _runner.invoke(cli_app, ["public", "doctor"])
    assert doctor.exit_code == 0, doctor.output


def test_harness_add_copilot_never_touches_the_repository_workflows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`.github/` is shared with the repository's own CI: the copilot record owns
    `.github/agents/*.agent.md` plus `.github/hooks/*.json`, and nothing else under it."""
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    workflow = ws / ".github" / "workflows" / "ci.yml"
    workflow.parent.mkdir(parents=True)
    write_text(workflow, "name: ci\n")

    added = _runner.invoke(cli_app, ["harness", "add", "copilot"])
    assert added.exit_code == 0, added.output
    assert read_text(workflow) == "name: ci\n"
    assert sorted(p.name for p in (ws / ".github").iterdir()) == [
        "agents",
        "hooks",
        "workflows",
    ]
    assert sorted(p.name for p in (ws / ".github" / "hooks").iterdir()) == [
        "pre-tool-use.json",
        "session-start.json",
    ]


def test_harness_add_refuses_an_unregistered_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An unknown harness exits 2 naming the registered records; nothing is written."""
    ws = _claude_only_workspace(tmp_path, monkeypatch)

    result = _runner.invoke(cli_app, ["harness", "add", "emacs"])
    assert result.exit_code == 2, result.output
    assert _profile(ws) == ["claude"]


def _ok(*args: str) -> Result:
    result = _runner.invoke(cli_app, list(args))
    assert result.exit_code == 0, result.output
    return result


def _projected(root: Path) -> list[str]:
    """Every entry of the workspace outside its state, staging, scratch and venv."""
    skipped = (".dadaia/.venv", ".dadaia/agentic", ".dadaia/states", ".dadaia/tmp")
    return sorted(
        rel
        for path in root.rglob("*")
        if not (rel := path.relative_to(root).as_posix()).startswith(skipped)
    )


def _ledgered(workspace: Path) -> set[str]:
    data = json.loads(read_text(workspace / ".dadaia" / "states" / "install_ledger.json"))
    return {entry["relpath"] for entry in data["entries"]}


def _doctors_are_clean(workspace: Path) -> None:
    cli = platform.workspace_cli_path(workspace)  # the suite builds no real venv
    cli.parent.mkdir(parents=True, exist_ok=True)
    write_text(cli, "")
    cli.chmod(0o755)
    _ok("public", "doctor")
    _ok("doctor")


@pytest.mark.parametrize(
    ("stays", "removed"),
    [
        ("claude", "codex"),
        ("claude", "cursor"),
        ("claude", "devin"),
        ("claude", "copilot"),
        ("claude", "kimi-code"),
        ("codex", "claude"),
        ("kimi-code", "claude"),
    ],
)
def test_harness_remove_returns_the_workspace_to_what_it_was_before_the_add(
    stays: str, removed: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _workspace(tmp_path, monkeypatch, stays)
    before = _projected(ws)
    _ok("harness", "add", removed)

    result = _ok("harness", "remove", removed)

    assert f"{removed} removed" in result.stdout
    assert "[ok]" not in result.stdout and "[skip]" not in result.stdout
    assert _projected(ws) == before
    assert _profile(ws) == [stays]
    assert json.loads(_ok("harness", "list", "--json").stdout) == {"harnesses": [stays]}
    _doctors_are_clean(ws)


@pytest.mark.parametrize("reinstalled", [False, True])
def test_harness_remove_claude_takes_only_its_own_slice_out_of_settings_json(
    reinstalled: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    _ok("harness", "add", "codex")
    settings = ws / ".claude" / "settings.json"
    data = json.loads(read_text(settings))
    data["model"] = "opus"
    data["env"]["MINE"] = "1"
    data["hooks"]["PreToolUse"].append({"hooks": [{"type": "command", "command": "mine-pre"}]})
    data["hooks"]["Stop"] = [{"hooks": [{"type": "command", "command": "mine-stop"}]}]
    write_text(settings, json.dumps(data))
    if reinstalled:  # the ledger now digests the merged file, the operator's keys included
        _ok("public", "install")

    result = _ok("harness", "remove", "claude")

    assert json.loads(read_text(settings)) == {
        "env": {"MINE": "1"},
        "hooks": {
            "PreToolUse": [{"hooks": [{"type": "command", "command": "mine-pre"}]}],
            "Stop": [{"hooks": [{"type": "command", "command": "mine-stop"}]}],
        },
        "model": "opus",
    }
    assert f"[warn] {settings}" in result.stdout
    assert ".claude/ stays, it holds: settings.json" in result.stdout
    assert ".claude/settings.json" not in _ledgered(ws)
    _doctors_are_clean(ws)


def test_harness_remove_claude_keeps_an_unreadable_settings_json_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    _ok("harness", "add", "codex")
    settings = ws / ".claude" / "settings.json"
    write_text(settings, "{ not json")

    result = _ok("harness", "remove", "claude")

    assert read_text(settings) == "{ not json"
    assert f"[warn] {settings}" in result.stdout
    assert ".claude/settings.json" not in _ledgered(ws)
    _doctors_are_clean(ws)


@pytest.mark.parametrize("reinstalled", [False, True])
def test_harness_remove_claude_keeps_a_linked_settings_json_whole(
    reinstalled: bool, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    _ok("harness", "add", "codex")
    settings = ws / ".claude" / "settings.json"
    target = tmp_path / "dotfiles-settings.json"
    target.write_bytes(settings.read_bytes())
    settings.unlink()
    assert link(str(target), settings, is_dir=False)
    if reinstalled:  # the ledger now digests the link
        _ok("public", "install")
    before = target.read_bytes()

    result = _ok("harness", "remove", "claude")

    assert platform.is_link(settings)
    assert target.read_bytes() == before
    assert f"[warn] {settings} is a link, kept whole" in result.stdout
    assert ".claude/settings.json" not in _ledgered(ws)


def test_harness_remove_keeps_an_edited_projection_and_the_operators_own_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    _ok("harness", "add", "codex")
    config = ws / ".codex" / "config.toml"
    write_text(config, "# mine\n")
    write_text(ws / ".codex" / "notes.md", "mine\n")

    result = _ok("harness", "remove", "codex")

    assert read_text(config) == "# mine\n"
    assert read_text(ws / ".codex" / "notes.md") == "mine\n"
    assert sorted(p.name for p in (ws / ".codex").iterdir()) == ["config.toml", "notes.md"]
    assert [ln for ln in result.stdout.splitlines() if ln.startswith("[warn]")] == [
        f"[warn] operator-modified orphan retained: {config}"
    ]
    assert ".codex/ stays, it holds: config.toml, notes.md" in result.stdout
    assert ".codex/config.toml" not in _ledgered(ws)
    _doctors_are_clean(ws)


def test_harness_remove_says_a_folder_the_deleter_refuses_stays(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    _ok("harness", "add", "codex")
    (ws / ".codex" / "cache").mkdir()
    monkeypatch.setattr(
        sweep, "rmtree", lambda target: PermissionError(13, "Permission denied", str(target))
    )

    result = _ok("harness", "remove", "codex")

    assert (ws / ".codex").is_dir()
    assert ".codex/ stays, it could not be removed: Permission denied" in result.stdout


def test_harness_remove_kimi_code_leaves_the_users_kimi_home_and_names_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _claude_only_workspace(tmp_path, monkeypatch)
    _ok("harness", "add", "kimi-code")
    home = tmp_path / "kimi"
    before = {p: p.read_bytes() for p in home.rglob("*") if p.is_file()}
    assert home / "config.toml" in before

    result = _ok("harness", "remove", "kimi-code")

    assert {p: p.read_bytes() for p in home.rglob("*") if p.is_file()} == before
    assert f"kept: {home}" in result.stdout


def test_harness_remove_refuses_the_last_harness_and_writes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    states = ws / ".dadaia" / "states"
    before = {p: p.read_bytes() for p in states.iterdir() if p.is_file()}
    entries = _projected(ws)

    result = _runner.invoke(cli_app, ["harness", "remove", "claude"])

    assert result.exit_code == 1, result.output
    add = fix_line(ws, "harness", "add")
    again = fix_line(ws, "harness", "remove", "claude")
    assert [ln for ln in result.stderr.splitlines() if ln.startswith("fix:")] == [
        f"fix: Agent action: add the harness that stays with `{add} <name>`, then run `{again}`"
    ]
    assert {p: p.read_bytes() for p in states.iterdir() if p.is_file()} == before
    assert _projected(ws) == entries


def test_harness_remove_of_a_name_outside_the_roster_finishes_a_removal_cut_short(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    before = _projected(ws)
    _ok("harness", "add", "codex")
    profile = ws / ".dadaia" / "states" / "harness_profile.json"
    write_text(profile, json.dumps({"schema_version": "1", "harnesses": ["claude"]}, indent=2))
    cut = profile.read_bytes()

    _ok("harness", "remove", "codex")

    assert profile.read_bytes() == cut
    assert _projected(ws) == before


def test_harness_remove_refuses_an_unregistered_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)

    result = _runner.invoke(cli_app, ["harness", "remove", "emacs"])

    assert result.exit_code == 2, result.output
    assert "unknown harness 'emacs'" in result.output
    assert _profile(ws) == ["claude"]


_MINE = {"type": "command", "command": "mine"}
_PRE_TOOL_MATCHER = "Edit|Write|MultiEdit|NotebookEdit|Bash"


def _join_library_groups(settings: Path) -> None:
    """Append the operator's command inside two matcher groups the library wrote."""
    data = json.loads(read_text(settings))
    data["hooks"]["PreToolUse"][0]["hooks"].append(_MINE)
    startup = next(g for g in data["hooks"]["SessionStart"] if g["matcher"] == "startup")
    startup["hooks"].append(_MINE)
    write_text(settings, json.dumps(data))


def test_harness_remove_claude_keeps_the_operators_command_inside_a_library_group(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    _ok("harness", "add", "codex")
    settings = ws / ".claude" / "settings.json"
    _join_library_groups(settings)

    result = _ok("harness", "remove", "claude")

    assert json.loads(read_text(settings)) == {
        "hooks": {
            "PreToolUse": [{"hooks": [_MINE], "matcher": _PRE_TOOL_MATCHER}],
            "SessionStart": [{"hooks": [_MINE], "matcher": "startup"}],
        }
    }
    assert f"[warn] {settings}" in result.stdout


def test_public_install_keeps_the_operators_command_inside_a_library_group(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = _claude_only_workspace(tmp_path, monkeypatch)
    settings = ws / ".claude" / "settings.json"
    _join_library_groups(settings)

    _ok("public", "install")

    hooks = json.loads(read_text(settings))["hooks"]
    assert [g for g in hooks["PreToolUse"] if _MINE in g["hooks"]] == [
        {"hooks": [_MINE], "matcher": _PRE_TOOL_MATCHER}
    ]
    assert [g for g in hooks["SessionStart"] if _MINE in g["hooks"]] == [
        {"hooks": [_MINE], "matcher": "startup"}
    ]
    assert str(hooks).count("claude-pre-gate") == 1
    doctor = _ok("public", "doctor")
    assert "[drift]" not in doctor.output
