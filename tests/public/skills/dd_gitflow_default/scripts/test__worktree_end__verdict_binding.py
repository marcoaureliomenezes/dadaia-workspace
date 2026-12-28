"""A job merge lands only a verdict that names a sha of the job's range in `reviewed_sha` and
carries the `diff_sha256` of the diff the merge lands, on a tree with no uncommitted change; a
hand form, a missing or other hash, a sha outside the job's range, a stale sha and a same-patch
rebase over other blobs each refuse. `worktree.py hash` prints the binding or refuses a bad
sha or path; a plain name is refused by `new`.
Size: MEDIUM (real git, tmp workspace, a stub CLI).
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from tests.helpers.oslib import write_text
from tests.helpers.worktree_ws import (
    NEW_JOB,
    RELAUNCH,
    approve,
    commit,
    diff_hash,
    fixes,
    git,
    land,
    make_workspace,
    open_tree,
    record_session,
    run,
)

RC = "0.5.0/rc-1/wt-rc"
RC_TREE = f"worktrees/r/{RC}"
TREE = f"worktrees/r/{NEW_JOB}"


@pytest.fixture
def root(tmp_path: Path) -> Path:
    (tmp_path := tmp_path / "my ws").mkdir()
    make_workspace(tmp_path)
    git(tmp_path / "repos/r", "checkout", "-q", "feature/0.5.0")
    open_tree(tmp_path, RC)
    assert open_tree(tmp_path, NEW_JOB).is_dir()
    return tmp_path


def _hand(root: Path, scope_sha: str, **fields: str) -> None:
    """A valid APPROVED a hand wrote: `scope` names *scope_sha*, *fields* ride beside it."""
    handoff = (
        root / ".dadaia/states/verdicts/c/2026-10-02T100000Z-dd-code-reviewer-hand.handoff.json"
    )
    handoff.parent.mkdir(parents=True, exist_ok=True)
    write_text(
        handoff,
        json.dumps(
            {
                "schema_version": "1.2",
                "agent": "dd-code-reviewer",
                "verdict": "APPROVED",
                "scope": f"wt/{NEW_JOB}@{scope_sha}",
                "produced_at": "2026-10-02T10:00:00Z",
                **fields,
            }
        ),
    )


def _refusal(root: Path, result: subprocess.CompletedProcess[str], head: str) -> None:
    """The merge refused with exactly the one dispatch `fix:` line naming *head*, and nothing landed."""
    dispatch = (f"fix: Agent action: dispatch dd-code-reviewer on {root / TREE} at HEAD {head};"
                " its verdict.py run writes the verdict")  # fmt: skip
    assert result.returncode == 1 and fixes(result) == [dispatch], result.stderr
    assert git(root / "repos/r", "rev-parse", f"wt/{RC}").strip() != head


def test_a_valid_verdict_placed_by_hand_in_the_handoff_zone_is_no_verdict(root: Path) -> None:
    head = land(root, "src/a.py")
    made = approve(root, head)
    (zone := root / ".dadaia/handoff/c").mkdir(parents=True, exist_ok=True)
    made.rename(zone / made.name)
    _refusal(root, run(root, "merge", TREE), head)


@pytest.mark.parametrize("fields", ["hand", "no-hash", "other-range", "outside"])
def test_a_verdict_that_does_not_bind_the_diff_it_lands_refuses(root: Path, fields: str) -> None:
    first = land(root, "src/a.py")
    head = land(root, "src/b.py")
    body = {
        "hand": {},
        "no-hash": {"reviewed_sha": head},
        "other-range": {"reviewed_sha": head, "diff_sha256": diff_hash(root, first, NEW_JOB)},
        "outside": {  # scope names HEAD; the bound sha is the work branch tip, outside the job's range
            "reviewed_sha": git(root / "repos/r", "rev-parse", "feature/0.5.0").strip(),
            "diff_sha256": diff_hash(root, head, NEW_JOB),
        },
    }[fields]
    _hand(root, head, **body)
    _refusal(root, run(root, "merge", TREE), head)


def test_hash_prints_the_binding_a_verdict_carries(root: Path) -> None:
    head = land(root, "src/a.py")
    printed = run(root, "hash", TREE, "--sha", head)
    assert printed.returncode == 0, printed.stderr
    out = json.loads(printed.stdout)
    assert {k: out.get(k) for k in ("scope", "reviewed_sha", "diff_sha256")} == {
        "scope": f"wt/{NEW_JOB}@{head}",
        "reviewed_sha": head,
        "diff_sha256": diff_hash(root, head, NEW_JOB),
    }


def test_hash_refuses_an_unknown_sha_and_a_path_that_is_not_our_worktree(root: Path) -> None:
    head = land(root, "src/a.py")
    unknown = run(root, "hash", TREE, "--sha", "0" * 40)
    assert unknown.returncode == 1 and "0" * 40 in unknown.stderr
    stray = run(root, "hash", "repos/r", "--sha", head)
    assert stray.returncode == 1 and stray.stderr == run(root, "merge", "repos/r").stderr != ""


def test_a_stale_sha_named_by_a_verdict_refuses_for_review(root: Path) -> None:
    old = land(root, "src/a.py")
    head = land(root, "src/b.py")
    approve(root, old, name=NEW_JOB)  # bound, but to the sha a later commit left behind
    _refusal(root, run(root, "merge", TREE), head)


def test_a_same_patch_rebase_over_other_blobs_refuses_with_the_dispatch_line(root: Path) -> None:
    rc, tree = root / "worktrees/r" / RC, root / TREE
    text = "".join(f"l{i}\n" for i in range(30))
    commit(rc, "src/a.py", text)
    git(tree, "rebase", "-q", f"wt/{RC}")
    approve(root, commit(tree, "src/a.py", text.replace("l0\n", "top\n", 1)), name=NEW_JOB)
    commit(rc, "src/a.py", text.replace("l29\n", "bottom\n", 1))  # the rc branch moved, same file
    git(tree, "rebase", "-q", f"wt/{RC}")  # the same patch, other blobs
    head = git(tree, "rev-parse", "HEAD").strip()  # read before the merge removes the tree
    _refusal(root, run(root, "merge", TREE), head)


def test_a_sync_that_changes_the_patch_context_refuses_with_a_dispatch_the_approval_clears(
    root: Path,
) -> None:
    rc, tree = root / "worktrees/r" / RC, root / TREE
    text = "".join(f"l{i}\n" for i in range(30))
    commit(rc, "src/a.py", text)
    assert run(root, "sync", TREE).returncode == 0
    approve(root, commit(tree, "src/a.py", text.replace("l0\n", "top\n", 1)), name=NEW_JOB)
    commit(rc, "src/a.py", text.replace("l3\n", "moved\n", 1))  # inside the tree hunk's context
    assert run(root, "sync", TREE).returncode == 0
    head = git(tree, "rev-parse", "HEAD").strip()  # read before the merge removes the tree
    _refusal(root, run(root, "merge", TREE), head)
    approve(root, head, name=NEW_JOB, at="T11:00:00Z")
    landed = run(root, "merge", TREE)
    assert landed.returncode == 0, landed.stderr
    assert git(root / "repos/r", "rev-parse", f"wt/{RC}").strip() == head


def test_a_head_that_holds_a_merge_commit_lands_on_its_own_verdict(root: Path) -> None:
    land(root, "src/a.py")
    commit(root / RC_TREE, "src/z.py")
    git(root / TREE, "merge", "-q", "--no-edit", f"wt/{RC}")
    head = git(root / TREE, "rev-parse", "HEAD").strip()
    bound = json.loads(run(root, "hash", TREE, "--sha", head).stdout)["diff_sha256"]
    _hand(root, head, reviewed_sha=head, diff_sha256=bound)
    landed = run(root, "merge", TREE)
    assert landed.returncode == 0, landed.stderr
    assert git(root / "repos/r", "rev-parse", f"wt/{RC}").strip() == head


def test_a_commit_that_changes_the_diff_after_the_review_refuses(root: Path) -> None:
    approve(root, land(root, "src/a.py"), name=NEW_JOB)
    head = commit(root / TREE, "src/b.py")
    _refusal(root, run(root, "merge", TREE), head)


def test_a_matching_verdict_tied_with_a_forged_one_refuses(root: Path) -> None:
    first = land(root, "src/a.py")
    head = land(root, "src/b.py")
    approve(root, head, name=NEW_JOB)
    _hand(root, head, reviewed_sha=head, diff_sha256=diff_hash(root, first, NEW_JOB))  # same moment
    _refusal(root, run(root, "merge", TREE), head)


@pytest.mark.parametrize("session", [None, "recorded-sess"], ids=["no-session", "recorded-session"])
def test_a_bound_approval_of_head_lands(root: Path, session: str | None) -> None:
    head = land(root, "src/a.py")
    approve(root, head, name=NEW_JOB)
    if session:
        record_session(root, session)
    landed = run(root, "merge", TREE, session=session)
    assert landed.returncode == 0, landed.stderr
    assert git(root / "repos/r", "rev-parse", f"wt/{RC}").strip() == head


def test_a_session_no_workspace_hook_governs_cannot_merge_on_a_valid_verdict(root: Path) -> None:
    head = land(root, "src/a.py")
    approve(root, head, name=NEW_JOB)

    refused = run(root, "merge", TREE, session="unrecorded-sess")

    assert refused.returncode == 1 and fixes(refused) == [RELAUNCH], refused.stderr
    assert git(root / "repos/r", "rev-parse", f"wt/{RC}").strip() != head


def test_a_session_no_workspace_hook_governs_is_refused_before_the_verdict_check(
    root: Path,
) -> None:
    head = land(root, "src/a.py")  # no verdict exists: the dispatch line must not be the answer

    refused = run(root, "merge", TREE, session="unrecorded-sess")

    assert refused.returncode == 1 and fixes(refused) == [RELAUNCH], refused.stderr
    assert git(root / "repos/r", "rev-parse", f"wt/{RC}").strip() != head


def test_a_bound_approval_does_not_land_a_tree_with_uncommitted_changes(root: Path) -> None:
    head = land(root, "src/a.py")
    approve(root, head, name=NEW_JOB)
    write_text(root / TREE / "wip.txt", "x")

    refused = run(root, "merge", TREE)

    assert refused.returncode == 1 and f"{root / TREE} has uncommitted changes" in refused.stderr
    [fix] = fixes(refused)
    assert fix.startswith("fix: Agent action: stage the paths `") and "work in progress" in fix
    assert "clean" not in fix and "restore" not in fix
    assert git(root / "repos/r", "rev-parse", f"wt/{RC}").strip() != head


def test_a_plain_name_is_refused_as_not_a_worktree_name(root: Path) -> None:
    repo = root / "repos/r"
    base = git(repo, "rev-parse", "HEAD").strip()

    refused = run(root, "new", "r", "maintenance")

    assert refused.returncode == 1
    assert "[error] not a worktree name" in refused.stderr
    assert not (root / "worktrees/r/maintenance").exists()
    assert git(repo, "rev-parse", "feature/0.5.0").strip() == base


def _printed(root: Path, head: str) -> str:
    printed = run(root, "hash", TREE, "--sha", head)
    assert printed.returncode == 0, printed.stderr
    return json.loads(printed.stdout)["diff_sha256"]


def test_a_rename_commit_binds_as_the_oracle_binds_it(root: Path) -> None:
    tree = root / TREE
    commit(tree, "src/a.py", "".join(f"l{i}\n" for i in range(30)))
    git(tree, "mv", "src/a.py", "src/b.py")
    git(tree, "commit", "-q", "-m", "rename")
    head = git(tree, "rev-parse", "HEAD").strip()

    assert _printed(root, head) == diff_hash(root, head, NEW_JOB)


@pytest.mark.parametrize(
    "key, value",
    [
        ("diff.noprefix", "true"),
        ("diff.renames", "false"),
        ("diff.context", "1"),
        ("core.quotePath", "false"),
        ("i18n.logOutputEncoding", "ISO-8859-1"),
    ],
)
def test_the_binding_does_not_read_the_diff_config(root: Path, key: str, value: str) -> None:
    tree = root / TREE
    commit(tree, "src/a.py", "".join(f"l{i}\n" for i in range(30)))
    git(tree, "mv", "src/a.py", "src/b.py")
    write_text(tree / "src/b.py", "".join(f"l{i}\n" for i in range(30)).replace("l15", "m15"))
    git(tree, "commit", "-qam", "rename and edit")
    write_text(tree / "src/é.py", "x = 1\n")
    git(tree, "add", "src/é.py")
    git(tree, "commit", "-qm", "é: non-ASCII path and message")
    head = git(tree, "rev-parse", "HEAD").strip()
    before = _printed(root, head)

    git(tree, "config", key, value)

    assert _printed(root, head) == before == diff_hash(root, head, NEW_JOB)
