"""An installed
hook byte-identical to a previously shipped pre-push-ci-gate.sh is ours and is refreshed;
an operator's own hook (undecodable included) stays untouched."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest

from dadaia_workspace.core import platform, workspace_layout
from dadaia_workspace.core.exceptions import NotAGitRepositoryError
from dadaia_workspace.core.template_history import load_shipped_hashes
from dadaia_workspace.features.spec_context.service import install_git_hooks
from tests.helpers.oslib import is_executable, link, run, write_text

_SHIPPED = workspace_layout.public_scripts_dir() / "pre-push-ci-gate.sh"
_OLD = b"#!/bin/sh\n# an older shipped gate\n"


def test_the_current_hook_is_recorded_as_shipped() -> None:
    history = load_shipped_hashes(workspace_layout.public_scripts_dir().parent / "templates")
    assert (
        hashlib.sha256(_SHIPPED.read_bytes()).hexdigest() in history["scripts/pre-push-ci-gate.sh"]
    )


# fmt: off
@pytest.mark.parametrize(("installed", "refreshed"), [
    pytest.param(_OLD.replace(b"\n", b"\r\n"), True, id="previously-shipped-crlf-checkout-refreshed"),
    pytest.param(b"#!/bin/sh\necho mine\n", False, id="operator-hook-kept"),
    pytest.param(b"#!/bin/sh\necho caf\xe9\n", False, id="M3-undecodable-operator-hook-kept"),
])
# fmt: on
def test_install_refreshes_only_a_hook_we_shipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, installed: bytes, refreshed: bool
) -> None:
    monkeypatch.setattr(
        "dadaia_workspace.core.template_history.load_shipped_hashes",
        lambda _d: {"scripts/pre-push-ci-gate.sh": {hashlib.sha256(_OLD).hexdigest()}},
    )
    run(["git", "init", "-q", str(tmp_path)], check=True)
    hook = tmp_path / ".git" / "hooks" / "pre-push"
    hook.write_bytes(installed)
    assert install_git_hooks(tmp_path) == ([hook] if refreshed else [])
    assert hook.read_bytes() == (_SHIPPED.read_bytes() if refreshed else installed)


def _hook_as(repo: Path, layout: str) -> Path:
    """A repo whose pre-push hook is *layout*: absent, a directory, or a link to a directory."""
    run(["git", "init", "-q", str(repo)], check=True)
    hook = repo / ".git" / "hooks" / "pre-push"
    if layout == "directory":
        hook.mkdir()  # reading a directory raises an OSError that is no FileNotFoundError
    if layout == "link-to-a-directory":
        (repo / "elsewhere").mkdir()
        write_text(repo / "elsewhere" / "keep", "mine")
        if not link(str(repo / "elsewhere"), hook, is_dir=True):
            pytest.skip("this host cannot link")
    return hook


@pytest.mark.parametrize("layout", ["absent", "directory", "link-to-a-directory"])
@pytest.mark.parametrize("force", [True, False], ids=["force", "plain"])
def test_install_over_an_unreadable_hook_never_raises(
    tmp_path: Path, layout: str, force: bool
) -> None:
    """HOOKS-DRIFT-1 names an unreadable hook and prints `install-hook --force` as its fix: that
    command sets it aside as `pre-push.unreadable` (the link, never its target), a plain install
    leaves what it cannot read, and an absent hook is installed executable either way."""
    hook = _hook_as(tmp_path, layout)
    written = layout == "absent" or force
    assert install_git_hooks(tmp_path, force=force) == ([hook] if written else [])
    assert hook.is_file() is written
    assert hook.is_symlink() is (layout == "link-to-a-directory" and not written)
    assert (hook.is_file() and is_executable(hook)) is written
    assert (tmp_path / "elsewhere" / "keep").exists() is (layout == "link-to-a-directory")
    assert not written or hook.read_bytes() == _SHIPPED.read_bytes()
    aside = hook.with_name("pre-push.unreadable")
    assert aside.exists() is (layout != "absent" and force)


_RETIRED = b"#!/bin/sh\n# the ref gate the library shipped\n"


@pytest.mark.parametrize("force", [True, False], ids=["force", "plain"])
@pytest.mark.parametrize(
    ("installed", "kept"),
    [
        pytest.param(_RETIRED, False, id="shipped-removed"),
        pytest.param(_RETIRED.replace(b"\n", b"\r\n"), False, id="shipped-crlf-removed"),
        pytest.param(b"#!/bin/sh\necho mine\n", True, id="operator-hook-kept"),
    ],
)
def test_install_removes_only_a_retired_hook_we_shipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, installed: bytes, kept: bool, force: bool
) -> None:
    monkeypatch.setattr(
        "dadaia_workspace.core.template_history.load_shipped_hashes",
        lambda _d: {"scripts/reference-transaction.sh": {hashlib.sha256(_RETIRED).hexdigest()}},
    )
    run(["git", "init", "-q", str(tmp_path)], check=True)
    hook = tmp_path / ".git" / "hooks" / "reference-transaction"
    hook.write_bytes(installed)
    install_git_hooks(tmp_path, force=force)
    install_git_hooks(tmp_path, force=force)
    assert hook.exists() is kept
    assert not kept or hook.read_bytes() == installed


def test_the_history_still_holds_the_last_shipped_ref_gate_hook() -> None:
    history = load_shipped_hashes(workspace_layout.public_scripts_dir().parent / "templates")
    assert (
        "2b9373f7936dabe2084ece1aed01d6169606389d0bb699f4e7424a921e2f8322"
        in history["scripts/reference-transaction.sh"]
    )


@pytest.mark.medium
def test_the_non_git_refusal_quotes_a_repo_holding_a_blank(tmp_path: Path) -> None:
    repo = tmp_path / "a b"
    repo.mkdir()

    with pytest.raises(NotAGitRepositoryError) as refused:
        install_git_hooks(repo)

    assert f"or '{platform.git_inline(repo, 'init')}'" in refused.value.fix


def test_a_forced_install_sets_the_operators_hook_aside_as_disabled(tmp_path: Path) -> None:
    """One kept copy, the newest: a second `--force` over a new operator hook replaces it."""
    run(["git", "init", "-q", str(tmp_path)], check=True)
    hook = tmp_path / ".git" / "hooks" / "pre-push"
    for mine in (b"#!/bin/sh\necho mine\n", b"#!/bin/sh\necho mine too\n"):
        hook.write_bytes(mine)

        assert install_git_hooks(tmp_path, force=True) == [hook]

        assert hook.with_name("pre-push.disabled").read_bytes() == mine
        assert hook.read_bytes() == _SHIPPED.read_bytes()
