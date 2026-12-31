"""``dadaia specs upgrade`` orchestration.

Sequence: read the tree through ``specs_version.state`` -- an absent, malformed or
foreign tree raises :class:`UpgradeRefused` carrying that state's fix, without touching
the filesystem; an upgradable or canonical tree walks the hops (the flat candidate documents, the
empty ``_ideas/``, the retired status tokens, ``TECHSTACK.md``, ``catalog.json``), and only an
upgradable one is re-stamped. Every other repair is the doctor's, run by the ``specs upgrade`` verb.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from dadaia_workspace.core import platform
from dadaia_workspace.core import specs_version as _version
from dadaia_workspace.core.atomic_write import atomic_write, refuse_linked_dirs, refuse_symlink
from dadaia_workspace.core.cli_line import cli_words
from dadaia_workspace.core.exceptions import DadaiaError
from dadaia_workspace.core.frontmatter import split
from dadaia_workspace.core.gitflow import (
    candidate_dir,
    constitution_path,
    merge_frontmatter,
    next_candidate,
)
from dadaia_workspace.core.platform import act
from dadaia_workspace.core.release_state import RELEASE_ID_RE
from dadaia_workspace.core.skill_owner import load_owner
from dadaia_workspace.core.workspace_layout import CANDIDATE_DOCUMENTS

_grammar = load_owner("dd-bug-resolution", "_grammar")
APPROVED, DRAFT, IN_REVIEW = _grammar.APPROVED, _grammar.DRAFT, _grammar.IN_REVIEW


class UpgradeRefused(DadaiaError):
    """The tree cannot be upgraded; nothing was written. ``fix`` is its one remedy line."""


@dataclass
class UpgradeResult:
    """Outcome of an upgrade run."""

    #: True when the constitution was (or, dry-run, would be) re-stamped to ``to_version``.
    stamped: bool
    to_version: int
    dry_run: bool
    no_op: bool = False
    #: Empty ``releases/_ideas/`` dirs removed (planned-only when ``dry_run``).
    ideas_removed: list[Path] = field(default_factory=list)
    #: Live-release trio documents whose retired Portuguese status token was rewritten
    #: to the English vocabulary (planned-only when ``dry_run``).
    status_rewritten: list[Path] = field(default_factory=list)
    #: ``memory/TECHSTACK.md`` folded into ``ARCHITECTURE.md``'s ``## Tech Stack``
    #: section and deleted (planned-only when ``dry_run``).
    tech_stack_folded: list[Path] = field(default_factory=list)
    #: A flat live trio moved into the next ``rc-<N>/``.
    trio_folded: list[Path] = field(default_factory=list)
    #: The retired ``memory/product/catalog.json``, removed (planned-only when ``dry_run``).
    catalog_removed: list[Path] = field(default_factory=list)


def upgrade(
    specs_dir: Path, *, remove: Callable[[Path], object], dry_run: bool = False
) -> UpgradeResult:
    """Upgrade ``specs/`` to :data:`CANONICAL_SPECS_VERSION`, the one target. Every
    delete goes through *remove* — the caller's one guarded deleter (``sweep.remove``).

    Raises :class:`UpgradeRefused`, before any write, for a tree ``state`` does not call
    upgradable or canonical, or one still organised two-tier; ``SymlinkRefusedError``,
    before any write, for one holding a linked directory.
    """
    kind, fix = _version.state(specs_dir)
    if kind not in ("upgradable", "canonical"):
        raise UpgradeRefused(f"specs tree {specs_dir} is {kind}; nothing written.", fix or "")
    refuse_linked_dirs(specs_dir)
    goal = _version.CANONICAL_SPECS_VERSION
    architecture = specs_dir / "memory" / "ARCHITECTURE.md"
    if architecture.is_file() and _RETIRED_PART_HEADING in platform.read_text(architecture):
        raise UpgradeRefused(
            f"{architecture} is two-tier ({_RETIRED_PART_HEADING!r}): nowhere safe to fold into.",
            act(
                "agent",
                "rewrite its headings as ## Principles / ## Tech Stack / "
                f"## Structure, then re-run `{platform.inline(*cli_words(None, 'specs', 'upgrade', '--specs-dir', str(specs_dir)))}`.",
            ),
        )

    # The plan judges every link the run would write through, so both runs refuse alike.
    for path in [constitution_path(specs_dir)] if kind == "upgradable" else []:
        refuse_symlink(path)
    for path in [architecture] if plan_tech_stack_fold(specs_dir) else []:
        refuse_symlink(path)

    if dry_run:
        trio = [source for source, _ in plan_flat_trio_fold(specs_dir)]
        removed = plan_empty_ideas_dir(specs_dir)
        restated = plan_status_token_rewrites(specs_dir)
        folded = plan_tech_stack_fold(specs_dir)
        catalogs = plan_catalog_removal(specs_dir)
    else:
        trio = fold_flat_trio(specs_dir)
        removed = remove_empty_ideas_dir(specs_dir, remove)
        restated = rewrite_status_tokens(specs_dir)
        folded = fold_tech_stack(specs_dir, remove)
        catalogs = [path for path in plan_catalog_removal(specs_dir) if remove(path)]
        if kind == "upgradable":
            merge_frontmatter(specs_dir, specs_pattern_version=goal)
    return UpgradeResult(
        stamped=kind == "upgradable",
        to_version=goal,
        dry_run=dry_run,
        no_op=kind == "canonical" and not (removed or restated or folded or trio or catalogs),
        ideas_removed=removed,
        status_rewritten=restated,
        tech_stack_folded=folded,
        trio_folded=trio,
        catalog_removed=catalogs,
    )


def _release_dirs(specs_dir: Path) -> list[Path]:
    releases = specs_dir / "releases"
    dirs = releases.iterdir() if releases.is_dir() else iter(())
    return sorted(d for d in dirs if d.is_dir() and RELEASE_ID_RE.match(d.name))


def plan_flat_trio_fold(specs_dir: Path) -> list[tuple[Path, Path]]:
    """Each candidate document still flat at a release root, and the ``rc-<N+1>/`` path
    it moves to. Judged by shape, not by the state file's name."""
    return [
        (d / name, next_candidate(d) / name)
        for d in _release_dirs(specs_dir)
        for name in CANDIDATE_DOCUMENTS
        if (d / name).is_file()
    ]


def fold_flat_trio(specs_dir: Path) -> list[Path]:
    """Move the flat trio, verbatim, into the next ``rc-<N>/`` — the 8 -> 9 hop; a closed
    candidate folder is never touched."""
    planned = plan_flat_trio_fold(specs_dir)
    for source, target in planned:
        target.parent.mkdir(exist_ok=True)
        platform.replace(source, target)
    return [source for source, _ in planned]


#: The section ``TECHSTACK.md``'s body goes into; ``ARCHITECTURE.md``'s existing sections
#: keep their order and their anchors.
_TECH_STACK_HEADING = "## Tech Stack"

#: The retired two-tier shape: a fold appended to it lands outside both parts, so
#: :func:`upgrade` refuses the tree whole.
_RETIRED_PART_HEADING = "## Part 1 — Principles"


def plan_tech_stack_fold(specs_dir: Path) -> list[Path]:
    """``memory/TECHSTACK.md``, when it exists and ``ARCHITECTURE.md`` can absorb it."""
    tech = specs_dir / "memory" / "TECHSTACK.md"
    architecture = specs_dir / "memory" / "ARCHITECTURE.md"
    return [tech] if tech.is_file() and architecture.is_file() else []


def fold_tech_stack(specs_dir: Path, remove: Callable[[Path], object]) -> list[Path]:
    """Append ``TECHSTACK.md``'s body to ``ARCHITECTURE.md``'s ``## Tech Stack`` section,
    then delete the file.

    The body is everything after the document's own H1/frontmatter title block, taken
    verbatim: the hop moves a consumer's authored text, it never rewrites it. A refused
    delete restores ``ARCHITECTURE.md``: the fold lands whole or not at all.
    """
    return [tech for tech in plan_tech_stack_fold(specs_dir) if _fold(tech, remove)]


def _fold(tech: Path, remove: Callable[[Path], object]) -> bool:
    architecture = tech.parent / "ARCHITECTURE.md"
    body = _tech_stack_body(platform.read_text(tech))
    original = platform.read_text(architecture)
    atomic_write(architecture, _with_tech_stack(original, body))
    folded = False
    try:
        folded = bool(remove(tech))
    finally:
        if not folded:  # refused, a no-op or raised: the fold lands whole or not at all
            atomic_write(architecture, original)
    return folded


def _with_tech_stack(text: str, body: str) -> str:
    """*text* with *body* at the end of its ``## Tech Stack`` section; without one, under a new
    heading at the end of *text*."""
    heading = re.search(r"^##[ \t]+Tech Stack[ \t]*$", text, re.MULTILINE)
    if heading is None:
        return f"{text.rstrip(chr(10))}\n\n{_TECH_STACK_HEADING}\n\n{body}\n"
    following = re.compile(r"^## ", re.MULTILINE).search(text, heading.end())
    at = len(text[: following.start() if following else None].rstrip("\n"))
    return f"{text[:at]}\n\n{body}{text[at:]}"


def _tech_stack_body(text: str) -> str:
    """*text* minus its YAML frontmatter and its leading ``# `` title line."""
    parts = split(text)
    lines = (parts[1] if parts else text).splitlines()
    while lines and (not lines[0].strip() or lines[0].startswith("# ")):
        lines.pop(0)
    return "\n".join(lines).strip()


def plan_catalog_removal(specs_dir: Path) -> list[Path]:
    """The retired ``memory/product/catalog.json``, when it is still there."""
    catalog = specs_dir / "memory" / "product" / "catalog.json"
    return [catalog] if catalog.is_file() else []


def plan_empty_ideas_dir(specs_dir: Path) -> list[Path]:
    """``specs/releases/_ideas/`` is not part of the canon: a live tree whose
    ``_ideas/`` holds nothing but the scaffolded ``AGENTS.md`` is repaired losslessly."""
    ideas = specs_dir / "releases" / "_ideas"
    if not ideas.is_dir():
        return []
    entries = [p.name for p in ideas.iterdir()]
    return [ideas] if entries in ([], ["AGENTS.md"]) else []


def remove_empty_ideas_dir(specs_dir: Path, remove: Callable[[Path], object]) -> list[Path]:
    return [ideas for ideas in plan_empty_ideas_dir(specs_dir) if remove(ideas)]


#: The retired Portuguese status tokens mapped onto the one English vocabulary
#: (the kernel's ``_grammar``). A tree is migrated ONCE, here — nothing downstream
#: keeps a compatibility spelling, so the doctor keeps exactly one rule.
_RETIRED_STATUS_TOKENS = {
    "Aprovado": APPROVED,
    "Em revisão": IN_REVIEW,
    "Em revisao": IN_REVIEW,
    "Rascunho": DRAFT,
}


def _live_trio_documents(specs_dir: Path) -> list[tuple[Path, Path]]:
    """(where the text is read, where it lands after the fold) for each release's live
    candidate — the rewrite touches only a ``**Status:**`` line. A closed ``rc-<N>/`` and
    ``releases/_archive/`` are history, never rewritten."""
    moves = plan_flat_trio_fold(specs_dir)
    folded = {source.parent for source, _ in moves}
    live = [candidate_dir(d) for d in _release_dirs(specs_dir) if d not in folded]
    return moves + [(p, p) for c in live if c for p in sorted(c.glob("*.md"))]


def plan_status_token_rewrites(specs_dir: Path) -> list[Path]:
    """Live trio documents still declaring a retired Portuguese status token."""
    return [
        target
        for source, target in _live_trio_documents(specs_dir)
        if _rewrite_status_line(text := platform.read_text(source)) != text
    ]


def rewrite_status_tokens(specs_dir: Path) -> list[Path]:
    """Rewrite the planned set in place, returning what was rewritten."""
    rewritten = plan_status_token_rewrites(specs_dir)
    for path in rewritten:
        text = platform.read_text(path)
        atomic_write(path, _rewrite_status_line(text))
    return rewritten


def _rewrite_status_line(text: str) -> str:
    """Translate the owner's one ``**Status:**`` declaration (``STATUS_RE``), and nothing else."""
    rewritten: str = _grammar.STATUS_RE.sub(
        lambda m: m[0].replace(m[1], _RETIRED_STATUS_TOKENS.get(m[1], m[1])), text, count=1
    )
    return rewritten
