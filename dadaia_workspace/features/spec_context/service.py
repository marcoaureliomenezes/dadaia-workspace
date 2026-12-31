"""SpecContextService — full Spec Context Project lifecycle."""

import contextlib
import logging
import re
import shutil
from collections.abc import Callable, Collection
from dataclasses import replace
from enum import StrEnum
from functools import partial
from pathlib import Path
from typing import Any, Protocol

from dadaia_workspace.core import clock, linked_tree, platform, workspace_layout
from dadaia_workspace.core.cli_line import cli_words, fix_line, git_line, shell_line
from dadaia_workspace.core.exceptions import (
    AssociatedRepoConflictError,
    AssociatedRepoNotFoundError,
    ContextAlreadyExistsError,
    ContextNotFoundError,
    ContextStateError,
    DadaiaError,
    GitCloneError,
    GitSyncError,
    InvalidContextNameError,
    NotAGitRepositoryError,
    RepoUrlMissingError,
)
from dadaia_workspace.core.gitflow import Gitflow, origin_work_branch, work_branch
from dadaia_workspace.core.models.spec_context import (
    CONTEXT_NAME_RE,
    AssociatedRepo,
    ContextState,
    RepoLiveStatus,
    SpecContextProject,
)
from dadaia_workspace.core.platform import act
from dadaia_workspace.core.template_history import was_shipped
from dadaia_workspace.features.spec_context import sweep
from dadaia_workspace.infrastructure.git_subprocess import GitSubprocessClient
from dadaia_workspace.infrastructure.json_context_store import JsonContextStore
from dadaia_workspace.infrastructure.ledger_scripts import worktree_rows as ledger_worktree_rows

_log = logging.getLogger(__name__)

#: What onboarding writes into a main repo — the only paths ``baseline`` commits.
ONBOARDING = ("specs", "specs-bkp", *(dest for _, dest in workspace_layout.REPO_LAW))


def uncommitted_onboarding(git: GitSubprocessClient, repo: Path) -> list[str]:
    """The onboarding paths on disk in *repo* that differ from HEAD; a folder holding nothing
    git can commit is none."""
    status = ("status", "--porcelain", "--untracked-files=normal", "--")
    return [p for p in ONBOARDING if (repo / p).exists() and git.git(repo, *status, p)]


def _onboarded(rel: str) -> bool:
    return any(rel == p or rel.startswith(f"{p}/") for p in ONBOARDING)


WorktreeRows = Callable[[Path, Collection[str]], tuple[list[dict[str, Any]], str, str]]
"""The owner's open-worktree rows: ``(rows, failure, fix)``."""


class InstallHooks(Protocol):
    """The one git-chokepoint installer ``alive()`` runs in every repo of the set —
    injected by the composition root (features compose through the container,
    never a sibling import). Installs where absent, never over an existing hook; raises
    when *repo_root* is not a git repository.
    """

    def __call__(self, repo_root: Path) -> object: ...


class SecretScan(Protocol):
    """The pre-push matcher, run in-process by the composition root over the files a
    publish is about to commit (one registry, one engine); returns one masked
    finding per offending repo-relative path — empty when clean."""

    def __call__(self, repo: Path, rels: list[str]) -> dict[str, str]: ...


class DeadReviewRequiredError(DadaiaError):
    """Raised when dead() finds a dirty checkout or unpushed commits off the work branch:
    dead never commits; it touches nothing and names one fix line per file."""


class DeadSecretFoundError(DadaiaError):
    """Raised when the publish (``context baseline``) would commit a secret, IP or
    hostname: nothing is committed or pushed; the message names the file and the rule,
    never the value."""


class DeadUnpushedCommitsError(DadaiaError):
    """Raised when removing a repo would lose work no remote holds: local commits with
    no remote, a linked worktree, or a non-HEAD branch origin lacks.
    HEAD's own unpushed commits are not refused — Phase 2 pushes them."""


def _worktree_git_dir(tree: Path) -> Path:
    """The common git dir a move of linked worktree *tree* runs from — Windows refuses to
    rename a process's cwd, so never *tree* itself."""
    return (tree / (linked_tree.gitdir(tree / ".git") or "")).parents[1]


def _require_allowlisted(label: str, value: str) -> None:
    if not CONTEXT_NAME_RE.fullmatch(value):
        raise InvalidContextNameError(
            f"invalid {label} {value!r}: use only letters, digits, '-' and '_' — the one "
            "allowlist every verb enforces, so a context that is registered is always usable.",
            fix=act("agent", f"pick a {label} of letters, digits, '-' and '_' only"),
        )


def slug_from_url(url: str) -> str:
    """The ONE slug rule: a clone URL's last path segment minus a trailing
    ``.git``, every char outside ``[A-Za-z0-9_-]`` replaced by ``-`` — so
    ``my.repo.git`` derives ``my-repo`` and any URL with a non-empty tail yields a slug
    the allowlist accepts. The context name defaults to the main repo's slug.
    """
    tail = url.rstrip("/").replace("\\", "/").rsplit("/", 1)[-1].rsplit(":", 1)[-1]
    tail = tail[: -len(".git")] if tail.endswith(".git") else tail
    slug = re.sub(r"[^A-Za-z0-9_-]", "-", tail)
    if not slug:
        raise InvalidContextNameError(f"cannot derive a repo directory name from {url!r}.")
    return slug


def git_hooks_dir(repo_root: Path) -> Path | None:
    """Where git runs *repo_root*'s hooks (``core.hooksPath`` honoured); None off a git top."""
    git = GitSubprocessClient()
    if not git.is_git_root(repo_root):
        return None
    return repo_root / git.git(repo_root, "rev-parse", "--git-path", "hooks")


class HookState(StrEnum):
    """What :func:`hook_state` found at a hook path."""

    CURRENT = "current"  # byte-identical to the shipped hook
    ABSENT = "absent"
    STALE = "stale"  # an earlier shipped version, which refreshing loses nothing of
    DIFFERS = "differs"  # not ours: the operator's own hook
    UNREADABLE = "unreadable"  # a directory, or a file this process cannot open


def hook_state(installed: Path, source: str) -> tuple[HookState, str]:
    """The ONE decision about an installed hook, shared by the installer and HOOKS-DRIFT-1:
    its :class:`HookState` against the shipped ``public/scripts/<source>`` (a retired source is only
    ever stale, never current), with the OS's reason
    when it is unreadable (``shipped-hashes.json`` tells an earlier shipped version, a CRLF
    checkout of it included, from the operator's own)."""
    scripts = workspace_layout.public_scripts_dir()
    try:
        raw = installed.read_bytes()
    except FileNotFoundError:
        return HookState.ABSENT, ""
    except OSError as exc:
        return HookState.UNREADABLE, exc.strerror or ""
    shipped = scripts / source
    if shipped.is_file() and raw == shipped.read_bytes():
        return HookState.CURRENT, ""
    text = platform.decode(raw)
    ours = was_shipped(text, f"scripts/{source}", scripts.parent / "templates")
    return (HookState.STALE if ours else HookState.DIFFERS), ""


#: The suffix a hook that is not the library's is renamed to before a forced install.
_SET_ASIDE = {HookState.UNREADABLE: "unreadable", HookState.DIFFERS: "disabled"}


def install_git_hooks(repo_root: Path, *, force: bool = False) -> list[Path]:
    """Copy every ``INSTALLED_GIT_HOOKS`` row into :func:`git_hooks_dir`; the ONE installer.
    A hook is written when absent or an
    earlier shipped version (:func:`hook_state`), or with *force*, which first sets the
    operator's own hook aside as ``<hook>.disabled`` and one it cannot read as
    ``<hook>.unreadable``, replacing an earlier copy; a shipped version of a
    ``RETIRED_GIT_HOOKS`` row is set aside as ``<hook>.disabled``, which git never runs.
    Without *force* the operator's own hook is left alone (HOOKS-DRIFT-1 names it).
    Returns the paths written or removed; raises NotAGitRepositoryError off a git repo."""
    hooks_dir = git_hooks_dir(repo_root)
    if hooks_dir is None:
        raise NotAGitRepositoryError(
            f"{repo_root} is not a git repository",
            fix=act(
                "agent",
                f"run it on a git repository, or '{platform.git_inline(repo_root, 'init')}'",
            ),
        )
    hooks_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for target, source in workspace_layout.INSTALLED_GIT_HOOKS:
        dest = hooks_dir / target
        state, _ = hook_state(dest, source)
        if force or state in (HookState.ABSENT, HookState.STALE):
            if suffix := _SET_ASIDE.get(state):  # copyfile writes into its target
                platform.replace(dest, dest.with_name(f"{dest.name}.{suffix}"))
            shutil.copyfile(workspace_layout.public_scripts_dir() / source, dest)
            platform.make_executable(dest)
            written.append(dest)
    for target, source in workspace_layout.RETIRED_GIT_HOOKS:
        dest = hooks_dir / target
        if hook_state(dest, source)[0] is HookState.STALE:
            platform.replace(dest, dest.with_name(f"{dest.name}.disabled"))
            written.append(dest)
    return written


class SpecContextService:
    def __init__(
        self,
        context_store: JsonContextStore,
        git_client: GitSubprocessClient,
        workspace_root: Path,
        install_hooks: InstallHooks,
        secret_scan: SecretScan,
        worktree_rows: WorktreeRows = ledger_worktree_rows,
    ) -> None:
        self._worktree_rows = worktree_rows
        self._store = context_store
        self._git = git_client
        self._workspace_root = workspace_root
        self._install_hooks = install_hooks
        self._secret_scan = secret_scan

    def _repos_dir(self) -> Path:
        return self._workspace_root / "repos"

    def _repo_path(self, repo_slug: str) -> Path:
        return self._repos_dir() / repo_slug

    # ------------------------------------------------------------------ create

    def create(
        self,
        main_repo_url: str,
        *,
        name: str | None = None,
        associated_urls: tuple[str, ...] = (),
    ) -> SpecContextProject:
        """Make a context ALIVE from its clone URLs in ONE transactional step.

        Every slug comes from :func:`slug_from_url`; *name* defaults to the main repo's.
        The record is validated first, then each repo is cloned — or adopted when
        ``repos/<slug>`` already holds a checkout whose ``origin`` is that URL — and
        hooked. Any failure removes every directory this call created and writes no
        record, so the corrected command re-runs cleanly. Writes nothing inside a
        repo but the hook.
        """
        main_slug = slug_from_url(main_repo_url)
        ctx = SpecContextProject(
            name=name or main_slug,
            state=ContextState.ALIVE,
            repo_slug=main_slug,
            repo_url=main_repo_url,
            created_at=clock.now_iso(),
            alive_since=clock.now_iso(),
            dead_since=None,
            associated_repos=tuple(AssociatedRepo(slug_from_url(u), u) for u in associated_urls),
        )
        self._validate(ctx)
        created: list[Path] = []
        try:
            for repo in ctx.all_repos():
                dest = self._repo_path(repo.slug)
                if dest.exists():
                    if not self._git.is_git_root(dest) or self._git.remote_url(dest) != repo.url:
                        raise ContextStateError(
                            f"repos/{repo.slug} exists but is not a checkout of {repo.url} — "
                            "move it away or pick another URL."
                        )
                else:
                    self._git.clone(repo.url, dest)
                    created.append(dest)
                self._install_hooks(dest)
        except BaseException:
            for dest in created:
                sweep.rmtree(dest)
            raise
        self._store.save(ctx)
        return ctx

    def register(self, ctx: SpecContextProject) -> SpecContextProject:
        """Insert an already-built record (``init --from``) — validated exactly as
        ``create`` validates, nothing materialized."""
        self._validate(ctx)
        self._store.save(ctx)
        return ctx

    def _validate(self, ctx: SpecContextProject) -> None:
        """The ONE refusal seam every inserted record passes: name and every slug
        allowlisted (``InvalidContextNameError``), name new (``ContextAlreadyExistsError``),
        every slug free — not the main slug repeated, not given twice, not owned by
        another context (``AssociatedRepoConflictError``). Writes nothing."""
        _require_allowlisted("context name", ctx.name)
        if self._store.get(ctx.name) is not None:
            raise ContextAlreadyExistsError(
                f"Context '{ctx.name}' already exists. Use a different name."
            )
        self._refuse_slug(ctx.name, ctx.repo_slug, ctx.repo_url)
        seen: set[str] = set()
        for repo in ctx.associated_repos:
            if repo.slug == ctx.repo_slug:
                raise AssociatedRepoConflictError(
                    f"'{repo.slug}' is context '{ctx.name}''s own main repo slug — it is "
                    "always included via all_repos() and can never also be an associated repo.",
                    fix=act("agent", "drop that --associated-repo URL, the main repo is included"),
                )
            if repo.slug in seen:
                raise AssociatedRepoConflictError(
                    f"associated repo slug '{repo.slug}' given more than once.",
                    fix=act("agent", "pass each --associated-repo URL once"),
                )
            seen.add(repo.slug)
            self._refuse_slug(ctx.name, repo.slug, repo.url)

    # ------------------------------------------------------------------ associated repos

    def _refuse_slug(self, name: str, slug: str, url: str, url_fix: str = "") -> None:
        """Refuse *slug* for *name* unless allowlisted, obtainable and unowned by any other
        context (its main repo or an associated repo): every ``repos/<slug>`` checkout lives
        in the ONE namespace ``alive()`` clones into and ``dead()`` walks and destroys, so
        the two writers into it — ``register`` and ``add_repo`` — guard here. Obtainable
        means a clone *url* or an existing ``repos/<slug>`` checkout ``alive()`` adopts; *url_fix*
        is the calling verb's remedy for a missing one."""
        _require_allowlisted("repo slug", slug)
        checkout = self._repo_path(slug)
        if not url and not (checkout.is_dir() and self._git.is_git_root(checkout)):
            raise RepoUrlMissingError(
                f"'{slug}' has no clone URL and no checkout at repos/{slug} — "
                "'context alive' could never obtain it.",
                fix=url_fix,
            )
        for other in self._store.list_all():
            if other.name == name:
                continue
            if other.repo_slug == slug or any(r.slug == slug for r in other.associated_repos):
                raise AssociatedRepoConflictError(
                    f"'{slug}' is already owned by context '{other.name}' (as its own main "
                    "repo or one of its associated repos). 'repos/<slug>' is a namespace every "
                    f"context shares — registering it on '{name}' too would let "
                    f"'{platform.inline(*cli_words(self._workspace_root, 'context', 'dead', name))}' push "
                    f"and delete '{other.name}''s working "
                    "tree.",
                    fix=act("agent", f"choose a different slug, or coordinate with '{other.name}'"),
                )

    def add_repo(self, name: str, slug: str, repo_url: str = "") -> tuple[SpecContextProject, bool]:
        """Register an associated repo on a context.

        Returns ``(context, was_added)``. Idempotent: re-adding the exact same
        ``slug``/``repo_url`` pair is a no-op success (``was_added=False``, the
        stored context is returned unchanged) — never a duplicate entry. The same
        slug already registered with a *different* URL raises
        ``AssociatedRepoConflictError`` rather than silently overwriting it: this
        method is the ONE way to register an associated repo's URL (one-accessor discipline
        extended to writes), so the recovery path is
        remove-then-add, never a second divergent "update" verb. The context's own
        main repo slug is a no-op (``was_added=False``) — it is already included via
        ``all_repos()``. Nor can a slug already owned by
        ANOTHER context — as that context's main repo or one of its associated
        repos — be registered here: ``repos/<slug>`` is a namespace
        every context shares, and ``dead()`` destroys every repo in
        ``all_repos()`` with no further ownership check, so a slug collision here
        is a live path to destroying a foreign working tree. ``create
        --associated`` (``cli/commands/context.py``) reuses this method verbatim,
        so it inherits the same refusals and the same no-op with no second code path.
        """
        ctx = self.show(name)
        if slug == ctx.repo_slug:  # the main repo is already in all_repos()
            return ctx, False
        add = platform.inline(
            *cli_words(self._workspace_root, "context", "repo", "add", name, slug, "--url")
        )
        self._refuse_slug(
            name, slug, repo_url, act("agent", f"run `{add}` with the repo's clone URL")
        )
        existing = next((r for r in ctx.associated_repos if r.slug == slug), None)
        if existing is not None:
            if existing.url == repo_url:
                return ctx, False
            raise AssociatedRepoConflictError(
                f"Associated repo '{slug}' is already registered on context "
                f"'{name}' with a different URL ({existing.url!r} != "
                f"{repo_url!r}). 'repo add' never overwrites a URL silently — "
                "re-add with the intended URL after removing it.",
                fix=fix_line(self._workspace_root, "context", "repo", "remove", name, slug),
            )
        updated = SpecContextProject(
            name=ctx.name,
            state=ctx.state,
            repo_slug=ctx.repo_slug,
            repo_url=ctx.repo_url,
            created_at=ctx.created_at,
            alive_since=ctx.alive_since,
            dead_since=ctx.dead_since,
            associated_repos=(*ctx.associated_repos, AssociatedRepo(slug=slug, url=repo_url)),
        )
        self._store.update(updated)
        return updated, True

    def remove_repo(self, name: str, slug: str) -> SpecContextProject:
        """Remove an associated repo from a context's registry.

        Registry-only: never touches disk or the git port — an on-disk checkout at
        ``repos/<slug>`` (if any) is left exactly as it was; the CLI layer states
        what it leaves behind. Raises ``ContextNotFoundError`` for an
        unknown context and ``AssociatedRepoNotFoundError`` for a slug that is not
        currently registered — including a second ``remove`` of the same slug,
        which is the loud-failure half of idempotency, not a silent no-op.
        """
        ctx = self.show(name)
        if not any(r.slug == slug for r in ctx.associated_repos):
            raise AssociatedRepoNotFoundError(
                f"Associated repo '{slug}' is not registered on context '{name}'.",
                fix=fix_line(self._workspace_root, "context", "show", name),
            )
        updated = SpecContextProject(
            name=ctx.name,
            state=ctx.state,
            repo_slug=ctx.repo_slug,
            repo_url=ctx.repo_url,
            created_at=ctx.created_at,
            alive_since=ctx.alive_since,
            dead_since=ctx.dead_since,
            associated_repos=tuple(r for r in ctx.associated_repos if r.slug != slug),
        )
        self._store.update(updated)
        return updated

    # ------------------------------------------------------------------ back-fill

    def _backfill_repo_url(self, repo_slug: str, current_url: str) -> str:
        """Return the on-disk ``origin`` URL when the record URL is empty.

        ``alive``/``dead`` back-fill ``repo_url`` from
        ``git remote get-url origin`` when the record's URL is empty and a repo is
        on disk (the repo knows its own remote). Goes exclusively through the
        per-context git-ops port — no raw subprocess in features. Returns the
        existing URL unchanged when it is already set, when no repo is on disk, or
        when the repo has no ``origin`` remote.
        """
        if current_url:
            return current_url
        repo_path = self._repo_path(repo_slug)
        if not repo_path.exists() or not self._git.is_git_root(repo_path):
            return current_url
        try:
            discovered = self._git.remote_url(repo_path)
        except Exception:
            return current_url
        return discovered or current_url

    def _backfilled(self, ctx: SpecContextProject) -> SpecContextProject:
        """*ctx* with EVERY repo's empty URL back-filled from its on-disk origin — the one
        back-fill ``alive`` and ``dead`` share."""
        return replace(
            ctx,
            repo_url=self._backfill_repo_url(ctx.repo_slug, ctx.repo_url),
            associated_repos=tuple(
                AssociatedRepo(slug=r.slug, url=self._backfill_repo_url(r.slug, r.url))
                for r in ctx.associated_repos
            ),
        )

    # ------------------------------------------------------------------ list / show

    def list_all(self) -> list[SpecContextProject]:
        return self._store.list_all()

    def show(self, name: str) -> SpecContextProject:
        ctx = self._store.get(name)
        if ctx is None:
            raise ContextNotFoundError(
                f"Context '{name}' not found.",
                fix=fix_line(self._workspace_root, "context", "list"),
            )
        return ctx

    # ------------------------------------------------------------------ branch resolution

    def repo_live_status(self, repo: AssociatedRepo) -> RepoLiveStatus:
        """THE single branch-resolution implementation.

        `context show` and `context list --json` resolve a repo's on-disk presence and live checked-out
        branch through this ONE method — never a second ad hoc git-subprocess call
        at a CLI or feature boundary.

        A repo that is not cloned, or whose live git query fails, degrades to an absent repo
        with no branch rather than raising — every caller here is a best-effort display surface.
        """
        repo_path = self._repo_path(repo.slug)
        on_disk = repo_path.exists() and self._git.is_git_root(repo_path)
        branch: str | None = None
        if on_disk:
            with contextlib.suppress(Exception):
                branch = self._git.current_branch(repo_path) or None
        return RepoLiveStatus(slug=repo.slug, url=repo.url, on_disk=on_disk, current_branch=branch)

    def repos_live_status(self, ctx: SpecContextProject) -> list[RepoLiveStatus]:
        """Live status for every repo in ``ctx.all_repos()`` (main first, then every
        associated repo in registration order) — the ONE set ``show``/``list``/
        export render for "this context's repos"."""
        return [self.repo_live_status(repo) for repo in ctx.all_repos()]

    # ------------------------------------------------------------------ alive

    def alive(self, name: str) -> SpecContextProject:
        """Transition a context from DEAD to ALIVE; clone every repo in the set if absent.

        Idempotent: calling alive() on an already-ALIVE context is a no-op beyond
        re-confirming every repo is present (no error, no re-clone of anything already
        on disk). Sets alive_since=now and clears dead_since. Concurrent races are
        accepted and surface through git; this operation never acquires a lock.

        Every repo in the set — the main repo first, then each
        associated repo in order (``SpecContextProject.all_repos()``, the one accessor) — is
        cloned if missing and gets the pre-push hook. Only the MAIN repo
        receives checkout and branch tracking. alive() writes no specs and commits
        nothing: the working tree is exactly what the remote holds.
        """
        ctx = self.show(name)
        filled = self._backfilled(ctx)
        for repo in filled.all_repos():
            repo_dest = self._repo_path(repo.slug)
            if not repo_dest.exists():
                if not repo.url:  # a checkout there is adopted, its origin back-filled
                    raise RepoUrlMissingError(
                        f"'{repo.slug}' has no clone URL and no checkout at repos/{repo.slug} "
                        f"— 'context alive {name}' cannot obtain it.",
                        fix=act("agent", f"clone the '{repo.slug}' repository into {repo_dest}"),
                    )
                try:
                    self._git.clone(repo.url, repo_dest)
                except GitCloneError as exc:
                    raise GitSyncError(
                        str(exc), fix=shell_line("git", "ls-remote", repo.url)
                    ) from None
            self._install_hooks(repo_dest)

        if ctx.state == ContextState.ALIVE:  # re-confirm, and keep a back-filled URL
            self._store.update(filled)
            return filled

        repo_path = self._repo_path(ctx.repo_slug)
        flow = self._git.gitflow(repo_path)[0]
        branch = origin_work_branch(repo_path, flow) or flow.integration
        try:
            self._git.checkout(repo_path, branch)
        except GitSyncError as exc:
            retry = platform.inline(*cli_words(self._workspace_root, "context", "alive", name))
            again = platform.inline("git", "-C", str(repo_path), "checkout", branch)
            raise GitSyncError(
                exc.message,
                fix=act("agent", f"run `{again}` and resolve what it prints, then run `{retry}`"),
            ) from None

        ctx_fresh = self.show(name)
        if ctx_fresh.state == ContextState.ALIVE:
            return ctx_fresh
        alive_ctx = replace(
            self._backfilled(ctx_fresh),
            state=ContextState.ALIVE,
            alive_since=clock.now_iso(),
            dead_since=None,
        )
        self._store.update(alive_ctx)

        return alive_ctx

    def refresh_hooks(self) -> None:
        """Install, or refresh a shipped copy of, every ALIVE repo's git hooks (upgrade)."""
        for ctx in self._store.list_all():
            for repo in ctx.all_repos() if ctx.state == ContextState.ALIVE else ():
                with contextlib.suppress(NotAGitRepositoryError):
                    self._install_hooks(self._repo_path(repo.slug))

    # ------------------------------------------------------------------ baseline

    def baseline(self, name: str, *, message: str = "chore: publish the dadaia specs") -> str:
        """Publish the main repo of context *name*, append-only and anchor-first; return its
        work branch, ``""`` when nothing was pushed.
        What of the onboarding paths is uncommitted is committed with HEAD detached
        (born), or on the unborn name renamed to ``<work>``, so that commit advances no
        existing branch; HEAD then is the anchor; ``<work>`` is merged into it and advanced to it by compare-and-swap, then
        origin's start is merged (unrelated histories only onto a root the tool made) and
        ONE atomic push publishes work and the missing gitflow branches. Every later
        refusal leaves HEAD on ``<work>`` holding the anchor, and names it. Uncommitted
        work outside the paths is never committed and git refuses a switch or merge that
        would overwrite it (residual: it rides along onto ``<work>``). Never a forced
        checkout, a reset, a rebase, a force-push or a deletion; the one forced act is
        pointing a role branch origin lacks at its tip, which the push is about to publish
        (residual: it moves such a branch even when another worktree has it checked out)."""
        repo = self._publishable_repo(name)
        git = partial(self._git.git, repo)
        git("fetch", "--prune", "--tags", "origin", "+refs/heads/*:refs/remotes/origin/*")
        refs = git("for-each-ref", "--format=%(refname:lstrip=3)", "refs/remotes/origin")
        heads = [h for h in refs.split() if h != "HEAD"]
        born = self._git.has_commits(repo)
        if born:
            git("switch", "--detach")
        self._git.commit_paths(repo, message, uncommitted_onboarding(self._git, repo))
        anchor = git("rev-parse", "HEAD")
        flow, _ = self._git.gitflow(repo)
        work = work_branch(repo, flow, repo.name)
        try:
            return work if self._publish(name, repo, flow, heads, born, anchor, work) else ""
        except GitSyncError as exc:
            again = fix_line(self._workspace_root, "context", "baseline", name)
            raise GitSyncError(
                f"{exc.message}\nHEAD holds the onboarding commit {anchor}; once the cause above is "
                f"fixed (a refused push: after the amend), publish again: {again}",
                fix=exc.fix,
            ) from exc

    def _publishable_repo(self, name: str) -> Path:
        """The main repo of context *name*, once every refusal that needs no write is past."""
        ctx = self.show(name)
        repo = self._repo_path(ctx.repo_slug)
        if not repo.is_dir() or not self._git.is_git_root(repo):
            raise ContextStateError(
                f"Context '{name}' has no Git repository at '{repo}'.",
                fix=fix_line(self._workspace_root, "context", "alive", name),
            )
        if fix := self._git.identity_fix(repo):
            raise ContextStateError(f"Context '{name}': git identity unknown.", fix=fix)
        rel = "specs/constitution.md"  # on disk and committable ⇒ HEAD holds it after the anchor
        if not (repo / rel).is_file() or not self._git.git(
            repo, "ls-files", "-co", "--exclude-standard", rel
        ):
            raise ContextStateError(
                f"Context '{name}': no committable {rel}.",
                fix=fix_line(self._workspace_root, "specs", "init", "--context", name),
            )
        self._require_publishable(name, repo)
        return repo

    def _publish(
        self,
        name: str,
        repo: Path,
        flow: Gitflow,
        heads: list[str],
        born: bool,
        anchor: str,
        work: str,
    ) -> bool:
        """Put the anchor on *work*, merge origin's start, and push atomically; False when
        there was nothing to push."""
        git = partial(self._git.git, repo)
        if born:
            old = git("for-each-ref", "--format=%(objectname)", f"refs/heads/{work}")
            if old:
                git("merge", "--no-edit", old)
            git("fetch", ".", f"HEAD:refs/heads/{work}")
            git("switch", work)
        else:
            git("branch", "-m", work)
        if heads and flow.principal not in heads:
            self._refuse_principal_absent(name, flow, heads, anchor, work)
        roles = (work, flow.integration, flow.principal)
        if start := next((f"origin/{b}" for b in roles if b in heads), ""):
            roots = git("rev-list", "--max-parents=0", "HEAD").split()
            ours = all(
                all(map(_onboarded, git("ls-tree", "-r", "--name-only", r).split())) for r in roots
            )
            git("merge", "--no-edit", *["--allow-unrelated-histories"] * ours, start)
        at = f"refs/remotes/origin/{flow.principal}" if heads else anchor
        births = [b for b in roles[1:] if b not in heads]
        for b in births:
            git("update-ref", f"refs/heads/{b}", at)
        if not births and not self._git.unpushed(repo):
            return False
        git("push", "--atomic", "-u", "origin", work, *births)
        return True

    def _refuse_principal_absent(
        self, name: str, flow: Gitflow, heads: list[str], anchor: str, work: str
    ) -> None:
        """After the anchor (the gitflow exists only there): one ``specs init`` fix —
        the one origin candidate, else an agent action naming the choice; never a guess."""
        found = [h for h in heads if h != flow.integration and flow.role_of(h) != "work"]
        argv = ("specs", "init", "--context", name, "--principal")
        fix = (
            fix_line(self._workspace_root, *argv, found[0])
            if len(found) == 1
            else act(
                "agent",
                "choose the principal branch origin holds and run "
                f"`{platform.inline(*cli_words(self._workspace_root, *argv))}` with it",
            )
        )
        raise ContextStateError(
            f"Context '{name}': origin holds no principal '{flow.principal}' (origin candidates: "
            f"{', '.join(found) or 'none'}); nothing was pushed, HEAD is on '{work}' at the "
            f"onboarding commit {anchor}.",
            fix=fix,
        )

    def _require_publishable(self, name: str, repo: Path) -> None:
        """Refuse, before any write, a secret in an untracked onboarding file the publish
        would commit — fix: the publish again, once the operator removed each value."""
        rels = [r for r in self._git.list_untracked(repo) if _onboarded(r)]
        if flagged := self._secret_scan(repo, rels):
            report = "\n".join(f"  {rel}: {hit}" for rel, hit in flagged.items())
            raise DeadSecretFoundError(
                f"Context '{name}': secret scan blocked the publish (values redacted) — "
                f"remove each value, then publish again:\n{report}",
                fix=fix_line(self._workspace_root, "context", "baseline", name),
            )

    # ------------------------------------------------------------------ dead

    def _dead_preflight(self, name: str, ctx: SpecContextProject) -> None:
        """Refuse, before any repo of the set is touched, what dead() would lose:
        no origin URL, a dirty checkout (dead never commits), unpushed branches or
        a linked worktree, unpushed commits on a HEAD off the work branch. Every refusal
        names its repo."""
        main_repo = self._repo_path(ctx.repo_slug)
        rows = self._worktree_rows(self._workspace_root, {r.slug for r in ctx.all_repos()})
        for repo in ctx.all_repos():
            self._refuse_unsafe_repo(name, repo, main_repo, rows)

    def _refuse_unsafe_repo(
        self,
        name: str,
        repo: AssociatedRepo,
        main_repo: Path,
        rows: tuple[list[dict[str, Any]], str, str],
    ) -> None:
        """Refuse what dead() would lose in *repo*; *rows* is `_worktree_rows`' answer."""
        trees, failed, refix = rows
        slug, path = repo.slug, self._repo_path(repo.slug)
        lead = f"Context '{name}': repo '{slug}'"
        if path.exists() and not repo.url:
            raise RepoUrlMissingError(
                f"{lead} has no clone URL (no origin remote) — removing it would leave "
                "nothing 'context alive' could clone back. Nothing was touched.",
                fix=act("agent", f"add the clone URL of {path} as its origin remote"),
            )
        if not (path.exists() and self._git.is_git_root(path)):
            return
        if dirty := self._git.dirty_paths(path):
            raise DeadReviewRequiredError(
                f"{lead} has {len(dirty)} uncommitted change(s); dead never "
                "commits. Nothing was touched.",
                fix=act(
                    "agent",
                    "move " + ", ".join(str(path / rel) for rel in dirty) + " into a worktree",
                ),
            )
        held = [
            r for r in trees if r["repo"] == slug and r["exit"] and r.get("state") != "paused"
        ]  # the owner's exits
        lost = [refix] if failed else [r["exit"] for r in held]
        lost += self._git.unrecoverable(path)
        if tree := sweep.linked_worktree(self._workspace_root, path):
            move = platform.git_inline(_worktree_git_dir(tree), "worktree", "move", str(tree))
            lost.append(
                act("agent", f"choose a directory to keep {tree} in and run `{move}` with it")
            )
        if lost:
            raise DeadUnpushedCommitsError(
                f"{lead} holds {len(lost)} worktree(s) or unpushed branch(es) dead() would "
                f"lose{f' ({failed})' if failed else ''}. Nothing was "
                "touched.",
                fix=lost[0],
            )
        if self._git.has_commits(path) and self._git.unpushed(path):
            self._refuse_off_work(lead, path, main_repo)

    def _refuse_off_work(self, lead: str, path: Path, main_repo: Path) -> None:
        """Refuse unpushed commits on a HEAD off the work branch."""
        flow, _ = self._git.gitflow(path, main_repo)
        branch = self._git.current_branch(path)
        if flow.role_of(branch) != "work":
            work = work_branch(path, flow, main_repo.name)
            cut = self._git.git(path, "for-each-ref", "--format=%(refname)", f"refs/heads/{work}")
            raise DeadReviewRequiredError(
                f"{lead} is on '{branch or 'a detached HEAD'}', which the gitflow never "
                "pushes directly — dead() would push its unpushed commits there. "
                "Nothing was touched.",
                fix=git_line(path, *(("switch",) if cut else ("checkout", "-b")), work),
            )

    def dead(self, name: str) -> SpecContextProject:
        """ALIVE -> DEAD over the whole set: back-fill every URL from origin,
        preflight every repo mutating nothing, then a fast-forward push of
        what is committed, through the pre-push hook, and hold each repo. It never commits.
        Races surface through git."""
        ctx = self.show(name)
        if ctx.state != ContextState.ALIVE:
            raise ContextStateError(
                f"Context '{name}' is not ALIVE. It cannot be made DEAD.",
                fix=fix_line(self._workspace_root, "context", "alive", name),
            )
        ctx = self._backfilled(ctx)
        repo_paths = [(repo.slug, self._repo_path(repo.slug)) for repo in ctx.all_repos()]
        self._dead_preflight(name, ctx)

        # Phase 2 — sync every repo, then hold every repo: a push's gate reads the main
        # repo's gitflow, so no repo is held before all are pushed. NO-LOCKS races.
        present = [(slug, path) for slug, path in repo_paths if path.exists()]
        for slug, repo_path in present:
            # An unborn clone reaching here is clean (Phase 1); a born one has a remote.
            if self._git.is_git_root(repo_path) and self._git.has_commits(repo_path):
                try:
                    self._git.push(repo_path)
                except GitSyncError as exc:
                    lead = f"Git sync failed for context '{name}' repo '{slug}'; nothing was removed.\n"
                    raise GitSyncError(f"{lead}{exc.message}", fix=exc.fix) from exc
        for slug, repo_path in present:
            done = sweep.hold(self._workspace_root, repo_path, f"repos/{slug}")
            if isinstance(done, sweep.Skipped):  # the refusal, not success: nothing to hold is fine
                again = platform.inline(*cli_words(self._workspace_root, "context", "dead", name))
                raise ContextStateError(
                    f"Context '{name}' stays ALIVE: {done}",
                    fix=act("agent", f"free {repo_path} for the move, then run `{again}`"),
                )

        dead_ctx = SpecContextProject(
            name=ctx.name,
            state=ContextState.DEAD,
            repo_slug=ctx.repo_slug,
            repo_url=ctx.repo_url,
            created_at=ctx.created_at,
            alive_since=None,
            dead_since=clock.now_iso(),
            associated_repos=ctx.associated_repos,
        )
        self._store.update(dead_ctx)

        return dead_ctx

    # ------------------------------------------------------------------ delete

    def delete(self, name: str) -> None:
        ctx = self.show(name)
        if ctx.state == ContextState.ALIVE:
            raise ContextStateError(
                f"Context '{name}' is active.",
                fix=fix_line(self._workspace_root, "context", "dead", name),
            )
        rows, failed, refix = self._worktree_rows(
            self._workspace_root, {r.slug for r in ctx.all_repos()}
        )
        if failed:
            raise ContextStateError(
                f"Context '{name}': {failed}; delete cannot see paused trees.", fix=refix
            )
        if paused := [r for r in rows if r.get("state") == "paused"]:
            raise ContextStateError(
                f"Context '{name}': {paused[0]['path']} is paused; delete would orphan its bundle.",
                fix=paused[0]["exit"],
            )
        self._store.delete(name)
        # A session record pointing at a deleted context degrades to unbound via the
        # resolver's own existence check (core.invocation._context_registered); there is
        # no marker artifact to clean up.
