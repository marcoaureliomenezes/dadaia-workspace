"""Memory validator: required atoms (SPEC-DOC-002), placeholders, fixed law sections,
LINT-1 atom lint, MEM-DRIFT-2 citations.
Leaf-only: imports the shared leaves + core, never a sibling validator."""

from __future__ import annotations

import re
from collections.abc import Callable, Collection
from contextlib import suppress
from functools import partial
from pathlib import Path

from dadaia_workspace.core import platform
from dadaia_workspace.core.atomic_write import atomic_write
from dadaia_workspace.core.cli_line import materialize_line, reinstall_fix
from dadaia_workspace.core.doctor_rules import SectionFinding
from dadaia_workspace.core.fixed_sections import drop_fixed_section
from dadaia_workspace.core.platform import act
from dadaia_workspace.features.specs import citations, memory_canon, memory_lint
from dadaia_workspace.features.specs.canon import default_public_dir, is_canon_path
from dadaia_workspace.features.specs.doctor_types import Severity, finding_path, specs_finding

TOPLEVEL_MEMORY_FILES = memory_canon.MEMORY_TOPLEVEL_FILES
PRODUCT_INDEX_REL = "product/index.md"
_RETIRED = ("memory/ARCHITECTURE.md", "adr-list")  # a block the library renders no more
_PLACEHOLDER_TOKENS = ("SLUG_PLACEHOLDER", "TITLE_PLACEHOLDER", "RELEASE_PLACEHOLDER")
_MD_HEADING_RE = re.compile(r"^#{1,6}\s+\S", re.MULTILINE)


def _read_or_empty(path: Path) -> str:
    try:
        return platform.read_text(path)
    except OSError:
        return ""  # never flag, never delete on uncertainty


def _token_fields(path: Path) -> list[str]:
    """The frontmatter fields of *path* whose value is a template token; a mention in prose or
    a fixed section, and a top-level canon file, hold none."""
    if path.name in TOPLEVEL_MEMORY_FILES:
        return []
    fm, _body, _problem = memory_canon.parse_atom(_read_or_empty(path))
    return [key for key, value in (fm or {}).items() if value in _PLACEHOLDER_TOKENS]


def is_placeholder_atom(path: Path) -> bool:
    """True when *path* is an atom whose slug and title are both unfilled template tokens;
    a mention in prose or a fixed section, and a top-level canon file, never is."""
    return {"slug", "title"} <= set(_token_fields(path))


def _has_heading(path: Path) -> bool:
    """An ATX heading in the atom's body — its whole text when the frontmatter does not parse."""
    content = platform.read_text(path)
    fm, body, _problem = memory_canon.parse_atom(content)
    return bool(_MD_HEADING_RE.search(body if fm is not None else content))


class MemoryValidator:
    def __init__(self, specs_dir: Path) -> None:
        self.specs_dir = specs_dir

    def check_placeholder_atoms(self) -> list[SectionFinding]:
        """MEM-PLACEHOLDER-1: atoms with a template token field; report only, never fixed."""
        mem_dir = self.specs_dir / "memory"
        if not mem_dir.is_dir():
            return []
        return [
            specs_finding(
                "MEM-PLACEHOLDER-1",
                Severity.ERROR,
                f"{path.relative_to(self.specs_dir).as_posix()} keeps a template token in {fields}",
                str(path),
                fix=act(
                    "agent",
                    f"fill or delete the atom {path}"
                    if is_placeholder_atom(path)
                    else f"replace the token in {fields} of {path}",
                ),
            )
            for path in sorted(mem_dir.rglob("*.md"))
            if (fields := ", ".join(_token_fields(path)))
        ]

    def _fixed_blocks(self, public_dir: Path | None) -> list[tuple[str, str, Callable[[], str]]]:
        """``(rel, id, render)`` per fixed block, rendered from the library fragments."""
        fragments_dir = public_dir if public_dir is not None else default_public_dir()
        return [
            (rel, sid, partial(memory_canon.read_fixed_fragment, fragments_dir, sid))
            for rel, sid in memory_canon.FIXED_SECTIONS
        ]

    def check_fixed_sections(self, public_dir: Path | None) -> list[SectionFinding]:
        """FIXED-1: a fixed block is missing; FIXED-2: its body is not the fragment, or a
        retired block is still there."""
        issues: list[SectionFinding] = []
        for rel, section_id, render in self._fixed_blocks(public_dir):
            path = self.specs_dir / rel
            if not path.is_file():
                continue
            body = memory_canon.extract_fixed_section(platform.read_text(path), section_id)
            try:
                fragment = render()
            except FileNotFoundError as gone:
                issues.append(
                    specs_finding(
                        "FIXED-1",
                        Severity.ERROR,
                        f"{rel}: library fragment `{section_id}` is missing: {gone.filename}",
                        str(path),
                        fix=reinstall_fix(self.specs_dir),
                    )
                )
                continue
            if body == fragment:
                continue
            state = "is missing" if body is None else "differs from the library fragment"
            code = "FIXED-1" if body is None else "FIXED-2"
            issues.append(
                self._block_issue(code, path, f"{rel}: fixed law section `{section_id}` {state}")
            )
        rel, section_id = _RETIRED
        path = self.specs_dir / rel
        if path.is_file() and (
            memory_canon.extract_fixed_section(platform.read_text(path), section_id) is not None
        ):
            message = f"{rel}: retired section `{section_id}` is still there"
            issues.append(self._block_issue("FIXED-2", path, message))
        return issues

    def _block_issue(self, code: str, path: Path, message: str) -> SectionFinding:
        # The one writer refuses a link (CWE-59): a link is materialized first, never fixable.
        return specs_finding(
            code,
            Severity.ERROR,
            message,
            str(path),
            fixable=not platform.is_link(path),
            fix=materialize_line(path, path.resolve()) if platform.is_link(path) else "",
        )

    def fix_fixed_section(self, issue: SectionFinding, public_dir: Path | None) -> None:
        """Insert or refresh every fixed block of the file named by *issue* and drop its retired
        one; a block whose fragment is missing is left as it is."""
        named = finding_path(issue)
        if not named:
            return
        path = Path(named)
        rel = path.relative_to(self.specs_dir).as_posix()
        text = platform.read_text(path)
        for block_rel, section_id, render in self._fixed_blocks(public_dir):
            if block_rel != rel:
                continue
            with suppress(FileNotFoundError):
                text = memory_canon.render_fixed_section(text, section_id, render())
        if rel == _RETIRED[0]:
            text = drop_fixed_section(text, _RETIRED[1])
        atomic_write(path, text)

    def check_memory_files(self) -> list[SectionFinding]:
        """SPEC-DOC-002: every present required/feature atom parses and has a heading.
        A missing atom is TREE-3's; a stray file is TREE-8's."""
        mem_dir = self.specs_dir / "memory"
        product_dir = mem_dir / "product"
        rels = [*TOPLEVEL_MEMORY_FILES, PRODUCT_INDEX_REL]
        if product_dir.is_dir():
            rels += [
                f"product/{p.relative_to(product_dir).as_posix()}"
                for p in sorted(product_dir.rglob("*.md"))
                if p.name != "index.md"
            ]
        issues: list[SectionFinding] = []
        for rel in rels:
            p = mem_dir / rel
            if not p.exists():
                continue
            try:
                if _has_heading(p):
                    continue
                problem, fix = "has no non-empty heading", f"give {p} a `#` heading"
            except (OSError, ValueError) as e:
                problem, fix = f"is not parseable: {e}", f"repair {p}"
            issues.append(
                specs_finding(
                    "SPEC-DOC-002",
                    Severity.ERROR,
                    f"memory/{rel} {problem}",
                    str(p),
                    fix=act("agent", fix),
                )
            )
        return issues

    def check_lint1_memory_atoms(self) -> list[SectionFinding]:
        """LINT-1: one ERROR per ``memory_lint`` error of a canon memory atom."""
        mem_dir = self.specs_dir / "memory"
        if not mem_dir.is_dir():
            return []
        try:
            schema = memory_lint.load_frontmatter_schema()
        except FileNotFoundError as exc:
            return [specs_finding("LINT-1", Severity.WARNING, f"LINT-1: {exc}", str(mem_dir))]
        return [
            specs_finding(
                "LINT-1",
                Severity.ERROR,
                err,
                str(result.path),
                fix=act("agent", f"correct {result.path} ({err})"),
            )
            for result in memory_lint.lint_directory(mem_dir, schema)
            for err in result.errors
            if is_canon_path(result.path.relative_to(self.specs_dir).as_posix())
        ]

    def check_mem_drift2_citations(
        self,
        *,
        repo_root: Path | None,
        command_paths: Collection[tuple[str, ...]] | None,
    ) -> list[SectionFinding]:
        """MEM-DRIFT-2: every ``dadaia <verb>`` and repo path an atom cites still exists.
        WARNING: memory drift is a closure finding, never a mid-task red."""
        return [
            specs_finding(
                "MEM-DRIFT-2",
                Severity.WARNING,
                f"memory atom cites what no longer exists: {violation} "
                "(memory drift — correct the atom at closure).",
                str(path),
            )
            for path, violation in citations.memory_citation_violations(
                self.specs_dir / "memory", repo_root=repo_root, command_paths=command_paths
            )
        ]
