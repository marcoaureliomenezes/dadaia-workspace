"""Branch policy — the project gitflow read by role; zero I/O.

Also home of :class:`Decision`, the outcome every chokepoint gate returns (this module
has no internal-package dependency, so siblings import it from here)."""

from __future__ import annotations

from dataclasses import dataclass

from dadaia_workspace.core import platform
from dadaia_workspace.core.cli_line import cli_words, git_line, spell_fix
from dadaia_workspace.core.gitflow import Gitflow
from dadaia_workspace.core.models.git_scan import SHA_SHAPE_RE, is_zero_sha
from dadaia_workspace.core.platform import act

__all__ = [
    "Decision",
    "GateFixes",
    "PushRef",
    "check_branch_policy",
    "parse_push_stdin",
]


@dataclass(frozen=True)
class Decision:
    """``allowed`` keys the hook's exit code; ``warn`` is advisory, never blocks; *listed* are
    the paths a refusal names (a commit message is listed as such): what its remedy may touch; *messages* are the shas of the commits whose message it lists."""

    allowed: bool
    message: str = ""
    warn: str | None = None
    listed: frozenset[str] = frozenset()
    messages: frozenset[str] = frozenset()


@dataclass(frozen=True)
class PushRef:
    """One pre-push stdin line ``<local-ref> <local-sha> <remote-ref> <remote-sha>``;
    the gate keys on ``local_sha`` (never HEAD), zero meaning a deletion."""

    local_ref: str
    local_sha: str
    remote_ref: str
    remote_sha: str

    @property
    def is_deletion(self) -> bool:
        return is_zero_sha(self.local_sha) or not self.local_sha

    @property
    def is_tag(self) -> bool:
        return self.remote_ref.startswith("refs/tags/")


def parse_push_stdin(stdin_text: str) -> tuple[list[PushRef], int]:
    """Rows plus a malformed-line count (not four fields, or a non-sha-shaped sha —
    an option-shaped sha included); the gate fails closed on any malformed line."""
    refs: list[PushRef] = []
    malformed = 0
    for raw in stdin_text.split("\n"):
        line = raw.strip()
        if not line:
            continue
        parts = line.split(" ")
        if len(parts) != 4:
            malformed += 1
            continue
        local_ref, local_sha, remote_ref, remote_sha = parts
        if not (SHA_SHAPE_RE.match(local_sha) and SHA_SHAPE_RE.match(remote_sha)):
            malformed += 1
            continue
        refs.append(PushRef(local_ref, local_sha, remote_ref, remote_sha))
    return refs, malformed


HEADS_PREFIX = "refs/heads/"

#: Where the project gitflow is stated — every refusal points there.
_LAW = "project gitflow: specs/constitution.md"


@dataclass(frozen=True)
class GateFixes:
    """What a fix line names: the repo (``git -C``), the live work branch, and
    HEAD's branch (``""``: detached)."""

    repo: str
    work: str = ""
    head: str = ""


def _pushable(branch: str) -> bool:
    """The worktree grammar's one answer (its owner, through the one loader), loaded only
    for a branch the gitflow does not already name."""
    from dadaia_workspace.infrastructure.ledger_scripts import load_owner

    return bool(load_owner("dd-gitflow-default", "_worktree_names").pushable(branch))


def _blocked(text: str, fix: str) -> Decision:
    """One refusal with one single-command fix (no ``&&``: Windows PowerShell 5.1)."""
    return Decision(
        allowed=False, message=f"[pre-push] BLOCKED: {text} ({_LAW}).\n{spell_fix(fix)}"
    )


def _refuse_branch(ref: PushRef, gitflow: Gitflow, fixes: GateFixes) -> Decision:
    """Actionable refusal for a ref outside the gitflow (not a branch head, or unpushable)."""
    return _blocked(
        f"ref '{ref.local_ref}' is outside the gitflow — principal '{gitflow.principal}', "
        f"integration '{gitflow.integration}', work '{fixes.work}'; the pushable branches are "
        "dd-gitflow-default's branch contract (§2a), and work reaches them through a tree: a wt/ "
        "tree lands by `worktree merge` into its parent, never a raw merge",
        act(
            "agent",
            f"land the work with {platform.inline(*cli_words(None, 'worktree', 'merge'))} on its "
            f"tree (see {platform.inline(*cli_words(None, 'worktree', 'list'))}), or open one "
            f"with {platform.inline(*cli_words(None, 'worktree', 'new'))}",
        ),
    )


def check_branch_policy(refs: list[PushRef], gitflow: Gitflow, fixes: GateFixes) -> Decision | None:
    """The first refusal, or ``None``: each ref is a gitflow role branch, or a pushable work or
    job branch, pushed from the same-named local head."""
    for ref in refs:
        if not ref.remote_ref.startswith(HEADS_PREFIX):
            return _refuse_branch(ref, gitflow, fixes)
        branch = ref.remote_ref[len(HEADS_PREFIX) :]
        role = gitflow.role_of(branch)
        if role is None and not _pushable(branch):
            return _refuse_branch(ref, gitflow, fixes)
        if not ref.local_ref.startswith(HEADS_PREFIX):
            return _refuse_branch(ref, gitflow, fixes)
        if ref.local_ref != ref.remote_ref:
            return _blocked(
                f"refspec aims '{ref.local_ref}' at remote '{ref.remote_ref}' — only "
                f"refs/heads/{branch} → refs/heads/{branch} is pushable: name the local "
                "branch as the remote one, then push it",
                git_line(fixes.repo, "branch", "-m", ref.local_ref[len(HEADS_PREFIX) :], branch),
            )
    return None
