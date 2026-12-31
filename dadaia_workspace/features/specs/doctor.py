"""SpecsDoctor — thin coordinator for SDD release-lifecycle structural validation.

A thin ``SpecsDoctor`` coordinator (this file) that **owns check()/fix() ORDER** and delegates all
LOGIC to five single-responsibility validator siblings plus two shared leaf modules:

  * ``doctor_types``     — ``Severity`` / ``SectionFinding``
  * ``doctor_common``    — cross-validator pure helpers (``resolve_active_release`` + release-dir discovery)
  * ``doctor_structural``   — TREE-3..8 spec-tree invariants; ``fix_tree4``,
                              ``fix_tree5``
  * ``doctor_memory``       — memory files, LINT-1
  * ``doctor_release``      — active release (RELEASE.json state document), release artifacts, SemVer + ledger invariants
  * ``doctor_closure_audit``— audit naming, archive dirs; ``fix_archive_dir``
  * ``doctor_coherence``    — constitution and pattern-version coherence

The coordinator owns ORDER: ``check()`` invokes the validators' public methods in one fixed
interleaved sequence (families interleave — coherence→memory→release→…→
closure→coherence), and ``fix()`` dispatches by issue code. It imports NO ``spec_context``: the
coordinator holds no ``spec_context`` cross-feature edge, not even via a typed leaf seam.

Pure module — no I/O outside the supplied specs_dir / public_dir. No external dependencies.
"""

from __future__ import annotations

from collections.abc import Collection, Sequence
from pathlib import Path

from dadaia_workspace.core.atomic_write import linked_dirs
from dadaia_workspace.core.doctor_rules import SectionFinding, run_rule
from dadaia_workspace.features.specs.doctor_closure_audit import ClosureAuditValidator
from dadaia_workspace.features.specs.doctor_coherence import CoherenceValidator
from dadaia_workspace.features.specs.doctor_memory import MemoryValidator
from dadaia_workspace.features.specs.doctor_release import ReleaseValidator
from dadaia_workspace.features.specs.doctor_structural import StructuralValidator
from dadaia_workspace.features.specs.rules import FIX_BY_CODE, RULES, SpecsRule
from dadaia_workspace.features.specs.specs_tree import SpecsTree


class SpecsDoctor:
    """Diagnose specs/ structure under SDD release-lifecycle.

    Thin coordinator: owns the ``check()``/``fix()`` ORDER and delegates all LOGIC to the five
    validator siblings (each independently testable). The public surface — the ``__init__``
    signature, ``check()``, ``fix()``, and every issue code — is byte-identical to the
    pre-decomposition module.

    Args:
        specs_dir: Path to the ``specs/`` directory.
        public_dir: Optional path to ``dadaia_workspace/public/``. When provided,
            the TREE-3/TREE-4/TREE-5 auto-fix + drift-detect features are available
            (templates loaded from ``public_dir/templates/``).
            When *not* provided the TREE checks still run but TREE-3 fix and TREE-5
            hash comparison are skipped (issue is still emitted, fix is no-op).
        command_paths: Optional live command-path set
            (``cli.help_digest.command_paths()``), walked ONCE by the CLI composition
            root and passed in as plain data — feeds
            MEM-DRIFT-2 (memory citations). ``None`` (default) keeps that check silent.
    """

    def __init__(
        self,
        specs_dir: Path,
        public_dir: Path | None = None,
        templates_dir: Path | None = None,
        repo_root: Path | None = None,
        command_paths: Collection[tuple[str, ...]] | None = None,
    ) -> None:
        self.specs_dir: Path = Path(specs_dir)
        self.public_dir: Path | None = Path(public_dir) if public_dir is not None else None
        # repo_root: MEM-DRIFT-2 resolves memory citations against it; None -> no-op.
        self.repo_root: Path | None = Path(repo_root) if repo_root is not None else None
        # command_paths: MEM-DRIFT-2's plain-data input — the ONE Typer walk
        # (`cli.help_digest.command_paths`), done by the CLI. None -> that check is a
        # no-op; `features` never imports `cli`.
        self.command_paths: Collection[tuple[str, ...]] | None = command_paths
        # templates_dir is resolved from public_dir if not explicitly supplied.
        if templates_dir is not None:
            self._templates_dir: Path | None = Path(templates_dir)
        elif self.public_dir is not None:
            candidate = self.public_dir / "templates"
            self._templates_dir = candidate if candidate.is_dir() else None
        else:
            self._templates_dir = None

        # Scaffold source dir (TREE-4/TREE-5 law files): the templates' sibling in the
        # same shipped ``public/`` tree, so a consumer repo repairs from the package too.
        source = self.public_dir or (self._templates_dir.parent if self._templates_dir else None)
        scaffold_candidate = source / "scaffold" if source is not None else None
        self._scaffold_dir: Path | None = (
            scaffold_candidate
            if scaffold_candidate is not None and scaffold_candidate.is_dir()
            else None
        )

        # Build the five validators (each independently testable). The coordinator owns the
        # config resolution; validators own their family LOGIC and family-local helpers.
        self._structural: StructuralValidator = StructuralValidator(
            self.specs_dir, self._scaffold_dir, self._templates_dir
        )
        self._memory: MemoryValidator = MemoryValidator(self.specs_dir)
        self._release: ReleaseValidator = ReleaseValidator(self.specs_dir)
        self._closure_audit: ClosureAuditValidator = ClosureAuditValidator(self.specs_dir)
        self._coherence: CoherenceValidator = CoherenceValidator(
            self.specs_dir,
            self.public_dir,
        )

    def check(self) -> list[SectionFinding]:
        """Run every rule in the ONE ordered registry over a FRESH SpecsTree
        snapshot — shared facts are parsed once per run, the registry owns order."""
        return self._run(RULES)

    def repairs(self) -> list[SectionFinding]:
        """The findings of the rules that own a fix, unfixable ones included (a file that
        is not UTF-8 is a ``SPEC-DOC-002`` among them)."""
        return self._run([rule for rule in RULES if rule.fix is not None])

    def _run(self, rules: Sequence[SpecsRule]) -> list[SectionFinding]:
        self._release.tree = SpecsTree(self.specs_dir)
        seen: set[str] = set()
        return [issue for rule in rules for issue in run_rule(rule, self, seen)]

    def fix(self, issues: list[SectionFinding] | None = None) -> list[SectionFinding]:
        """Apply auto-fixes for all fixable issues.

        Dispatch derives from the registry (:data:`~dadaia_workspace.features.specs
        .rules.FIX_BY_CODE`) — never a hand-kept branch list. Warn-only invariants are
        never touched; a failed fix is left as a residual issue for the next check().
        A tree holding a linked directory (TREE-9) is not written: nothing is fixed.
        """
        if linked_dirs(self.specs_dir):
            return []
        if issues is None:
            issues = self.check()
        fixed: list[SectionFinding] = []
        for issue in issues:
            if not issue.fixable:
                continue
            rule = FIX_BY_CODE.get(issue.code)
            if rule is None or rule.fix is None:
                continue
            try:
                rule.fix(self, issue)
            except Exception:  # noqa: BLE001 — leave as residual for the next check()
                continue
            fixed.append(issue)
        return fixed
