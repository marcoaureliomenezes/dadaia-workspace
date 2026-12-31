"""CLI command group: `dadaia specs <verb>`."""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime
from functools import partial
from pathlib import Path
from typing import NoReturn

import typer

from dadaia_workspace import container
from dadaia_workspace.cli._fail import fail
from dadaia_workspace.cli._specs_resolution import (
    resolve_context_for_cli,
    resolve_context_specs_dir_for_cli,
    resolve_specs_dir_for_cli,
)
from dadaia_workspace.core import gitflow, linked_tree, specs_version
from dadaia_workspace.core.atomic_write import SymlinkRefusedError
from dadaia_workspace.core.cli_line import cli_words, fix_line, materialize_line, spell_fix
from dadaia_workspace.core.doctor_rules import SectionFinding
from dadaia_workspace.core.exceptions import DadaiaError, GitSyncError
from dadaia_workspace.core.gitflow import DEFAULT, Gitflow, from_mapping, work_branch
from dadaia_workspace.core.platform import act, inline
from dadaia_workspace.core.workspace_resolver import resolve_workspace_root
from dadaia_workspace.features.migrate import upgrade as upgrade_feature
from dadaia_workspace.features.migrate.upgrade import UpgradeRefused, UpgradeResult
from dadaia_workspace.features.spec_context import sweep
from dadaia_workspace.features.spec_context.service import uncommitted_onboarding
from dadaia_workspace.features.specs import SpecsDoctor, canon
from dadaia_workspace.features.specs.doctor_types import finding_path

app = typer.Typer(help="SDD release-lifecycle structural checks and helpers.")


@app.command("upgrade")
def upgrade(
    specs_dir: str | None = typer.Option(
        None, "--specs-dir", help="Path to specs/ directory. Default: bound context."
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="Plan only — no writes."),
) -> None:
    """Upgrade a specs/ tree to the canonical pattern version.

    An absent, malformed or foreign tree refuses, writing nothing, with the one state
    fix (``specs_version.state``). An upgradable tree (stamp v6 or later) is re-stamped
    to the canonical version; every tree gets the doctor's repair set, so the doctor
    ends clean.
    """
    resolved = resolve_specs_dir_for_cli(specs_dir)
    try:
        result = upgrade_feature.upgrade(
            resolved, remove=lambda p: sweep.remove(resolved, p, p.name), dry_run=dry_run
        )
    except SymlinkRefusedError as exc:
        _refuse_symlink(exc)
    except UpgradeRefused as exc:
        fail(exc)
    sys.exit(1 if _echo_upgrade(resolved, result) else 0)


def _refuse_symlink(exc: SymlinkRefusedError) -> NoReturn:
    fail(exc, materialize_line(exc.path))


def _specs_doctor(specs: Path) -> SpecsDoctor:
    public = canon.default_public_dir()
    return SpecsDoctor(specs, public_dir=public, templates_dir=public / "templates")


def _planned(result: UpgradeResult) -> list[Path]:
    """The paths the migration steps of *result* rewrite, move or remove."""
    return [
        *result.ideas_removed,
        *result.status_rewritten,
        *result.tech_stack_folded,
        *result.trio_folded,
        *result.catalog_removed,
    ]


def _pending(result: UpgradeResult, repairs: list[SectionFinding]) -> int:
    """How many migration steps and repairs stand between a tree and current."""
    return result.stamped + len(_planned(result)) + len(repairs)


def behind(specs: Path, *, root: Path, context: str) -> tuple[str, str] | None:
    """``(state, fix)`` of a tree that is not current, ``None`` when it is: canonical, no
    migration step planned, no repair pending. Writes nothing; raises the refusal of a
    tree it cannot read or ``specs init`` will not write."""
    kind, fix = specs_version.state(specs, root=root, context=context)
    if fix is not None and kind != "upgradable":
        return kind, fix
    try:
        plan = upgrade_feature.upgrade(specs, remove=lambda _: False, dry_run=True)
    except SymlinkRefusedError as exc:
        raise DadaiaError(str(exc), materialize_line(exc.path)) from None
    if fix is not None:
        return kind, fix
    found = _specs_doctor(specs).repairs()
    if unread := next((f for f in found if f.code == "SPEC-DOC-002"), None):
        raise DadaiaError(unread.message, unread.fix)
    if not (count := _pending(plan, [f for f in found if f.fixable])):
        return None
    stamped = f"at stamp {plan.to_version} with {count} pending repair(s) or migration step(s)"
    return stamped, fix_line(root, "specs", "init", "--context", context)


def _repair(
    specs: Path, *, dry_run: bool, planned: set[Path]
) -> tuple[list[SectionFinding], list[SectionFinding]]:
    """The doctor's one repair set: `specs upgrade` keeps no second writer of its own.
    Returns what it repaired and every error left (the promise: clean). A dry run takes
    the errors no repair clears, outside the paths *planned* for the hops."""
    doctor = _specs_doctor(specs)
    fixable = [issue for issue in doctor.repairs() if issue.fixable]
    if dry_run:
        left = [i for i in doctor.check() if i.error and not i.fixable]
        return fixable, [
            i
            for i in left
            if not any(Path(finding_path(i) or "").is_relative_to(p) for p in planned)
        ]
    fixed = doctor.fix(fixable)
    return fixed, [i for i in doctor.check() if i.error]


def _echo_upgrade(specs: Path, result: UpgradeResult) -> bool:
    """Echo the upgrade; True when an error the repair could not clear remains."""
    will = "would " if result.dry_run else ""
    for path in result.ideas_removed:
        typer.echo(f"[ideas-repair] {will}remove {path}")
    for path in result.status_rewritten:
        typer.echo(f"[status-vocabulary] {will}rewrite {path}")
    for path in result.tech_stack_folded:
        typer.echo(f"[tech-stack] {will}fold {path} into memory/ARCHITECTURE.md")
    for path in result.trio_folded:
        typer.echo(f"[candidate] {will}move {path} into the next rc-<N>/")
    for path in result.catalog_removed:
        typer.echo(f"[catalog] {will}remove {path}")
    fixed, refused = _repair(specs, dry_run=result.dry_run, planned=set(_planned(result)))
    for issue in fixed:
        typer.echo(f"[repair] {will}fix {issue.code} {finding_path(issue)}")
    for issue in refused:
        typer.echo(
            f"[refused] {issue.code} {finding_path(issue)}: {issue.message}\n{spell_fix(issue.fix)}"
        )
    if result.stamped:
        typer.echo(f"[stamp] {will}stamp {specs / 'constitution.md'} -> {result.to_version}")
    if not _pending(result, fixed) and not refused:
        typer.echo(f"[ok] {specs} already at pattern version {result.to_version} — no-op.")
    return bool(refused)


def _init_fix(*argv: str) -> str:
    """The fix re-running ``specs init`` with the running CLI (it resolves its own root)."""
    return fix_line(None, "specs", "init", *argv)


_BACKUP = "specs-bkp"


@app.command("init")
def init(
    context: str | None = typer.Option(
        None, "--context", help="Spec Context whose main repo gets specs/. Default: bound."
    ),
    specs_dir: str | None = typer.Option(
        None, "--specs-dir", help="Explicit specs/ directory instead of a context's."
    ),
    name: str | None = typer.Option(
        None, "--name", help="Project name for the constitution. Default: the repo name."
    ),
    replace_foreign: bool = typer.Option(
        False,
        "--replace-foreign",
        help=f"Consent to move a foreign specs/ to {_BACKUP}/ (tracked files via git mv, staged).",
    ),
    principal: str | None = typer.Option(
        None, "--principal", help="Principal branch. Default: kept, else origin/HEAD, else main."
    ),
    integration: str | None = typer.Option(
        None, "--integration", help="Integration branch. Default: kept, else develop."
    ),
    work_prefix: str | None = typer.Option(
        None,
        "--work-prefix",
        help="Work-branch prefix before <M.m.p>. Default: kept, else feature/.",
    ),
) -> None:
    """Bring a repo's specs/ to the canon and commit it on the work branch.

    In a git repo it first enters the work branch (a linked worktree keeps its own) and,
    after writing, commits specs/, specs-bkp/ and the repo's AGENTS.md. It never pushes.

    Absent: scaffold. Upgradable or canonical: upgrade, then fill missing files. Foreign:
    after consent, move specs/ to specs-bkp/ and scaffold.
    """
    rerun: tuple[str, ...] = ("--specs-dir", str(specs_dir))
    if specs_dir is None:
        try:
            ctx = resolve_context_for_cli(context)
        except ValueError as exc:
            init = inline(*cli_words(None, "specs", "init", "--context"))
            fail(exc, act("agent", f"choose a registered context and run `{init}` with it"))
        tree = resolve_context_specs_dir_for_cli(workspace := resolve_workspace_root(), ctx)
        if tree is None:  # a name the registry does not know owns no tree to write
            fail(f"no registered context {ctx!r}", fix_line(workspace, "context", "list"))
        specs_dir = str(tree)
        rerun = ("--context", ctx)
    target = resolve_specs_dir_for_cli(specs_dir)
    kind, fix = specs_version.state(target)
    if kind in ("malformed", "file"):
        fail("nothing written", fix or "")
    flow_of = partial(_gitflow, target, principal, integration, work_prefix, rerun)
    flow_of()  # an invalid flag refuses before anything moves
    if kind == "foreign" and not replace_foreign:
        _move_foreign(target, rerun, replace_foreign)
    branch = _enter_work_branch(target, flow_of, rerun, replace_foreign)
    flow = flow_of()  # the block of the tree now on disk
    kind, _ = specs_version.state(target)
    refused = False  # an unrelated error the repair left never blocks the gitflow write
    if kind == "foreign":
        _move_foreign(target, rerun, replace_foreign)
    elif kind in ("upgradable", "canonical"):
        try:
            refused = _echo_upgrade(
                target,
                upgrade_feature.upgrade(target, remove=lambda p: sweep.remove(target, p, p.name)),
            )
        except SymlinkRefusedError as exc:
            _refuse_symlink(exc)

    project = name or target.parent.name
    written = canon.scaffold(target, project_name=project)
    for path in [*written, *canon.scaffold_repo_law(target.parent, project_name=project)]:
        typer.echo(f"[created] {path}")
    try:
        gitflow.merge_frontmatter(target, gitflow=flow)
    except SymlinkRefusedError as exc:
        _refuse_symlink(exc)
    typer.echo(
        f"[gitflow] principal {flow.principal}, integration {flow.integration}, "
        f"work {flow.work_pattern}"
    )
    if branch:
        _commit_scaffold(target.parent, branch, rerun)
    if refused:
        raise typer.Exit(1)
    if kind in ("absent", "foreign"):
        typer.echo(f"[ok] {target} at pattern version {specs_version.CANONICAL_SPECS_VERSION}")


def _rerun_line(*argv: str) -> str:
    """The same command inside an agent action."""
    return f"run {inline(*cli_words(None, 'specs', 'init', *argv))}"


def _enter_work_branch(
    target: Path,
    flow_of: Callable[..., Gitflow],
    rerun: tuple[str, ...],
    replace_foreign: bool,
) -> str:
    """The branch to commit on, checked out before anything is written; ``""`` outside a git
    repo's root. A linked worktree keeps its branch. Else the work branch: switched to, or
    cut from the first of ``origin/<work>``, the integration branch (local, then ``origin``)
    and HEAD that holds the specs, else the first of them that exists. Every refusal exits
    before the switch, leaving files, index and branch as they were."""
    git = container.build_git_client()
    repo = target.parent
    if not repo.is_dir() or not git.is_git_root(repo):
        return ""
    if fix := git.identity_fix(repo):
        fail("git identity unknown; nothing written.", fix)
    current = git.current_branch(repo)
    if linked_tree.is_worktree_gitfile(repo / ".git"):
        return current or "HEAD"
    flow = flow_of()
    work = work_branch(repo, flow, repo.name)
    if current == work:
        return work
    run = partial(git.git, repo)
    listed = run("for-each-ref", "--format=%(refname) %(worktreepath)").splitlines()
    refs = dict(line.partition(" ")[::2] for line in listed)
    head = run("rev-parse", "HEAD") if git.has_commits(repo) else ""

    def entry(ref: str, rel: str = target.name) -> str:
        return run("ls-tree", ref, "--", rel)

    def holds(ref: str) -> bool:
        return " tree " in entry(ref)

    again = (*rerun, *(("--replace-foreign",) if replace_foreign else ()))
    local = f"refs/heads/{work}"
    if local in refs:
        start = local
        if head and holds("HEAD") and not holds(local):
            fail(
                f"{work} holds no {target.name}/; nothing written.",
                act("agent", f"merge {head} into {work}, then {_rerun_line(*again)}"),
            )
        if (other := refs[local]) and Path(other).is_dir():
            there = ("--specs-dir", str(Path(other) / target.name), *again[len(rerun) :])
            fail(
                f"{work} is checked out in {other}; nothing written.",
                act("agent", _rerun_line(*there)),
            )
    else:
        order = (
            f"refs/remotes/origin/{work}",
            f"refs/heads/{flow.integration}",
            f"refs/remotes/origin/{flow.integration}",
        )
        present = [ref for ref in order if ref in refs]
        candidates = [*present, *(["HEAD"] if head else [])]
        start = next((r for r in candidates if holds(r)), present[0] if present else "")
    if start not in ("", "HEAD") and run("rev-parse", start) != head and (found := entry(start)):
        if " tree " not in found:
            fail(
                f"{target.name} on {start} is not a directory; nothing written.",
                act("agent", f"move {target.name} aside on {start}, then {_rerun_line(*again)}"),
            )
        rel = f"{target.name}/constitution.md"
        text = run("show", f"{start}:{rel}") + "\n" if entry(start, rel) else ""
        kind, problem = specs_version.state(target, text)
        if kind == "malformed":
            fail("nothing written", problem or "")
        if kind == "foreign" and not replace_foreign:
            _move_foreign(target, rerun, replace_foreign)
        flow_of(text)  # flags its gitflow block refuses
    cut = ("-c", work, *([start] if start else []))
    try:
        run("switch", *((work,) if local in refs else cut))
    except GitSyncError as exc:
        clear = f"commit or move aside what git names, then {_rerun_line(*again)}"
        fail(exc, act("agent", clear))
    return work


def _commit_scaffold(repo: Path, branch: str, rerun: tuple[str, ...]) -> None:
    """Commit what of the onboarding paths differs from HEAD; a commit git refuses exits 1,
    the files left written."""
    git = container.build_git_client()
    if not (paths := uncommitted_onboarding(git, repo)):
        return
    try:
        git.git(repo, "add", "--", *paths)
        git.git(repo, "commit", "-m", "chore: scaffold the dadaia specs", "--", *paths)
    except GitSyncError as exc:
        clear = f"clear what git reports above, then {_rerun_line(*rerun)}"
        fail(exc, act("agent", clear))
    typer.echo(f"[committed] {branch}")


def _gitflow(
    target: Path,
    principal: str | None,
    integration: str | None,
    work_prefix: str | None,
    rerun: tuple[str, ...],
    text: str | None = None,
) -> Gitflow:
    """Flags over the tree's own valid block (of *text* when given, else on disk), over
    detection (the git client's ``principal``); an invalid result refuses, its fix naming
    the kept values."""
    kept, absent = gitflow.read_gitflow(target, text)  # a malformed block refused upstream
    if absent is not None:
        kept = replace(DEFAULT, principal=container.build_git_client().principal(target.parent))
    try:
        return from_mapping(
            {
                "principal": principal or kept.principal,
                "integration": integration or kept.integration,
                "work": work_prefix or kept.work_prefix,
            }
        )
    except ValueError as exc:
        fixed = ("--principal", kept.principal, "--integration", kept.integration)
        fail(exc, _init_fix(*rerun, *fixed, "--work-prefix", kept.work_prefix))


def _move_foreign(target: Path, rerun: tuple[str, ...], replace_foreign: bool) -> None:
    """``specs/`` -> ``specs-bkp/`` (``specs-bkp/<UTC>/`` when that exists: the one
    backup location baseline publishes) under ``--replace-foreign``; exits on a
    refusal, writing nothing."""
    if not replace_foreign:
        fail(
            f"{target} is a foreign specs tree; nothing written.",
            _init_fix(*rerun, "--replace-foreign"),
        )
    backup = target.parent / _BACKUP
    if backup.exists():
        backup = backup / f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}"
    rel = backup.relative_to(target.parent).as_posix()
    container.build_git_client().move(target.parent, target.name, rel)
    typer.echo(f"[moved] {target} -> {backup} (tracked files staged)")
