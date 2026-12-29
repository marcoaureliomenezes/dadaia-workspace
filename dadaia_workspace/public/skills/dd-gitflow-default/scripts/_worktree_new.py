#!/usr/bin/env python3
"""`worktree.py new`: open and lock one canonical worktree by its name, on its parent's branch."""

from __future__ import annotations

import shutil
from pathlib import Path

from _git import git
from _grammar import STATE, candidate_number
from _jsonl import parse_object
from _platform import act, command, is_link, read_text
from _specs import check_release
from _worktree_git import (
    flow_for,
    locked_add,
    not_a_name,
    reattach,
    require,
    work_version,
    work_versions,
)
from _worktree_names import (
    LAUNCH,
    LEVEL_FILE,
    NAME_RE,
    Refusal,
    base_of,
    branch,
    kind_of,
    level_folders,
    tree_path,
)

_LEVELS = Path(__file__).parent / "levels"


def _refuse_symlink(root: Path, repo_name: str) -> None:
    for part in (tree_path(root, ""), tree_path(root, repo_name)):
        if is_link(part):
            raise Refusal(f"{part} is a symlink", command("rm", str(part)))


def _refuse_unready(root: Path, main: Path, version: str, rc: str) -> None:
    """A main tree opens only while its release state, on the rc's tree, passes `release.py check` and is in IMPLEMENTATION; no state reads as not."""
    rc_name = f"{version}/{rc}/wt-rc"
    rc_tree = tree_path(root, main.name, rc_name)
    state = rc_tree / "specs/releases" / version / STATE
    if not rc_tree.exists():  # removed by hand while its branch lives
        raise Refusal(f"{rc_tree} does not exist", reattach(main, rc_tree, rc_name))  # fmt: skip
    phase = None
    if state.is_file():
        check_release(rc_tree / "specs")
        phase = parse_object(read_text(state), act("agent", f"repair {state} into a JSON object")).get("phase")  # fmt: skip
    if phase != "IMPLEMENTATION":
        nxt = f"{version}/rc-{candidate_number([rc]) + 1}/wt-rc"  # a phase never goes back: past IMPLEMENTATION the way on is the next candidate's own tree
        fix = (command(*LAUNCH, "new", main.name, nxt) if phase == "CLOSURE"
               else act("agent", f"reach phase IMPLEMENTATION in {STATE} on {branch(rc_name)} at {rc_tree} (release.py phase), then open its job again"))  # fmt: skip
        raise Refusal(
            f"a job needs release {version} in phase IMPLEMENTATION on {branch(rc_name)}", fix
        )


def absent_levels(root: Path, repo_name: str, name: str) -> list[tuple[Path, str]]:
    """The level folders tree *name* needs that do not exist yet, each with its level."""
    return [(f, lv) for f, lv in level_folders(tree_path(root, repo_name), name) if not f.exists()]


def write_level_files(made: list[tuple[Path, str]]) -> None:
    """Writes each level's `AGENTS.md` into its folder, which a tree's `worktree add` created."""
    for folder, level in made:
        shutil.copyfile(_LEVELS / f"{level}.md", folder / LEVEL_FILE)


def new(root: Path, repo_name: str, name: str) -> Path:
    repo = root / "repos" / repo_name
    _refuse_symlink(root, repo_name)
    flow = flow_for(root, repo)
    match = NAME_RE.match(name)
    if match is None:
        live = work_versions(repo, flow)
        raise not_a_name(name, live[0] if len(live) == 1 else "")
    version = work_version(repo, flow)
    if match["v"] != version:
        raise not_a_name(name, version)
    if match["bug"]:
        change = f"{version}/wt-change-{match['bug']}"
        raise Refusal("new opens no hotfix tree: a fix takes a change tree",
                      command(*LAUNCH, "new", repo.name, change))  # fmt: skip
    if match["task"]:
        rc_name = f"{version}/{match['rc']}/wt-rc"
        rc_tree = tree_path(root, repo_name, rc_name)
        raise Refusal("new opens no task tree: a task is a commit",
                      act("agent", f"commit the task in {rc_tree}, or in its job's wt-main when the PLAN marks that job parallel")
                      if rc_tree.exists() else command(*LAUNCH, "new", repo.name, rc_name))  # fmt: skip
    start = base_of(name, flow["work"]) or ""
    if not git(repo, "branch", "--list", start).strip():  # a tree is cut from its parent's branch
        raise Refusal(f"no {start} branch", command(*LAUNCH, "new", repo.name, start.removeprefix("wt/")))  # fmt: skip
    if kind_of(name) == "main":
        _refuse_unready(root, root / "repos" / flow["main"], version, match["rc"])
    tree = tree_path(root, repo_name, name)
    require(repo, tree, name, "absent")  # a branch, a folder or a paused bundle holds the name
    made = absent_levels(root, repo_name, name)
    git(repo, *locked_add(name, "-q", "-b", branch(name)), str(tree), start)
    write_level_files(made)
    return tree
