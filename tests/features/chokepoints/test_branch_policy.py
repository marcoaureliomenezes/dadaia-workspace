"""The branch contract, read from the project gitflow: work branches ``<prefix><M.m.p>`` are
pushable, and so are the principal and integration branches (ordinary refs); every refusal and its fix line
name the CONFIGURED branches.
Every row runs under the default gitflow or a custom one (``trunk``/``next``/``work/``).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pytest

from dadaia_workspace.core.gitflow import DEFAULT, Gitflow
from dadaia_workspace.features.chokepoints import Decision, push_gate_decision
from dadaia_workspace.features.chokepoints.branch_policy import (
    check_branch_policy,
    parse_push_stdin,
)
from dadaia_workspace.infrastructure.git_objects import GitSubprocessObjectReader
from tests.fakes import gate_fixes
from tests.fakes import land_fix as _land_fix
from tests.fixtures.real_git import PushRepo
from tests.helpers.oslib import command

_A = "a" * 40
_B = "b" * 40
_ZERO = "0" * 40
_CUSTOM = Gitflow(principal="trunk", integration="next", work_prefix="work/")
Scenario = Callable[[PushRepo, Gitflow], str]


@pytest.fixture()
def repo(tmp_path: Path) -> PushRepo:
    return PushRepo(tmp_path)


def _decide(stdin: str, repo: PushRepo, flow: Gitflow) -> Decision:
    refs, malformed = parse_push_stdin(stdin)
    return push_gate_decision(
        refs, gitflow=flow, fixes=replace(gate_fixes(), work=f"{flow.work_prefix}0.6.0"), object_source=GitSubprocessObjectReader(),
        repo=repo.path, malformed_lines=malformed,
    )  # fmt: skip


def _line(local: str, remote: str | None = None, remote_sha: str = _ZERO, sha: str = _A) -> str:
    return f"refs/heads/{local} {sha} refs/heads/{remote or local} {remote_sha}"


def _fix(decision: Decision) -> str:
    return decision.message.rsplit("fix: ", 1)[1]


def _update_of(branch: str) -> Scenario:
    """A fast-forward of *branch* over a tip origin already holds: the refspec matches."""

    def run(repo: PushRepo, flow: Gitflow) -> str:
        repo.commit({"a.md": "a\n"})
        old = repo.publish(getattr(flow, branch))
        return _line(getattr(flow, branch), remote_sha=old, sha=repo.commit({"b.md": "b\n"}))

    return run


def _create_of(branch: str) -> Scenario:
    """A role branch created at a new commit, the other role already on origin."""

    def run(repo: PushRepo, flow: Gitflow) -> str:
        repo.commit({"a.md": "a\n"})
        repo.publish(flow.integration if branch == "principal" else flow.principal)
        return _line(getattr(flow, branch), sha=repo.commit({"b.md": "b\n"}))

    return run


def _feature_to_published_integration(repo: PushRepo, flow: Gitflow) -> str:
    repo.commit({"a.md": "a\n"})
    repo.publish("trunk")
    return _line("work/0.0.1", "next")


def _commit_then(line: Callable[[str, Gitflow], str]) -> Scenario:
    return lambda repo, flow: line(repo.commit({"a.md": "a\n"}), flow)


_D, _C = DEFAULT, _CUSTOM


# fmt: off
@pytest.mark.parametrize(("flow", "scenario"), [
    pytest.param(_D, _commit_then(lambda s, f: _line(f"{f.work_prefix}0.0.0", sha=s)), id="default-work-branch"),
    pytest.param(_C, _commit_then(lambda s, f: _line(f"{f.work_prefix}0.0.0", sha=s)), id="custom-work-branch"),
    pytest.param(_D, _commit_then(lambda s, f: _line(f.principal, sha=s)), id="default-R13-empty-origin-admits-principal"),
    pytest.param(_C, _commit_then(lambda s, f: _line(f.principal, sha=s)), id="custom-R13-empty-origin-admits-principal"),
    pytest.param(_D, _update_of("integration"), id="default-integration-update-matching-refspec"),
    pytest.param(_D, _create_of("integration"), id="default-integration-create-carrying-a-commit"),
    pytest.param(_D, _update_of("principal"), id="default-principal-update-matching-refspec"),
    pytest.param(_D, _create_of("principal"), id="default-principal-create-carrying-a-commit"),
    pytest.param(_C, _update_of("integration"), id="custom-integration-update-matching-refspec"),
    pytest.param(_C, _create_of("integration"), id="custom-integration-create-carrying-a-commit"),
    pytest.param(_C, _update_of("principal"), id="custom-principal-update-matching-refspec"),
    pytest.param(_C, _create_of("principal"), id="custom-principal-create-carrying-a-commit"),
    pytest.param(_D, _commit_then(lambda s, f: f"refs/heads/wt/x {s} refs/tags/archive/wt/x {_ZERO}"), id="tag-carve-out-keys-on-the-remote-ref"),
    pytest.param(_D, lambda repo, flow: "", id="finding-1-empty-stdin-has-nothing-to-gate"),
])
# fmt: on
def test_the_gate_allows(repo: PushRepo, flow: Gitflow, scenario: Scenario) -> None:
    decision = _decide(scenario(repo, flow), repo, flow)
    assert decision.allowed, decision.message



# fmt: off
@pytest.mark.parametrize(("flow", "scenario", "named", "fix"), [
    pytest.param(_D, lambda r, f: f"refs/tags/v1 {_A} refs/heads/{f.principal} {_B}", "is outside the gitflow", _land_fix, id="a-local-tag-aimed-at-the-principal-is-outside-the-gitflow"),
    pytest.param(_D, _commit_then(lambda s, f: _line("topic", f.principal, remote_sha=_B, sha=s)), "refspec aims 'refs/heads/topic' at remote 'refs/heads/{principal}'", ["git", "-C", "/repo", "branch", "-m", "topic", "{principal}"], id="default-mismatched-refspec-at-the-principal"),
    pytest.param(_C, _commit_then(lambda s, f: _line("topic", f.integration, remote_sha=_B, sha=s)), "refspec aims 'refs/heads/topic' at remote 'refs/heads/{integration}'", ["git", "-C", "/repo", "branch", "-m", "topic", "{integration}"], id="custom-mismatched-refspec-at-the-integration"),
    pytest.param(_C, lambda r, f: _line("work/0.0.1", "work/0.0.2"), "refs/heads/work/0.0.2",
                 ["git", "-C", "/repo", "branch", "-m", "work/0.0.1", "work/0.0.2"], id="finding-2-work-branch-to-a-foreign-remote-ref"),
    pytest.param(_C, _feature_to_published_integration, "", None, id="finding-2-work-branch-to-the-integration-ref"),
    pytest.param(_C, lambda r, f: f"HEAD {_A} refs/heads/work/0.0.1 {_ZERO}", "", _land_fix, id="finding-6-detached-head-is-landed-through-a-tree"),
    pytest.param(_D, lambda r, f: f"refs/notes/x {_A} refs/notes/x {_ZERO}", "is outside the gitflow", _land_fix, id="a-ref-that-is-no-branch-head-is-outside-the-gitflow"),
    pytest.param(_D, lambda r, f: "this line has three fields", "", None, id="finding-1-malformed-stdin-fails-closed"),
])
# fmt: on
def test_the_gate_refuses_with_the_configured_fix(
    repo: PushRepo, flow: Gitflow, scenario: Scenario, named: str, fix: list[str] | str | Callable[..., str] | None,
    sentence: Callable[..., str],
) -> None:
    """Each refusal names the configured branches; its fix is one command (no `&&`: PowerShell 5.1 has none) or one Agent action."""
    names = {"principal": flow.principal, "integration": flow.integration, "prefix": flow.work_prefix}
    decision = _decide(scenario(repo, flow), repo, flow)
    assert not decision.allowed
    assert named.format(**names) in decision.message
    if callable(fix):
        assert _fix(decision) == fix(sentence)
    elif isinstance(fix, str):
        assert _fix(decision) == fix.format(**names)
    else:
        assert fix is None or _fix(decision) == command(*[part.format(**names) for part in fix])


# fmt: off
@pytest.mark.parametrize(("flow", "branch"), [
    *[pytest.param(f, n, id=f"{i}-{n}") for f, i in ((_D, "default"), (_C, "custom"))
      for n in ("bugfix/x", "hotfix/0.6.1", f"{f.work_prefix}v0.0.0", f"{f.work_prefix}0.6")],
    *[pytest.param(_D, n, id=f"default-no-role-{n}") for n in ("feature/0.6.0-rc1", "Main", "developp", "release/0.6.0", "chore/cleanup")],
    pytest.param(_C, "feature/0.0.0", id="custom-default-work-name-is-ordinary"),
    pytest.param(_C, "main", id="custom-default-principal-name-is-ordinary"),
])
# fmt: on
def test_a_branch_outside_the_gitflow_is_refused_naming_the_work_branch(
    repo: PushRepo, flow: Gitflow, branch: str, sentence: Callable[..., str]
) -> None:
    """A name that is not exactly the principal, the integration or prefix + M.m.p has no role.

    The fix is the Agent action that lands the work through a tree.
    """
    decision = _decide(_line(branch), repo, flow)
    assert not decision.allowed
    assert "outside the gitflow" in decision.message
    assert all(word in decision.message for word in (branch, flow.principal, flow.integration, flow.work_prefix))
    assert "dd-gitflow-default" in decision.message and "only a work branch" not in decision.message
    assert "worktree merge" in decision.message and f"merge {_A}" not in decision.message
    assert _fix(decision) == _land_fix(sentence)


def test_an_outside_ref_is_routed_through_a_tree_whatever_the_live_work_branch(sentence: Callable[..., str]) -> None:
    """With a live work branch the route stays `worktree merge`: the pushable set is the §2a
    contract, never a raw merge of the refused commit into the work branch."""
    refs = parse_push_stdin(_line("topic"))[0]
    decision = check_branch_policy(refs, _CUSTOM, replace(gate_fixes(), work="work/1.2.3"))
    assert decision is not None and "'work/1.2.3'" in decision.message
    assert "dd-gitflow-default" in decision.message and "worktree merge" in decision.message
    assert f"merge {_A}" not in decision.message
    assert _fix(decision) == _land_fix(sentence)


def test_a_task_branch_is_routed_to_its_parent_by_worktree_merge(sentence: Callable[..., str]) -> None:
    """A `wt/` task branch is not pushable: its route is `worktree merge` into its parent, never a raw merge."""
    ref = "wt/0.5.0/rc-1/job-1/wt-task-001"
    decision = check_branch_policy(parse_push_stdin(_line(ref))[0], _CUSTOM, replace(gate_fixes(), work="work/1.2.3"))
    assert decision is not None and not decision.allowed
    assert "worktree merge" in decision.message and "dd-gitflow-default" in decision.message
    assert "only a work branch" not in decision.message and f"merge {_A}" not in decision.message
    assert _fix(decision) == _land_fix(sentence)


@pytest.mark.parametrize(
    ("branch", "allowed"),
    [
        pytest.param("wt/0.5.0-rc9/job2", False, id="old-job-grammar-refused"),
        pytest.param("wt/0.5.0/rc-9/job-2/wt-main", True, id="new-main-pushable"),
        pytest.param("wt/0.5.0/rc-9/wt-rc", True, id="new-rc-pushable"),
        pytest.param("wt/0.5.0/rc-9/job-2/wt-task-001", False, id="new-task-local"),
        pytest.param("wt/backlog/an-idea", False, id="old-backlog-grammar-refused"),
        pytest.param("wt/0.5.0/wt-backlog-an-idea", True, id="new-backlog-pushable"),
        ("wt/0.5.0-rc9/define", False),
        ("wt/maintenance", False),
        ("wt/0.5.0-rc9/job2--T-1", False),
        ("wt/0.5.0a-impl", False),
    ],
)
def test_only_a_wt_leaf_of_rc_main_or_backlog_is_pushable(branch: str, allowed: bool) -> None:
    """Pre-push accepts the `wt/` rc, main and backlog leaves of the hierarchy, no other `wt/` branch."""
    refs, _ = parse_push_stdin(_line(branch))
    decision = check_branch_policy(refs, DEFAULT, replace(gate_fixes(), work="feature/0.5.0"))
    assert (decision is None) is allowed
