"""``dadaia ci install-hook``: where the pre-push gate lands, and what its exit code says."""

from __future__ import annotations

import hashlib
from pathlib import Path

from typer.testing import CliRunner

from dadaia_workspace.cli.commands import ci
from dadaia_workspace.cli.main import app
from dadaia_workspace.core.platform import quote
from tests.helpers.oslib import read_text, write_text
from tests.helpers.oslib import run as os_run

_runner = CliRunner()


def test_install_hook_writes_and_refuses_overwrite_without_force(
    monkeypatch, tmp_path: Path
) -> None:
    """Under core.hooksPath the gate lands
    where git runs hooks; a hook already there is refused non-zero with a fix: line."""
    os_run(["git", "init", "-q", str(tmp_path)], check=True)
    os_run(["git", "-C", str(tmp_path), "config", "core.hooksPath", ".husky"], check=True)
    monkeypatch.setattr(ci, "_repo_root", lambda: tmp_path)

    result = _runner.invoke(app, ["ci", "install-hook"])
    assert result.exit_code == 0

    assert not (tmp_path / ".git" / "hooks" / "pre-push").exists()
    pre_push = tmp_path / ".husky" / "pre-push"
    assert pre_push.exists()
    pre_push_text = read_text(pre_push)
    assert "ci push-gate-check" in pre_push_text

    # a current gate is no refusal; the operator's own hook there is.
    assert _runner.invoke(app, ["ci", "install-hook"]).exit_code == 0
    write_text(pre_push, "#!/bin/sh\necho mine\n")
    refused = _runner.invoke(app, ["ci", "install-hook"])
    assert refused.exit_code == 1
    assert f"ci install-hook --force --repo {quote(str(tmp_path))}" in refused.output
    assert "fix: " in refused.output
    # --force overwrites it.
    assert _runner.invoke(app, ["ci", "install-hook", "--force"]).exit_code == 0


def test_install_hook_removes_the_retired_ref_gate_without_force(
    monkeypatch, tmp_path: Path
) -> None:
    shipped = b"#!/bin/sh\n# the ref gate the library shipped\n"
    monkeypatch.setattr(
        "dadaia_workspace.core.template_history.load_shipped_hashes",
        lambda _d: {"scripts/reference-transaction.sh": {hashlib.sha256(shipped).hexdigest()}},
    )
    os_run(["git", "init", "-q", str(tmp_path)], check=True)
    assert _runner.invoke(app, ["ci", "install-hook", "--repo", str(tmp_path)]).exit_code == 0
    hook = tmp_path / ".git" / "hooks" / "reference-transaction"
    hook.write_bytes(shipped)

    for _ in range(2):
        done = _runner.invoke(app, ["ci", "install-hook", "--repo", str(tmp_path)])
        assert done.exit_code == 0, done.output
    assert not hook.exists()
