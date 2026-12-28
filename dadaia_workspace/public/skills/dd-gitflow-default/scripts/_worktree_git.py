#!/usr/bin/env python3
"""Read-only facts about the workspace's canonical worktrees: git (every child runs with
`GIT_*` scrubbed from its env) and the gitflow the CLI's context record carries."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import time
from functools import cache
from pathlib import Path

from _git import GitError, git as git, parse_worktrees, scrubbed_env as scrubbed_env  # isort: skip
from _grammar import SEMVER_RE, TAG_RE, sole_live
from _ledger import denylist_file
from _platform import act, command, git_inline, git_line, inline, is_link
from _platform import cli_words as cli_words
from _refusal import relay
from _specs import run_cli
from _specs import workspace_of as workspace_of
from _worktree_names import (
    LAUNCH,
    LOCK,
    NAME_RE,
    Refusal,
    base_of,
    branch,
    is_bare_level,
    kind_of,
    name_of,
    tree_path,
)

PLUMBING = ("--no-renames", "--no-ext-diff", "--no-color", "--full-index")
PINS = ("-c", "core.quotePath=true", "-c", "i18n.logOutputEncoding=UTF-8")


def locked_add(name: str, *opts: str) -> tuple[str, ...]:
    """The git words that add tree *name* with *opts*, locked: the one spelling of the lock reason."""
    return ("worktree", "add", *opts, "--lock", "--reason", f"{LOCK}{name}")


def move_aside(tree: Path, then: str = "") -> str:
    """The act that clears a folder at *tree* git does not list: it may hold work, so it moves, never
    deletes, and what holds files open in it (the usual reason a delete failed) stops first."""
    tail = f", then {then}" if then else ""
    return act("agent", f"stop what holds files open in {tree}, then move the folder {tree} out of the lane path (it may hold work){tail}")  # fmt: skip


def _git_after_clear(repo: Path, tree: Path, *argv: str) -> str:
    """The fix line running git *argv* into *tree*, a folder there moved aside first."""
    return move_aside(tree, f"run `{git_inline(repo, *argv)}`") if tree.exists() else git_line(repo, *argv)  # fmt: skip


def reattach(repo: Path, tree: Path, name: str) -> str:
    """The fix line that re-adds the removed tree *name* at *tree* on its branch, locked as `new` locks it."""
    return _git_after_clear(repo, tree, *locked_add(name, "-f", "-f"), str(tree), branch(name))


def _series(tree: Path, *rng: str) -> list[tuple[str, str]]:
    """(patch-id, full message) per commit of the log range *rng*, oldest first: the patch-id
    (whitespace-blind) is of the commit's plumbing diff, which reads no config; an empty one,
    or a merge, has "" (the tree diff still binds a binary change)."""
    logs = git(tree, *PINS, "log", "--reverse", "--no-show-signature", "--format=%H%n%B%x00", *rng)
    rows = [x.lstrip("\n").partition("\n") for x in logs.split("\0")[:-1]]
    patch = git(tree, *PINS, "diff-tree", "--stdin", "-p", "--root", *PLUMBING, input="".join(f"{c}\n" for c, _, _ in rows))  # fmt: skip
    pids = git(tree, "patch-id", "--stable", input=patch).split()
    ids = dict(zip(pids[1::2], pids[::2], strict=True))
    return [(ids.get(c, ""), msg) for c, _, msg in rows]


def diff_sha256(tree: Path, work: str, tip: str) -> str:
    """The sha256 of *tip*'s plumbing diff over its merge-base with *work* (blob ids, so the bytes a fast-forward lands) and of the (patch-id, message) series of the commits between; author and dates are not bound."""
    base = git(tree, "merge-base", work, tip).strip()
    diff = git(tree, "diff-tree", "-r", "-z", "--full-index", base, tip)
    return hashlib.sha256(json.dumps([diff, _series(tree, f"{base}..{tip}")]).encode()).hexdigest()


def base_merge(tree: Path, base: str) -> str:
    """The act step merging *base* into *tree*, with the ledger-conflict clause."""
    return f"`{git_inline(tree, 'merge', '--no-edit', base)}` (a ledger conflict is redone by the ledger's own writer, never hand-merged)"  # fmt: skip


def flatten(tree: Path, base: str) -> str:
    """The act replacing *tree*'s commits over *base* with ordinary ones, its content kept. *base*
    is merged first when the tree does not hold it, so nothing it reverted returns as the tree's. Both
    name its sha as of now: *base* may move before the act runs."""
    base = git(tree, "rev-parse", base).strip()
    held = not git(tree, "rev-list", "-n1", f"HEAD..{base}")
    merge = "" if held else f"{base_merge(tree, base)} and "
    return f"run {merge}`{git_inline(tree, 'reset', base)}`, then commit the test paths it leaves under a test( subject apart from the source paths, each commit carrying the id lines of the commits it replaces"  # fmt: skip


def authored(tree: Path, commit: str, parents: list[str]) -> list[str] | None:
    """The paths *commit*, of *parents*, itself wrote: its diff; for a merge of two only where it
    differs from git's automatic merge of them, of more from every parent. ``None`` for a merge of
    two on a git without ``--remerge-diff``."""
    how = "--remerge-diff" if len(parents) == 2 else "--cc"
    try:
        shown = git(tree, "show", "--no-show-signature", "--format=", "--no-renames", "--ignore-submodules=none", how, "--name-only", "-z", commit)  # fmt: skip
    except GitError as failure:
        if "--remerge-diff" not in failure.stderr:
            raise
        return None
    return shown.split("\0")[:-1]


def dirty(tree: Path) -> bool:
    """Whether *tree* holds an uncommitted change or an untracked file."""
    return bool(git(tree, "status", "--porcelain").strip())


def cli(root: Path, *args: str, tree: Path | None = None) -> subprocess.CompletedProcess[str]:
    """One read-only run of the workspace CLI — the owner of every package grammar. With *tree*
    the run acts on that tree alone: its cwd, every root above it fenced, so the workspace's
    denylist file is handed over by the loader's own `$DADAIA_PRIVACY_DENYLIST` input."""
    fence = (
        {"DADAIA_FENCED_ROOTS": os.pathsep.join(map(str, tree.resolve().parents))}
        | ({"DADAIA_PRIVACY_DENYLIST": str(file)} if (file := denylist_file(root)) else {})
        if tree
        else {}
    )
    return run_cli(root, *args, cwd=tree or root, env=scrubbed_env() | fence, stdin=subprocess.DEVNULL)  # fmt: skip


@cache  # ponytail: per-process, the CLI runs one verb per process; thread it through merge if a long-lived caller appears
def gitflows(root: Path) -> dict[str, dict[str, str]]:
    """Each registered repo's gitflow `{principal, integration, work, main}` (`main`: its
    context's main repo), read by the one
    reader through `context list --json`; a repo whose record has none is absent."""
    done = cli(root, "context", "list", "--json")
    fix = command(*cli_words(root, "doctor"))
    relay(done, "context list failed", fix)
    try:
        listed = json.loads(done.stdout)
    except ValueError:
        listed = None
    if not isinstance(listed, list):
        raise Refusal("context list failed", fix)
    return {
        repo: {**row["gitflow"], "main": row["main_repo"]}
        for row in listed
        if row.get("gitflow")
        for repo in (row["main_repo"], *(a["slug"] for a in row["associated_repos"]))
    }


def flow_for(root: Path, repo: Path) -> dict[str, str]:
    flow = gitflows(root).get(repo.name)
    if flow is None:
        raise Refusal(f"no context on disk owns repos/{repo.name}", command(*cli_words(root, "doctor")))  # fmt: skip
    return flow


def work_versions(repo: Path, flow: dict[str, str], ref: str = "refs/heads") -> list[str]:
    """The versions of the work-prefix branches under *ref* (`refs/heads` or `refs/remotes/origin`)."""
    head = f"{ref}/{flow['work']}"
    names = git(repo, "for-each-ref", "--format=%(refname)", f"{head}*").split()
    return [v for n in names if SEMVER_RE.match(v := n[len(head) :])]


def next_version(repo: Path, flow: dict[str, str]) -> str:
    """The version of the work branch to create when the repo has none."""
    tags = [tuple(map(int, m.groups())) for t in git(repo, "tag").split() if (m := TAG_RE.match(t))]
    major, minor, patch = max(tags, default=(0, 0, 0))
    return sole_live(repo.parent / flow["main"] / "specs") or (f"{major}.{minor}.{patch + 1}" if tags else "0.1.0")  # fmt: skip


class SeveralWork(Refusal):
    """Several local work branches; *keep* is the version the rule keeps, *text* the unlabeled act."""

    def __init__(self, message: str, text: str, keep: str) -> None:
        super().__init__(message, act("agent", text))
        self.text, self.keep = text, keep


def _switch(repo: Path, high: str) -> str:
    return f"run `{git_inline(repo, 'switch', high)}`"


def drop_argv(repo: Path, low: str, high: str) -> list[list[str]]:
    """The git argv that retire *low* once merged into *high*: upstream unset if any, then `-d`; empty when unmerged."""
    merged = git(repo, "for-each-ref", "--merged", high, "--format=x%(upstream)", f"refs/heads/{low}").strip()  # fmt: skip
    return [*([["branch", "--unset-upstream", low]] if merged != "x" else []), ["branch", "-d", low]] if merged else []  # fmt: skip


def drop_steps(repo: Path, low: str, high: str) -> list[str]:
    """The act steps that retire *low* once merged into *high*: `high` checked out (`-d` judges the checkout), then each `drop_argv`."""
    return [_switch(repo, high), *(f"run `{git_inline(repo, *a)}`" for a in argv)] if (argv := drop_argv(repo, low, high)) else []  # fmt: skip


def several_work(repo: Path, flow: dict[str, str], versions: list[str], ref: str = "refs/heads") -> tuple[str, str]:  # fmt: skip
    """The highest of several *versions* and the unlabeled act over the local branches ("" for an origin read)."""
    ordered = sorted(versions, key=lambda v: tuple(map(int, v.split("."))))
    if ref != "refs/heads":
        return ordered[-1], ""
    low, high = (f"{flow['work']}{ordered[i]}" for i in (0, -1))
    return ordered[-1], ", then ".join(drop_steps(repo, low, high) or [_switch(repo, high), f"merge {low} into {high}"])  # fmt: skip


def work_version(repo: Path, flow: dict[str, str], ref: str = "refs/heads") -> str:
    prefix = flow["work"]
    versions = work_versions(repo, flow, ref)
    if len(versions) == 1:
        return versions[0]
    if versions:
        keep, text = several_work(repo, flow, versions, ref)
        raise SeveralWork(f"{len(versions)} work branches", text, keep)
    nxt = next_version(repo, flow)
    remote = git(
        repo, "branch", "-r", "--list", f"*/{prefix}{nxt}", "--format=%(refname:short)"
    ).split()
    raise Refusal(
        f"no work branch {prefix}<M.m.p>",
        git_line(repo, "branch", f"{prefix}{nxt}", remote[0] if remote else flow["integration"]),
    )


def listed_path() -> str:
    """The act that reruns a verb on a tree path `list` prints."""
    return act("agent", f"rerun with a tree path `{inline(*LAUNCH, 'list')}` prints")


def not_a_name(name: str, live: str = "") -> Refusal:
    """The refusal of a name the grammar does not take; its fix reruns with the shape it lists."""
    shape = live or "<M.m.p>"
    return Refusal(
        f"not a worktree name: {name!r} (expected {shape}/rc-<N>/wt-rc, {shape}/rc-<N>/job-<n>/wt-main, {shape}/wt-backlog-<slug> or {shape}/wt-change-<slug>)",  # fmt: skip
        act("agent", "rerun with a name shaped as the message lists"),
    )


def _trees(repo: Path) -> list[dict[str, str]]:
    """Every linked worktree of *repo* (the main checkout excluded), from git's porcelain."""
    return parse_worktrees(git(repo, "worktree", "list", "--porcelain"))


def ours(repo: Path) -> list[dict[str, str]]:
    """Our worktrees of *repo*: a tree at `worktrees/<repo>/<name>` on its canonical
    `wt/<name>` branch, locked or not — merge's own re-attach leaves one unlocked."""
    home = tree_path(repo.parents[1], repo.name)
    return [
        {"path": t["worktree"], "name": name}
        for t in _trees(repo)
        if (name := name_of(t.get("branch", "").removeprefix("refs/heads/")))
        and Path(t["worktree"]).resolve() == (home / name).resolve()
    ]


def holder(repo: Path, ref: str) -> Path | None:
    """The path of the tree git lists on branch *ref*; none when no tree holds it."""
    return next((Path(t["worktree"]).resolve() for t in _trees(repo) if t.get("branch") == f"refs/heads/{ref}"), None)  # fmt: skip


def bundle_path(root: Path, repo: str, name: str) -> Path:
    """Where the pause bundle of tree *name* of *repo* sits: `.dadaia/dist/<repo>/<name>.bundle`."""
    return root / ".dadaia" / "dist" / repo / f"{name}.bundle"


def _foreign(repo: Path, tree: Path | str, ref: str = "", then: str = "") -> str:
    """The act that ends a linked worktree no lane owns: its work lands first, then it switches onto
    *ref* (a lane's own branch) or, with none, goes; *then* follows."""
    end = git_inline(tree, "switch", ref) if ref else git_inline(repo, "worktree", "remove", "--force", "--force", str(tree))  # fmt: skip
    return act("agent", f"land the work of {tree}, then run `{end}`" + (f", then {then}" if then else ""))  # fmt: skip


def state(repo: Path, tree: Path, name: str, ok: tuple[str, ...] = ()) -> tuple[str, Refusal]:
    """The one state of lane path *tree* for tree *name* and the Refusal naming the one act that ends it
    (a normal tree's names `clean`). `normal`: git lists the branch there; `held`: a tree git lists
    holds the branch at another path, move it back (after the next two clear their path first); `foreign`: git lists another worktree at *tree*,
    land its work and switch it onto the branch (or remove it, with no branch); a tree there detached at or behind
    its own branch (or whose branch is gone) just switches onto it (`-c` when gone); `folder`: files git
    does not list sit at *tree*, move them aside; else no tree holds the branch and the folder is
    clear: `branch` (merge's no-tree ending), `paused` (a bundle holds it, resume) or `absent` (new; for
    a verb that takes `paused`, an Agent rerun with a bundle's tree)."""
    tree, ref = tree.resolve(), branch(name)
    held, has = holder(repo, ref), bool(git(repo, "branch", "--list", ref).strip())
    if held == tree and tree.exists():
        return "normal", Refusal(f"{ref} exists", command(*LAUNCH, "clean", str(tree)))
    away = held if held and held != tree and held.exists() else None
    back = (git_inline(repo, "worktree", "move", "-f", "-f", str(away), str(tree)) if away else "")  # fmt: skip
    there = next((t for t in _trees(repo) if Path(t["worktree"]).resolve() == tree), None)
    if held != tree and there:
        if not away and "branch" not in there and (not has or not git(repo, "rev-list", "-1", f"{ref}..{there['HEAD']}", check=False).strip()):  # fmt: skip
            return "foreign", Refusal(f"{tree} is detached, not on {ref}", git_line(tree, "switch", *(() if has else ("-c",)), ref))  # fmt: skip
        return "foreign", Refusal(f"{tree} is not a worktree of ours", _foreign(repo, tree, "" if away or not has else ref, f"run `{back}`" if away else ""))  # fmt: skip
    if tree.exists() and (not tree.is_dir() or any(tree.iterdir())):
        return "folder", Refusal(f"{tree} holds files git does not list", move_aside(tree, f"run `{back}`" if away else ""))  # fmt: skip
    if away:
        return "held", Refusal(f"{ref} is held by the tree at {away}, not {tree}", _git_after_clear(repo, tree, "worktree", "move", "-f", "-f", str(away), str(tree)))  # fmt: skip
    bundle = bundle_path(repo.parents[1], repo.name, name)
    paused = not has and bundle.is_file()
    kind, words, why = (
        ("branch", ("merge", str(tree)), f"{ref} exists with no tree at {tree}") if has
        else ("paused", ("resume", str(tree)), f"{ref} is paused: a bundle holds its commits") if paused
        else ("absent", ("new", repo.name, name), f"{tree} has no tree and no branch {ref}")
    )  # fmt: skip
    if kind == "absent" and "paused" in ok:
        return kind, Refusal(f"no bundle at {bundle}", act("agent", f"rerun with the tree of a bundle under {bundle.parents[name.count('/')]}"))  # fmt: skip
    # `new` opens no task tree, so it is no fix for an absent one
    fix = (
        listed_path() if kind == "absent" and kind_of(name) == "task" else command(*LAUNCH, *words)
    )
    return kind, Refusal(why, fix)


def require(repo: Path, tree: Path, name: str, *ok: str) -> str:
    """The state of *tree* when it is one of *ok*; else its Refusal, touching nothing."""
    kind, why = state(repo, tree, name, ok)
    if kind not in ok:
        raise why
    return kind


def _row(repo: Path, path: str, state: str, age: float = 0.0, **facts: object) -> dict[str, object]:
    """One worktree: WARN past a day or off-canon; `fix` shown only when ready or orphan;
    `exit`, the line a hold names — `clean` for an empty tree, `resume` for a paused one, else `merge`."""
    verb = {"empty": "clean", "paused": "resume"}.get(state, "merge")
    line = command(*LAUNCH, verb, path)
    return {"repo": repo.name, "path": path, "state": state, "age_hours": age, "registered": True,
            "kind": None, **facts, "warn": state not in ("ready", "open", "empty", "paused") or age > 24,
            "fix": line if state in ("ready", "orphan") else "",
            "exit": line if state in ("ready", "open", "empty", "orphan", "paused") else ""}  # fmt: skip


def _age(repo: Path, name: str) -> float:
    """Hours since the branch of tree *name* was born (its oldest reflog entry; now when none)."""
    born = git(repo, "reflog", "show", "--date=unix", "--format=%gd", branch(name), check=False)
    stamps = re.findall(r"@\{(\d+)\}", born) or [str(int(time.time()))]
    return round((time.time() - int(stamps[-1])) / 3600, 1)


def _ours(repo: Path, flow: dict[str, str], name: str, path: str) -> dict[str, object]:
    """Our tree *name*: `empty` (nothing ahead), `ready` (ahead, clean) or `open` (ahead, dirty)."""
    span = f"{base_of(name, flow['work'])}..{branch(name)}"
    ahead, changed = (
        int(git(repo, "rev-list", "--count", span, check=False) or 0),
        dirty(Path(path)),
    )
    state = "empty" if not ahead else "open" if changed else "ready"
    return _row(repo, path, state, _age(repo, name), name=name, kind=kind_of(name), ahead=ahead, dirty=changed)  # fmt: skip


def _strays(home: Path, folder: Path, listed: set[Path], ancestors: set[Path]) -> list[Path]:
    """The leaf folders under *folder* that no tree lists nor is an ancestor of one, a bare level
    folder of *home* aside: strays at any depth."""
    out: list[Path] = []
    for child in sorted(folder.glob("*")):
        here = child.resolve()
        if child.is_dir() and not is_link(child) and here not in listed:
            sub = _strays(home, child, listed, ancestors)
            out += sub if sub or here in ancestors or is_bare_level(home, child) else [child]
    return out


def _absent(root: Path, repo: Path, flow: dict[str, str], held: set[str], found: list[dict[str, object]]) -> list[dict[str, object]]:  # fmt: skip
    """The leftovers git does not list: a `wt/*` branch with no tree (`orphan`), and each stray
    folder under `worktrees/<repo>/` (`unregistered`), one row per path whose removal is its fix."""
    out = []
    home = tree_path(root, repo.name)
    live = work_versions(repo, flow)  # the one live work branch judges a merged orphan
    work = f"{flow['work']}{live[0]}" if len(live) == 1 else ""
    for ref in git(repo, "for-each-ref", "--format=%(refname:short)", "refs/heads/wt/").split():
        if f"refs/heads/{ref}" in held:
            continue
        name = ref.removeprefix("wt/")
        row = _row(repo, str(home / name), "orphan", kind=kind_of(name))
        if name_of(ref):  # the table's name; a worktree on another branch has its own row
            kind, why = state(repo, home / name, name)
            if kind in ("branch", "folder"):
                out.append(row | {"fix": why.fix, "exit": why.fix})
            continue
        # `merge` refuses a name off the grammar: git drops a branch HEAD holds; one with
        # commits of its own has no exit (the unpublished-branch rule of `context dead` owns
        # it) and a fix that waits on an agent
        if work and (steps := drop_steps(repo, ref, work)):
            line = act("agent", ", then ".join(steps))
            out.append(row | {"fix": line, "exit": line})
        else:
            out.append(row | {"fix": act("agent", f"land or archive the wt/* branch {ref}, then close again"), "exit": ""})  # fmt: skip
    listed = {Path(str(r["path"])).resolve() for r in (*found, *out)}
    ancestors = {p for path in listed for p in path.parents}
    return out + [
        _row(repo, str(stray), "unregistered") | {"fix": move_aside(stray)}
        for stray in _strays(home, home, listed, ancestors)
    ]


def _repo_rows(root: Path, repo: Path, flow: dict[str, str]) -> list[dict[str, object]]:
    home, trees = tree_path(root, repo.name), _trees(repo)
    out: list[dict[str, object]] = []
    for t in trees:
        path, here = t["worktree"], Path(t["worktree"]).resolve()
        rel = here.relative_to(home.resolve()).as_posix() if here.is_relative_to(home.resolve()) else ""  # fmt: skip
        name = name_of(t.get("branch", "").removeprefix("refs/heads/")) or (rel if NAME_RE.match(rel) else None)  # fmt: skip
        if name is None:
            out.append(_row(repo, path, "foreign") | {"fix": _foreign(repo, path)})
            continue
        kind, why = state(repo, home / name, name)
        if kind == "normal":
            out.append(_ours(repo, flow, name, path))
        elif kind in ("branch", "folder"):  # git lists the tree, its folder is gone
            out.append(_row(repo, path, "orphan", name=name, kind=kind_of(name)) | {"fix": why.fix, "exit": why.fix})  # fmt: skip
        else:
            out.append(_row(repo, path, "foreign") | {"fix": why.fix})
    return out + _absent(root, repo, flow, {t.get("branch", "") for t in trees}, out)


def _unregistered(repo: Path, trees: list[dict[str, str]]) -> list[dict[str, object]]:
    """The linked trees of a repo no context owns: a finding whose one fix is the operator's act."""
    return [
        _row(repo, t["worktree"], "unregistered", registered=False)
        | {"fix": _foreign(repo, t["worktree"])}
        for t in trees
    ]


def rows(root: Path) -> list[dict[str, object]]:
    """Every worktree fact of every repo with a tree under `worktrees/`, read from git alone:
    for a registered repo ours `ready` (ahead, clean), `open` (ahead, dirty) or `empty`, an
    `orphan` wt/* with no tree, a `foreign` worktree git registers (harness-native, hand-made,
    under a TTL zone), and an `unregistered` leaf folder at any depth under `worktrees/<repo>/`
    that no tree lists; for a repo no context owns, each linked tree is `unregistered`
    with `registered: false`."""
    known, homes = gitflows(root), tree_path(root, "")
    names = sorted(
        {*known, *(d.name for d in homes.iterdir() if d.is_dir())} if homes.is_dir() else known
    )
    out: list[dict[str, object]] = []
    for name in names:
        repo = root / "repos" / name
        if (repo / ".git").exists():
            out += _repo_rows(root, repo, known[name]) if name in known else _unregistered(repo, _trees(repo))  # fmt: skip
    return out
