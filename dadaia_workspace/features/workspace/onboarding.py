"""The onboarding step list — the one next-step derivation.

``STEPS`` is ordered: ``context`` (no ALIVE context), ``constitution`` (frontmatter
unparseable), ``specs`` (3a), ``bind`` (a resolvable session is unbound; the steps before it
need no binding), ``first-pass`` (3b), ``publish`` (3c). Every predicate reads real state —
files, git, the session registry — never a stamp, and no network. One context is judged: the focus,
else the only one in *trees* (every ALIVE name -> its ``specs/`` dir; the caller's read).
``doctor``, ``init``, ``context create`` and SessionStart all print :meth:`Step.text`.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path

from dadaia_workspace.core import platform, workspace_layout
from dadaia_workspace.core.cli_line import cli_words, fix_line, spell_fix
from dadaia_workspace.core.exceptions import DadaiaError
from dadaia_workspace.core.fixed_sections import strip_fixed_sections
from dadaia_workspace.core.gitflow import constitution_problem
from dadaia_workspace.core.platform import act
from dadaia_workspace.core.specs_version import state
from dadaia_workspace.core.template_history import was_shipped
from dadaia_workspace.infrastructure.git_subprocess import GitSubprocessClient
from dadaia_workspace.infrastructure.ledger_scripts import load_owner

CODE = "ONBOARDING"
_INDEX = "product/index.md"
_STUBS = ("ARCHITECTURE.md", "QUALITY.md", _INDEX)
# Lines only the library wrote into a photo page: the generated catalogue's header and separator
# (0.1.4 to 0.5.0), an empty render, and the 0.1.4 to 0.4.6 scaffold's placeholder row.
_GENERATED_HEADER = ("| slug | title | tldr |", "|------|-------|------|")
_GENERATED_LINES = (
    "_No features found._",
    "| placeholder | placeholder | Placeholder — substituir pela primeira feature real do projeto. |",
)


@dataclass(frozen=True)
class Step:
    """One pending onboarding step: its id, kind, why it is pending and its one fix line."""

    id: str
    kind: str
    reason: str
    command: str

    def text(self) -> str:
        return f"Next ({self.kind} step {self.id}): {self.reason}\n{spell_fix(self.command)}"


def _step(step_id: str, reason: str, fix: str) -> Step:
    """The step whose kind is its fix line's: an act's own kind, else a command."""
    return Step(step_id, platform.act_kind(fix) or "command", reason, fix)


@dataclass(frozen=True)
class _Ctx:
    root: Path
    name: str
    specs: Path
    bound: bool | None
    refusal: tuple[str, str] | None = None


def specs_ready(specs_dir: Path) -> bool:
    return state(specs_dir)[0] == "canonical"


def tree_step(specs_dir: Path) -> Step | None:
    """The next step of a tree taken by its path, or ``None`` when it is canonical."""
    kind, fix = state(specs_dir)
    if fix is None:
        return None
    step_id = "constitution" if kind == "malformed" else "specs"
    return _step(step_id, f"specs tree {specs_dir} is {kind}", fix)


def _constitution_reason(c: _Ctx) -> str | None:
    problem = constitution_problem(c.specs)
    return problem[0] if problem else None


def _unbound(c: _Ctx) -> str | None:
    why = c.refusal[0] if c.refusal else "this session has no context binding"
    return why if c.bound is False else None


def _generated_catalogue(text: str) -> bool:
    lines = [line.strip() for line in text.splitlines()]
    header = any(tuple(lines[i : i + 2]) == _GENERATED_HEADER for i in range(len(lines)))
    return header or any(line in _GENERATED_LINES for line in lines)


def _first_pass(c: _Ctx) -> tuple[list[str], bool]:
    """The pending first-pass files, and whether the photo page is the generated catalogue
    and the only pending file."""
    templates = workspace_layout.public_scripts_dir().parent / "templates"
    pending = []
    generated = False
    for name in _STUBS:
        path = c.specs / "memory" / name
        text = platform.read_text(path) if path.is_file() else ""
        if name == _INDEX and _generated_catalogue(text):
            pending.append(str(path))
            generated = True
        elif not text or was_shipped(
            strip_fixed_sections(text), f"scaffold/memory/{name}", templates
        ):
            pending.append(str(path))
    drift = load_owner("dd-bug-resolution", "_memory_drift")
    try:
        atoms = bool(drift.atoms(c.specs))
    except drift.Refusal:
        atoms = False
    listed = pending if atoms else [*pending, f"{c.specs / 'memory' / 'product'} (no atom)"]
    return listed, generated and listed == [str(c.specs / "memory" / _INDEX)]


def _first_pass_pending(c: _Ctx) -> str | None:
    pending, generated = _first_pass(c)
    if not pending:
        return None
    if generated:
        return f"'{c.name}' memory holds the old generated catalogue in product/index.md"
    return f"'{c.name}' memory holds no audited content"


def _first_pass_fix(c: _Ctx) -> str:
    """The first-pass act; raises the refusal when the work version cannot be read."""
    pending, generated = _first_pass(c)
    repo = c.specs.parent
    version = GitSubprocessClient().work_version(repo)
    lane = platform.inline(
        *cli_words(c.root, "worktree", "new", repo.name, f"{version}/wt-backlog-first-pass")
    )
    if generated:
        rewrite = f"then rewrite {c.specs / 'memory' / _INDEX} in the shape of the scaffold's page"
        return act("agent", f"open the lane {lane}, {rewrite}")
    return act(
        "agent",
        f"open the lane {lane}, then run the dd-audit-project first pass in it — {', '.join(pending)}",
    )


_Pending = Callable[[_Ctx], str | None]
#: (id, pending -> reason | None, fix). The ``context`` step is derived in
#: :func:`next_step` — it is the one step with no context to judge.
STEPS: tuple[tuple[str, _Pending, Callable[[_Ctx], str]], ...] = (
    (
        "constitution",
        _constitution_reason,
        lambda c: str(state(c.specs)[1]),
    ),
    (
        "specs",
        lambda c: None if specs_ready(c.specs) else f"'{c.name}' specs tree is {state(c.specs)[0]}",
        lambda c: str(state(c.specs, root=c.root, context=c.name)[1]),
    ),
    (
        "bind",
        _unbound,
        lambda c: c.refusal[1] if c.refusal else fix_line(c.root, "context", "bind", c.name),
    ),
    (
        "first-pass",
        _first_pass_pending,
        _first_pass_fix,
    ),
    (
        "publish",
        lambda c: (
            None
            if GitSubprocessClient().published(c.specs.parent)
            else f"'{c.name}' specs are on no remote branch"
        ),
        lambda c: fix_line(c.root, "context", "baseline", c.name),
    ),
)
STEP_IDS = ("context", *(step[0] for step in STEPS))


def next_step(
    root: Path,
    trees: Mapping[str, Path],
    focus: str | None = None,
    bound: bool | None = None,
    refusal: tuple[str, str] | None = None,
) -> Step | None:
    """The judged context's first pending step, or ``None``; *bound* is
    whether the caller's session is bound (``None``: no identity, so no ``bind`` step) and
    *refusal* the ``(message, fix)`` a pending ``bind`` prints instead of ``context bind`` (a
    refused bind); a step's kind follows its fix line."""
    if not trees:
        create = act(
            "agent",
            f"run {platform.inline(*cli_words(root, 'context', 'create'))} with a context name "
            "and --main-repo set to the main repo's clone URL",
        )
        return _step("context", "no ALIVE Spec Context — create one", create)
    if focus is None and len(trees) == 1:
        focus = next(iter(trees))
    if focus is None or focus not in trees:
        return None
    c = _Ctx(root, focus, trees[focus], bound, refusal)
    for step_id, pending, fix in STEPS:
        try:
            if (reason := pending(c)) is not None:
                return _step(step_id, reason, fix(c))
        except DadaiaError as refused:  # a step that cannot judge or name its act
            return _step(step_id, refused.message, refused.fix)
    return None
