"""CLI command group: `dadaia ci <verb>` — the git-hook chokepoints."""

from __future__ import annotations

import sys
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import typer

from dadaia_workspace.cli._fail import fail
from dadaia_workspace.cli._specs_resolution import repo_owner, resolve_workspace_root_for_cli
from dadaia_workspace.core.cli_line import fix_line, spell_fix
from dadaia_workspace.core.exceptions import DadaiaError, GitSyncError
from dadaia_workspace.core.gitflow import Gitflow, SeveralWorkBranches, work_branch
from dadaia_workspace.core.platform import act
from dadaia_workspace.core.workspace_layout import INSTALLED_GIT_HOOKS
from dadaia_workspace.features.chokepoints.branch_policy import (
    Decision,
    GateFixes,
    PushRef,
    parse_push_stdin,
)
from dadaia_workspace.features.chokepoints.denylist_scan import BaselinePatternLike
from dadaia_workspace.features.spec_context.service import (
    HookState,
    git_hooks_dir,
    hook_state,
    install_git_hooks,
)
from dadaia_workspace.infrastructure.git_subprocess import gitflow_fix

app = typer.Typer(help="Git-hook chokepoints: the pre-push gate and its installer.")


def _repo_root() -> Path:
    """Resolve the enclosing git repo root, or fail with a clear message."""
    from dadaia_workspace.container import build_git_client

    try:
        return Path(build_git_client().git(Path.cwd(), "rev-parse", "--show-toplevel"))
    except GitSyncError:
        fail("not inside a git repository", act("agent", "run it inside a git repository"))


def _gitflow(repo_root: Path) -> tuple[Gitflow, str | None, Path]:
    """The gitflow through the one reader (committed first; an associated repo reads its
    owner's main repo), its warning on the default, and the repo whose constitution answers for it."""
    from dadaia_workspace.container import build_git_client

    workspace = resolve_workspace_root_for_cli(repo_root)
    owner = repo_owner(workspace, repo_root)
    main = workspace / "repos" / owner[2] if owner and owner[1] != owner[2] else None
    gitflow, warning = build_git_client().gitflow(repo_root, main)
    return gitflow, warning, main or repo_root


def _gate_inputs(repo_root: Path, head: str) -> tuple[Gitflow, GateFixes]:
    """The gitflow with one warning on the default, the fix inputs (the repo, the live
    work branch by the ONE rule, and HEAD's branch)."""
    gitflow, warning, source = _gitflow(repo_root)
    if warning:
        typer.echo(f"[pre-push] WARNING: {warning}", err=True)
        typer.echo(spell_fix(gitflow_fix(source / "specs")), err=True)
    try:
        work = work_branch(repo_root, gitflow, source.name)
    except SeveralWorkBranches as several:
        typer.echo(f"[pre-push] WARNING: {several.message}\nhint: {several.fix}", err=True)
        work = gitflow.work_prefix + several.keep
    except DadaiaError as refused:
        fail(f"[pre-push] BLOCKED: {refused.message}", fix=refused.fix)
    fixes = GateFixes(repo=str(repo_root), work=work, head=head)
    return gitflow, fixes


def _denylist(
    tag: str, repo: Path
) -> tuple[tuple[tuple[str, str], ...], tuple[BaselinePatternLike, ...]]:
    """The operator terms and the baseline patterns, the scan mode on stderr."""
    from dadaia_workspace.container import load_denylist_baseline_patterns, load_denylist_terms

    terms, patterns = load_denylist_terms(repo), load_denylist_baseline_patterns()
    mode = (
        "operator denylist + baseline"
        if terms
        else "baseline only (no operator denylist; private names go in "
        "$DADAIA_PRIVACY_DENYLIST or .dadaia/states/privacy_denylist.json)"
    )
    typer.echo(f"{tag} denylist scan mode: {mode}", err=True)
    return terms, patterns


def _gate_decision(repo_root: Path, read_refs: Callable[[], str]) -> Decision:
    """The push gate's decision over the pre-push ref lines *read_refs* returns, from the
    repo's gitflow and denylist."""
    from dadaia_workspace.container import build_git_client, build_git_object_reader
    from dadaia_workspace.features.chokepoints import push_gate_decision

    terms, patterns = _denylist("[pre-push]", repo_root)
    refs, malformed = parse_push_stdin(read_refs())
    # `git push origin HEAD` names its source "HEAD": the branch checked out IS that ref.
    branch = build_git_client().current_branch(repo_root)
    refs = [
        replace(r, local_ref=f"refs/heads/{branch}") if r.local_ref == "HEAD" and branch else r
        for r in refs
    ]
    gitflow, fixes = _gate_inputs(repo_root, branch)
    return push_gate_decision(
        refs,
        object_source=build_git_object_reader(),
        repo=repo_root,
        gitflow=gitflow,
        fixes=fixes,
        malformed_lines=malformed,
        denylist_terms=terms,
        baseline_patterns=patterns,
    )


def _content_decision(repo: Path, held: str, tag: str) -> Decision:
    """The push gate's content half over HEAD's branch published over *held*: what a branch no
    push could carry, a task's, still holds."""
    from dadaia_workspace.container import build_git_client, build_git_object_reader
    from dadaia_workspace.features.chokepoints import content_decision

    git = build_git_client()
    branch = git.current_branch(repo)
    ref = f"refs/heads/{branch or 'HEAD'}"
    tip = git.git(repo, "rev-parse", "HEAD")
    terms, patterns = _denylist(tag, repo)
    return content_decision(
        [PushRef(ref, tip, ref, held)],
        object_source=build_git_object_reader(),
        repo=repo,
        fixes=GateFixes(repo=str(repo), head=branch or ""),
        denylist_terms=terms,
        baseline_patterns=patterns,
        tag=tag,
    )


@app.command("push-gate-check")
def push_gate_check(
    repo: Path | None = typer.Option(
        None, "--repo", help="Repo --onto judges. Default: cwd's repo."
    ),
    onto: str | None = typer.Option(
        None,
        "--onto",
        help="Merge gate: judge the content of `<onto>..HEAD` of the repo, no branch policy.",
    ),
) -> None:
    """Pre-push gate: branch policy by the project gitflow + the range-scoped denylist scan.

    Branch model: the constitution's gitflow block (`dd-gitflow-default`).

    Reads the pre-push ref lines from stdin (``<local-ref> <local-sha> <remote-ref>
    <remote-sha>``). Every non-deletion ref (tags included) is scanned for new objects
    carrying a denylisted term — a work-branch push is the first publication to ``origin``.
    Branch deletions are never scanned; tag pushes are scanned but never gated on branch
    policy.

    The object source, denylist terms and baseline patterns are all built here and
    injected; a call site that fails to wire the object reader is a defect, never a
    bypass. No repo or context name is a term source.

    The merge gate of a worktree judges the same content with --onto, on a branch of any name.
    """
    if onto is not None:
        from dadaia_workspace.container import build_git_client

        repo = repo or _repo_root()
        base = build_git_client().git(repo, "rev-parse", "--verify", f"{onto}^{{commit}}")
        decision = _content_decision(repo, base, "[merge]")
    else:
        decision = _gate_decision(
            _repo_root(), lambda: "" if sys.stdin.isatty() else sys.stdin.read()
        )
    if decision.warn:
        typer.echo(decision.warn, err=True)
    if not decision.allowed:
        fail(decision.message)


@app.command("install-hook")
def install_hook(
    force: bool = typer.Option(
        False, "--force", help="Replace an existing hook, keeping yours as <hook>.disabled."
    ),
    repo: Path | None = typer.Option(None, "--repo", help="Target repo. Default: cwd's repo."),
) -> None:
    """Install the pre-push gate and remove a retired hook the library shipped."""
    repo = repo or _repo_root()
    changed = install_git_hooks(repo, force=force)
    for target in changed:
        verb = "Installed" if target.exists() else "Removed"
        typer.echo(f"{verb} {target.name} hook -> {target}")
    hooks = git_hooks_dir(repo)
    assert hooks is not None  # the installer raised off a git repo
    if any(
        hook_state(hooks / target, source)[0] is not HookState.CURRENT
        for target, source in INSTALLED_GIT_HOOKS
    ):
        fail(
            "pre-push hook already exists, not overwritten.",
            fix_line(None, "ci", "install-hook", "--force", "--repo", str(repo)),
        )
