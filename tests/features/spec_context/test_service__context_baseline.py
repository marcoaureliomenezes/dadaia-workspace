"""`context
baseline` adopts what origin holds, publishes the local principal as it is on an empty
origin, never rewrites or deletes a branch, and every refusal leaves the repo and the
remote unchanged with the fix for its own cause.

Real git over ``file://`` bare remotes (MEDIUM): the contract is git's own branch/tag state.
"""

from __future__ import annotations

import shutil
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from typer.testing import CliRunner

from dadaia_workspace.cli.main import app
from dadaia_workspace.container import scan_publish_candidates
from dadaia_workspace.core import workspace_layout
from dadaia_workspace.core.exceptions import ContextStateError, GitSyncError
from dadaia_workspace.core.models.spec_context import ContextState, SpecContextProject
from dadaia_workspace.features.spec_context.service import (
    DeadSecretFoundError,
    SpecContextService,
)
from dadaia_workspace.infrastructure.git_subprocess import GitSubprocessClient
from tests.conftest import GIT_QUIET_INCLUDE
from tests.fixtures.stores import context_store
from tests.helpers.oslib import (
    cli_argv,
    command,
    inline,
    make_executable,
    read_text,
    run,
    venv_dir,
    write_text,
)
from tests.helpers.oslib import run as os_run
from tests.helpers.privacy_fixtures import aws_key_shape

_WORK = "feature/0.1.0"
_CONSTITUTION = (
    "---\nspecs_pattern_version: 6\n"
    "gitflow: {principal: main, integration: develop, work: feature/}\n---\n# c\n"
)


def _git(cwd: Path, *args: str) -> str:
    return run(["git", *args], cwd=cwd, check=True).stdout.strip()


def _identity(repo: Path) -> None:
    _git(repo, "config", "user.name", "T")
    _git(repo, "config", "user.email", "t@example.invalid")


@pytest.fixture(autouse=True)
def _no_global_git(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    write_text(tmp_path / "gitconfig", GIT_QUIET_INCLUDE)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")


def _seed(bare: Path, work: Path, *branches: str, tag: str = "") -> None:
    """A remote whose *branches* carry one README commit (each later one a child)."""
    _git(work.parent, "init", "-q", "-b", branches[0], str(work))
    _identity(work)
    for n, branch in enumerate(branches):
        if n:
            _git(work, "checkout", "-q", "-b", branch)
        write_text(work / "README.md", f"r{n}\n")
        _git(work, "add", "README.md")
        _git(work, "commit", "-qm", f"c{n}")
    if tag:
        _git(work, "tag", tag, branches[0])
    _git(work, "push", "-q", "--tags", bare.as_uri(), *branches)


@pytest.fixture
def env(tmp_path: Path) -> tuple[SpecContextService, Path, Path]:
    root = tmp_path / "w s"
    (root / "repos").mkdir(parents=True)
    bare = tmp_path / "proj.git"
    _git(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    store = context_store(root / ".dadaia" / "states")
    store.save(SpecContextProject("proj", ContextState.ALIVE, "proj", bare.as_uri(), "2026-01-01"))
    svc = SpecContextService(
        store, GitSubprocessClient(), root, lambda _repo: None, scan_publish_candidates
    )  # type: ignore[arg-type]
    return svc, root / "repos" / "proj", bare


def _clone_onboarded(bare: Path, repo: Path, identity: bool = True) -> None:
    _git(repo.parent, "clone", "-q", bare.as_uri(), str(repo))
    if identity:
        _identity(repo)
    (repo / "specs").mkdir()
    write_text(repo / "specs" / "constitution.md", _CONSTITUTION)
    write_text(repo / "AGENTS.md", "# law\n")


def _heads(bare: Path) -> dict[str, str]:
    out = _git(bare, "for-each-ref", "--format=%(refname:lstrip=2) %(objectname)", "refs/heads")
    return dict(line.split() for line in out.splitlines())


def _published(repo: Path, bare: Path, work: str = _WORK, base: str = "develop") -> bool:
    """*work* is checked out, level with origin, holds *base*, and adds exactly the
    onboarding paths to it (the anchor merged with origin's start)."""
    heads = _heads(bare)
    files = _git(repo, "diff", "--name-only", heads[base], work).splitlines()
    return (
        {work, "main", "develop"} <= set(heads)
        and _git(repo, "rev-parse", "HEAD") == _git(repo, "rev-parse", "@{u}") == heads[work]
        and _ancestor(repo, heads[base], work)
        and sorted(files) == ["AGENTS.md", "specs/constitution.md"]
    )


def _ancestor(repo: Path, old: str, new: str) -> bool:
    done = os_run(["git", "merge-base", "--is-ancestor", old, new], cwd=repo)
    return done.returncode == 0


def _commit_file(repo: Path, rel: str, text: str = "x\n") -> None:
    (repo / rel).parent.mkdir(parents=True, exist_ok=True)
    write_text(repo / rel, text)
    _git(repo, "add", rel)
    _git(repo, "commit", "-qm", rel)


def _draft(
    principal: str, integration: str = "develop", work: str = "feature/"
) -> Callable[[Path], object]:
    text = _CONSTITUTION.replace(
        "{principal: main, integration: develop, work: feature/}",
        f"{{principal: {principal}, integration: {integration}, work: {work}}}",
    )
    return lambda repo: write_text(repo / "specs" / "constitution.md", text)


def _tree(bare: Path, ref: str) -> list[str]:
    return sorted(_git(bare, "ls-tree", "-r", "--name-only", ref).splitlines())


_ONBOARDING = ["AGENTS.md", "specs/constitution.md"]
#: (seeded origin branches, origin HEAD, tag, prepare(repo), work returned,
#:  then(repo, bare, seed_heads) -> bool)
_ADOPTIONS = [
    pytest.param((), "", "", lambda r: None, _WORK,
        lambda r, b, s: len(set(_heads(b).values())) == 1 and _tree(b, "main") == _ONBOARDING
        and _git(r, "rev-parse", "HEAD") == _git(r, "rev-parse", "@{u}"),
        id="R13-2-empty-origin-gets-the-onboarding-commit-as-the-principal"),
    pytest.param((), "", "", lambda r: _commit_file(r, "app.py"), _WORK,
        lambda r, b, s: "app.py" in _tree(b, "main") and _ancestor(r, _heads(b)["main"], _heads(b)["develop"]),
        id="C2-operator-code-on-local-main-published-as-it-is"),
    pytest.param(("main",), "", "", lambda r: None, _WORK,
        lambda r, b, s: _heads(b)["develop"] == _heads(b)["main"] == s["main"] and _published(r, b),
        id="principal-only-births-integration-at-its-tip"),
    pytest.param(("main", "develop"), "", "", lambda r: None, _WORK,
        lambda r, b, s: all(_heads(b)[x] == s[x] for x in ("main", "develop")) and _published(r, b),
        id="both-present-are-reused-work-cut-from-integration"),
    pytest.param(("main", "develop", _WORK), "", "", lambda r: None, _WORK,
        lambda r, b, s: _heads(b)[_WORK] == _git(r, "rev-parse", "HEAD") and _ancestor(r, s[_WORK], "HEAD"),
        id="R13-1-origin-work-branch-adopted-never-deleted"),
    pytest.param(("main",), "", "v0.4.7", lambda r: _commit_file(r, "specs/releases/0.5.0/_RELEASE.json", "{}"), "feature/0.5.0",
        lambda r, b, s: "feature/0.5.0" in _heads(b),
        id="sa-live-work-branch-named-three-ways#B41-1-live-release-never-a-tag"),
    pytest.param(("main", "develop"), "", "", lambda r: _git(r, "branch", _WORK, "origin/main"), _WORK,
        lambda r, b, s: _git(r, "rev-parse", "main") == s["main"] and _published(r, b),
        id="D-E3-stale-local-work-takes-the-anchor-main-never-holds-it"),
    pytest.param(("main", "develop"), "nothing", "", lambda r: None, _WORK,
        lambda r, b, s: GitSubprocessClient().published(r) and _published(r, b),
        id="R10b-unborn-clone-of-non-empty-origin-merges-onto-the-tool-root"),
    pytest.param(("master", "develop"), "master", "", _draft("master"), _WORK,
        lambda r, b, s: set(_heads(b)) == {"master", "develop", _WORK} and "specs/constitution.md" in _tree(b, _WORK),
        id="sa-principal-branch-defaults-to-main-and-cut-point-diverges#B42-4-master-principal"),
    pytest.param(("main", "develop"), "main", "", _draft("main", "develop", "release/"), "release/0.1.0",
        lambda r, b, s: set(_heads(b)) == {"main", "develop", "release/0.1.0"}
        and _ancestor(r, _heads(b)["develop"], "release/0.1.0"),
        id="H4-release-prefix-from-the-committed-draft"),
    pytest.param(("master",), "master", "", lambda r: (_draft("master")(r), _commit_file(r, "specs/constitution.md", read_text(r / "specs/constitution.md"))), _WORK,
        lambda r, b, s: "specs/constitution.md" in _tree(b, _WORK) and (r / "specs/constitution.md").is_file(),
        id="P7c-specs-committed-on-the-principal-are-published"),
    pytest.param(("main", "develop"), "", "", lambda r: _commit_file(r, "app.py"), _WORK,
        lambda r, b, s: "app.py" in _tree(b, _WORK),
        id="P8-local-principal-commits-carried-onto-work"),
    pytest.param(("main",), "", "", lambda r: write_text(r / "README.md", "operator\n"), _WORK,
        lambda r, b, s: _published(r, b) and _git(r, "status", "--porcelain") == "M README.md",
        id="h-dirty-work-outside-the-paths-rides-along-uncommitted"),
    pytest.param((), "", "", lambda r: write_text(r / "notes.md", "operator\n"), _WORK,
        lambda r, b, s: read_text(r / "notes.md") == "operator\n" and "notes.md" not in _tree(b, _WORK),
        id="unborn-clone-keeps-its-untracked-foreign-files"),
]  # fmt: skip


_CASE_IDS = dict(
    zip(
        [
            "R13-2-empty-origin-gets-the-onboarding-commit-as-the-principal",
            "C2-operator-code-on-local-main-published-as-it-is",
            "R13-1-origin-work-branch-adopted-never-deleted",
            "sa-live-work-branch-named-three-ways#B41-1-live-release-never-a-tag",
            "D-E3-stale-local-work-takes-the-anchor-main-never-holds-it",
            "R10b-unborn-clone-of-non-empty-origin-merges-onto-the-tool-root",
            "sa-principal-branch-defaults-to-main-and-cut-point-diverges#B42-4-master-principal",
            "H4-release-prefix-from-the-committed-draft",
            "P7c-specs-committed-on-the-principal-are-published",
            "P8-local-principal-commits-carried-onto-work",
            "h-dirty-work-outside-the-paths-rides-along-uncommitted",
        ],
        [
            "empty-origin-gets-the-onboarding-commit-as-the-principal",
            "operator-code-on-local-main-published-as-it-is",
            "origin-work-branch-adopted-never-deleted",
            "live-release-never-a-tag",
            "stale-local-work-takes-the-anchor-main-never-holds-it",
            "unborn-clone-of-non-empty-origin-merges-onto-the-tool-root",
            "master-principal",
            "release-prefix-from-the-committed-draft",
            "specs-committed-on-the-principal-are-published",
            "local-principal-commits-carried-onto-work",
            "dirty-work-outside-the-paths-rides-along-uncommitted",
        ],
        strict=True,
    )
)
_ADOPTIONS += [pytest.param(*c.values, id=_CASE_IDS[c.id]) for c in _ADOPTIONS if c.id in _CASE_IDS]


@pytest.mark.parametrize(("seeded", "head", "tag", "prepare", "work", "then"), _ADOPTIONS)
def test_baseline_adopts_origin_and_publishes_the_draft(
    env: tuple[SpecContextService, Path, Path],
    tmp_path: Path,
    seeded: tuple[str, ...],
    head: str,
    tag: str,
    prepare: Callable[[Path], object],
    work: str,
    then: Callable[[Path, Path, dict[str, str]], bool],
) -> None:
    """Baseline returns the work branch it published and the Then holds —
    origin's branches adopted, never rewritten; the draft published on top."""
    svc, repo, bare = env
    if seeded:
        _seed(bare, tmp_path / "seed", *seeded, tag=tag)
    if head:
        _git(bare, "symbolic-ref", "HEAD", f"refs/heads/{head}")
    seed_heads = _heads(bare)
    _clone_onboarded(bare, repo)
    prepare(repo)
    assert svc.baseline("proj") == work
    assert then(repo, bare, seed_heads), _heads(bare)


@pytest.mark.parametrize(
    ("seeded", "flow"),
    [
        ((), ("main", "develop", "feature/")),
        (("main",), ("main", "develop", "feature/")),
        ((), ("trunk", "stage", "rel/")),
    ],
    ids=["empty", "principal-only", "empty-custom-gitflow"],
)
def test_every_publish_passes_the_shipped_pre_push_gate(env, tmp_path: Path, seeded, flow) -> None:
    """The real shipped pre-push gate (this interpreter's CLI) admits the first publish and
    the integration birth at the published principal."""
    svc, repo, bare = env
    if seeded:
        _seed(bare, tmp_path / "seed", *seeded)
    _clone_onboarded(bare, repo)
    _draft(*flow)(repo)
    runner = tmp_path / ".dadaia" / ".venv" / "bin" / "dadaia"
    runner.parent.mkdir(parents=True)
    write_text(runner, f'#!/bin/sh\nexec "{sys.executable}" -m dadaia_workspace "$@"\n')
    make_executable(runner)
    hook = repo / ".git" / "hooks" / "pre-push"
    shutil.copyfile(workspace_layout.public_scripts_dir() / "pre-push-ci-gate.sh", hook)
    make_executable(hook)
    work = f"{flow[2]}0.1.0"
    assert svc.baseline("proj") == work
    assert {flow[0], flow[1], work} <= set(_heads(bare))


@pytest.mark.parametrize("seeded", [(), ("main",)], ids=["empty", "principal-only"])
def test_baseline_leaves_the_role_heads_local_at_their_origin_tips(
    env, tmp_path: Path, seeded
) -> None:
    """After baseline the integration and principal exist as local heads, each at
    the tip origin holds."""
    svc, repo, bare = env
    if seeded:
        _seed(bare, tmp_path / "seed", *seeded)
    _clone_onboarded(bare, repo)
    svc.baseline("proj")
    for role in ("main", "develop"):
        assert _git(repo, "rev-parse", f"refs/heads/{role}") == _heads(bare)[role]


def test_a_single_branch_clone_keeps_the_unpushed_commits_of_a_role_head_origin_holds(
    env, tmp_path: Path
) -> None:
    """A local integration branch origin holds is never moved, though the clone tracks
    only the principal."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _git(repo.parent, "clone", "-q", "--single-branch", "-b", "main", bare.as_uri(), str(repo))
    _identity(repo)
    _git(repo, "switch", "-q", "-c", "develop", "origin/main")
    _commit_file(repo, "mine.py")
    mine = _git(repo, "rev-parse", "develop")
    _git(repo, "switch", "-q", "main")
    (repo / "specs").mkdir()
    write_text(repo / "specs" / "constitution.md", _CONSTITUTION)
    write_text(repo / "AGENTS.md", "# law\n")
    svc.baseline("proj")
    assert _git(repo, "rev-parse", "refs/heads/develop") == mine


@pytest.mark.parametrize("seeded", [(), ("main", "develop")], ids=["empty", "adopted"])
def test_second_run_is_a_no_op(env, tmp_path: Path, seeded) -> None:
    svc, repo, bare = env
    if seeded:
        _seed(bare, tmp_path / "seed", *seeded)
    _clone_onboarded(bare, repo)
    svc.baseline("proj")
    before, head = _heads(bare), _git(repo, "rev-parse", "HEAD")
    assert svc.baseline("proj") == ""
    assert _heads(bare) == before and _git(repo, "rev-parse", "HEAD") == head


@pytest.mark.parametrize("seeded", [(), ("main", "develop")], ids=["empty", "adopted"])
def test_a_scaffold_already_committed_on_the_work_branch_is_published(
    env, tmp_path: Path, seeded, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The state `specs init` leaves (work branch cut, scaffold committed on it, checked
    out) publishes anchor-first; nothing left to commit is not an error."""
    svc, repo, bare = env
    if seeded:
        _seed(bare, tmp_path / "seed", *seeded)
    _git(repo.parent, "clone", "-q", bare.as_uri(), str(repo))
    _identity(repo)
    monkeypatch.chdir(tmp_path / "w s")
    done = CliRunner().invoke(app, ["specs", "init", "--context", "proj"])
    assert done.exit_code == 0, done.output
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == _WORK
    assert svc.baseline("proj") == _WORK
    assert {"main", "develop", _WORK} <= set(_heads(bare))
    assert _git(repo, "rev-parse", "HEAD") == _git(repo, "rev-parse", "@{u}") == _heads(bare)[_WORK]
    assert "specs/constitution.md" in _tree(bare, _WORK)


def test_an_origin_without_the_principal_refuses_and_publishes_nothing(env, tmp_path: Path) -> None:
    """Origin holds only another
    branch and the clone is unborn — nothing is guessed or pushed, no untracked operator
    file is overwritten, HEAD is on the work branch holding the anchor and the unborn
    name leaves no stray branch."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "develop")
    _clone_onboarded(bare, repo)
    write_text(repo / "README.md", "OPERATOR\n")
    before = _heads(bare)
    with pytest.raises(ContextStateError, match="'main'") as refused:
        svc.baseline("proj")
    assert _heads(bare) == before
    assert read_text(repo / "README.md") == "OPERATOR\n"
    assert _git(repo, "branch", "--show-current") == "feature/0.1.0"
    assert _git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads") == "feature/0.1.0"
    anchor = _git(repo, "rev-parse", "HEAD")
    assert anchor in str(refused.value) and "Agent action: choose the principal" in str(
        refused.value
    )


def test_several_principal_candidates_are_listed_never_guessed(env, tmp_path: Path) -> None:
    """Two candidate heads — both listed, the choice the operator's."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "trunk", "master")
    _git(bare, "symbolic-ref", "HEAD", "refs/heads/trunk")
    _clone_onboarded(bare, repo)
    with pytest.raises(ContextStateError) as refused:
        svc.baseline("proj")
    message = str(refused.value)
    words = inline(*cli_argv(venv_dir(repo.parents[1])), "specs", "init", "--context", "proj", "--principal")  # fmt: skip
    assert "master, trunk" in message and message.endswith(f"`{words}` with it")


def test_the_principal_choice_renders_the_cli_words_inline(
    env, tmp_path: Path, sentence: Callable[..., str]
) -> None:
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "trunk", "master")
    _git(bare, "symbolic-ref", "HEAD", "refs/heads/trunk")
    _clone_onboarded(bare, repo)
    with pytest.raises(ContextStateError) as refused:
        svc.baseline("proj")

    words = sentence(repo.parents[1], "specs", "init", "--context", "proj", "--principal")
    assert refused.value.fix.endswith(f"and run `{words}` with it")  # type: ignore[attr-defined]


def test_baseline_with_no_git_identity_refuses_before_any_write(
    env, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """HEAD stays on its branch and no ref moves, locally or on origin."""
    write_text(tmp_path / "gitconfig", f"{GIT_QUIET_INCLUDE}[user]\n\tuseConfigOnly = true\n")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.delenv(f"GIT_{role}_NAME", raising=False)
        monkeypatch.delenv(f"GIT_{role}_EMAIL", raising=False)
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _clone_onboarded(bare, repo, identity=False)
    state = (("symbolic-ref", "HEAD"), ("for-each-ref",))
    before, heads = [_git(repo, *a) for a in state], _heads(bare)
    with pytest.raises(ContextStateError, match="git identity unknown"):
        svc.baseline("proj")
    assert [_git(repo, *a) for a in state] == before and _heads(bare) == heads


def test_baseline_with_no_checkout_is_refused_with_the_context_alive_fix(env) -> None:
    svc, repo, _bare = env
    with pytest.raises(ContextStateError, match="no Git repository") as refused:
        svc.baseline("proj")
    fix = command(*cli_argv(venv_dir(repo.parents[1])), "context", "alive", "proj")
    assert str(refused.value).endswith(fix)


def test_a_never_onboarded_repo_is_refused_with_the_specs_init_fix(env, tmp_path: Path) -> None:
    """A constitution git would not commit (here: ignored) is
    refused before any write, so HEAD holds one after every anchor — never 'published'
    without specs."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _git(repo.parent, "clone", "-q", bare.as_uri(), str(repo))
    _identity(repo)
    before, head = _heads(bare), _git(repo, "rev-parse", "HEAD")
    write_text(repo / ".gitignore", "specs/\n")
    (repo / "specs").mkdir()
    write_text(repo / "specs" / "constitution.md", _CONSTITUTION)
    with pytest.raises(ContextStateError, match="no committable specs/constitution.md") as refused:
        svc.baseline("proj")
    fix = command(*cli_argv(venv_dir(repo.parents[1])), "specs", "init", "--context", "proj")
    assert str(refused.value).endswith(fix)
    assert _heads(bare) == before and _git(repo, "rev-parse", "HEAD") == head
    assert _git(repo, "branch", "--show-current") == "main"


def test_a_work_branch_checked_out_in_another_worktree_is_refused_and_left_untouched(
    env, tmp_path: Path
) -> None:
    """<work> is checked out in a second worktree holding staged work — git
    refuses to move it (its text), the worktree's branch, index and files stay as they
    were, and nothing reaches origin."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _clone_onboarded(bare, repo)
    _git(repo, "branch", "feature/0.1.0", "origin/main")
    wt = tmp_path / "wt"
    _git(repo, "worktree", "add", "-q", str(wt), "feature/0.1.0")
    write_text(wt / "new.py", "operator staged work\n")
    _git(wt, "add", "new.py")
    tip, before = _git(repo, "rev-parse", "feature/0.1.0"), _heads(bare)
    with pytest.raises(GitSyncError, match="refusing to fetch into branch") as refused:
        svc.baseline("proj")
    assert "context baseline proj" in str(refused.value)
    assert _git(repo, "rev-parse", "feature/0.1.0") == tip
    assert _git(wt, "status", "--porcelain") == "A  new.py"
    assert not (wt / "specs").exists()
    assert _heads(bare) == before


def test_an_existing_local_work_branch_is_the_one_published(env, tmp_path: Path) -> None:
    """The repo's one local work-prefix branch is published, whatever its version."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _clone_onboarded(bare, repo)
    _git(repo, "branch", "feature/0.3.0", "origin/main")

    assert svc.baseline("proj") == "feature/0.3.0"
    assert "feature/0.3.0" in _heads(bare) and "feature/0.1.0" not in _heads(bare)


def test_a_stale_work_draft_conflict_names_the_anchor_and_never_publishes_the_old_draft(
    env, tmp_path: Path
) -> None:
    """The stale <work> holds an older AGENTS.md — git's add/add
    conflict text names the anchor; nothing reaches origin; HEAD holds the new draft."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _clone_onboarded(bare, repo)
    _git(repo, "switch", "-q", "-c", "feature/0.1.0")
    write_text(repo / "AGENTS.md", "# old draft\n")
    _git(repo, "add", "AGENTS.md")
    _git(repo, "commit", "-qm", "old draft")
    _git(repo, "switch", "-q", "main")
    write_text(repo / "AGENTS.md", "# new draft\n")
    before = _heads(bare)
    with pytest.raises(GitSyncError, match="CONFLICT") as refused:
        svc.baseline("proj")
    anchor = _git(repo, "rev-parse", "HEAD")
    assert f"onboarding commit {anchor}" in str(refused.value)
    assert "context baseline proj" in str(refused.value)
    assert _git(repo, "show", f"{anchor}:AGENTS.md") == "# new draft"
    assert _heads(bare) == before


def test_unrelated_operator_history_keeps_gits_refusal(env, tmp_path: Path) -> None:
    """HEAD's root carries operator content — git's own refusal stands."""
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _git(repo.parent, "init", "-q", "-b", "main", str(repo))
    _identity(repo)
    _git(repo, "remote", "add", "origin", bare.as_uri())
    write_text(repo / "app.py", "x\n")
    _git(repo, "add", "app.py")
    _git(repo, "commit", "-qm", "operator root")
    (repo / "specs").mkdir()
    write_text(repo / "specs" / "constitution.md", _CONSTITUTION)
    with pytest.raises(GitSyncError, match="unrelated histories"):
        svc.baseline("proj")


def test_a_draft_origin_tracks_is_never_stashed_away(env, tmp_path: Path) -> None:
    """Origin's integration already tracks AGENTS.md — git's own text
    stands alone; the drafts are never stashed into a false 'already published'."""
    svc, repo, bare = env
    seed = tmp_path / "seed"
    _seed(bare, seed, "main")
    _git(seed, "checkout", "-q", "-b", "develop")
    write_text(seed / "AGENTS.md", "upstream agents\n")
    _git(seed, "add", "AGENTS.md")
    _git(seed, "commit", "-qm", "a")
    _git(seed, "push", "-q", bare.as_uri(), "develop")
    _clone_onboarded(bare, repo)
    with pytest.raises(GitSyncError) as refused:
        svc.baseline("proj")
    assert "stash" not in str(refused.value)
    assert _git(repo, "stash", "list") == ""
    assert (repo / "specs" / "constitution.md").is_file()


def test_a_tool_commit_never_falls_back_to_a_tool_identity(tmp_path: Path, monkeypatch) -> None:
    """One identity rule (git's own) — no hard-coded fallback author."""
    write_text(tmp_path / "gitconfig", f"{GIT_QUIET_INCLUDE}[user]\n\tuseConfigOnly = true\n")
    for var in ("NAME", "EMAIL"):
        monkeypatch.delenv(f"GIT_AUTHOR_{var}", raising=False)
        monkeypatch.delenv(f"GIT_COMMITTER_{var}", raising=False)
    repo = tmp_path / "r"
    _git(tmp_path, "init", "-q", str(repo))
    write_text(repo / "a.md", "a\n")
    client = GitSubprocessClient()
    assert client.identity_fix(repo) == f"Agent action: set git user.name in the config of {repo}"
    with pytest.raises(GitSyncError):
        client.commit_paths(repo, "c", ["a.md"])


def test_an_env_identity_publishes_without_git_config(env, monkeypatch) -> None:
    """Git's identity is
    whatever git resolves — GIT_AUTHOR_*/GIT_COMMITTER_* included — never config alone."""
    svc, repo, bare = env
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "T")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "t@example.invalid")
    _clone_onboarded(bare, repo, identity=False)
    assert svc.baseline("proj") == "feature/0.1.0"


@pytest.mark.parametrize("seeded", [(), ("main",)], ids=["unborn", "born"])
def test_a_secret_under_a_non_ascii_name_refuses_before_any_write(
    env, tmp_path: Path, seeded
) -> None:
    """The secret scan reads the same real paths git commits, and refuses
    before any write, with a fix line."""
    svc, repo, bare = env
    if seeded:
        _seed(bare, tmp_path / "seed", *seeded)
    _clone_onboarded(bare, repo)
    write_text(repo / "specs" / "memória.md", f"k={aws_key_shape()}\n")
    before, branch = _heads(bare), _git(repo, "branch", "--show-current")
    with pytest.raises(DeadSecretFoundError) as refused:
        svc.baseline("proj")
    assert "specs/memória.md" in str(refused.value) and "\nfix: " in str(refused.value)
    assert _heads(bare) == before and _git(repo, "branch", "--show-current") == branch


def test_a_second_foreign_backup_is_published_inside_specs_bkp(env, tmp_path: Path) -> None:
    """`specs init --replace-foreign` over an existing specs-bkp/ moves the tree to
    specs-bkp/<UTC>/ — inside the paths baseline publishes, so the pushed tree carries it."""
    svc, repo, bare = env
    seed = tmp_path / "seed"
    _git(tmp_path, "init", "-q", "-b", "main", str(seed))
    _identity(seed)
    for rel in ("specs/features/login.md", "specs-bkp/old.md"):
        (seed / rel).parent.mkdir(parents=True, exist_ok=True)
        write_text(seed / rel, f"{rel}\n")
    _git(seed, "add", ".")
    _git(seed, "commit", "-qm", "foreign")
    _git(seed, "push", "-q", bare.as_uri(), "main")
    _git(repo.parent, "clone", "-q", bare.as_uri(), str(repo))
    _identity(repo)
    GitSubprocessClient().move(repo, "specs", "specs-bkp/20260101T000000Z")
    (repo / "specs").mkdir()
    write_text(repo / "specs" / "constitution.md", _CONSTITUTION)
    write_text(repo / "AGENTS.md", "# law\n")
    assert svc.baseline("proj") == "feature/0.1.0"
    pushed = _git(bare, "ls-tree", "-r", "--name-only", "feature/0.1.0").splitlines()
    assert "specs-bkp/20260101T000000Z/features/login.md" in pushed
    assert "specs/features/login.md" not in pushed and "specs-bkp/old.md" in pushed


def test_specs_init_then_baseline_publishes_the_work_branch_with_the_committed_tree(
    env: tuple[SpecContextService, Path, Path], tmp_path: Path
) -> None:
    svc, repo, bare = env
    _seed(bare, tmp_path / "seed", "main", "develop")
    _git(repo.parent, "clone", "-q", bare.as_uri(), str(repo))
    _identity(repo)
    init = CliRunner().invoke(app, ["specs", "init", "--specs-dir", str(repo / "specs")])
    assert init.exit_code == 0, init.output
    committed = _git(repo, "rev-parse", "HEAD")
    (repo / "specs-bkp").mkdir()  # an empty folder git does not know

    assert svc.baseline("proj") == _WORK
    assert _heads(bare)[_WORK] == committed
    assert "specs/constitution.md" in _tree(bare, _WORK)


def test_the_publish_code_never_rewrites_forces_or_deletes() -> None:
    """No forced checkout, reset, rebase, force-push, remote delete or squash
    in the publish, the gate or the sync-failure fixes; the one forced act is
    pointing a role branch origin lacks at its tip."""
    pkg = Path(__file__).resolve().parents[3] / "dadaia_workspace"
    for rel in (
        "features/spec_context/service.py",
        "features/chokepoints/branch_policy.py",
    ):
        text = read_text(pkg / rel)
        for verb in ('"-f"', '"reset"', '"rebase"', '"--force"', '"--delete"', "--republish"):
            assert verb not in text, f"{rel} carries {verb}"
    service = read_text(pkg / "features/spec_context/service.py")
    pin = 'git("update-ref", f"refs/heads/{b}", at)'
    assert service.count('"update-ref"') == 1
    assert service.count(pin) == 1
    assert '"update-ref"' not in read_text(pkg / "features/chokepoints/branch_policy.py")
