"""The `specs/ADRs/decisions.jsonl` reader — the ONE module that opens the ADR ledger.

It owns the ledger's one rule, LEDGER-ADR-SCHEMA over the records and their numbering.
"""

from __future__ import annotations

from pathlib import Path
from types import ModuleType

from dadaia_workspace.core import platform
from dadaia_workspace.core.doctor_rules import Rule, SectionFinding
from dadaia_workspace.features.specs.doctor_types import Severity, specs_finding
from dadaia_workspace.infrastructure.ledger_scripts import load_owner

#: The ADR ledger, relative to a specs tree.
LEDGER = "ADRs/decisions.jsonl"


def adr_record_issues(specs_dir: Path) -> list[SectionFinding]:
    """Every record failing its schema, and the first id breaking 0001..N (file order).

    Located `path:line` relative to the specs tree: a finding pasted into a report never
    carries a local absolute path.
    """
    ledger = specs_dir / LEDGER
    if not ledger.is_file():
        return []
    issues: list[SectionFinding] = []
    records: list[tuple[int, dict[str, object]]] = []
    owner = load_owner("dd-bug-resolution", "_ledger")
    schema = owner.load_schema("decision-record-v1")
    for number, raw in enumerate(platform.read_text(ledger).split("\n"), start=1):
        try:
            parsed = owner.parse(raw)
        except owner.LineError as exc:
            issues.append(_record_issue(owner, ledger, number, f"line {exc}"))
            continue
        for record in parsed:
            records.append((number, record))
            issues.extend(
                _record_issue(owner, ledger, number, m)
                for m in owner.validate(record, schema, schema, "record")
            )
    for position, (number, record) in enumerate(records, start=1):
        if (adr_id := record.get("id")) != (want := f"{position:04d}"):
            issues.append(
                _record_issue(
                    owner, ledger, number, f"id {adr_id!r} breaks 0001..N: expected {want}"
                )
            )
            break
    accepted = {str(r.get("id")) for _, r in records if r.get("status") == "accepted"}
    for number, r in records:  # only a ruled record changes a ruled one
        named = f"{r.get('supersedes') or ''},{r.get('amends') or ''}".split(",")
        ruled = r.get("status") in ("accepted", "superseded") and "ruling" in r
        if r.get("status") != "rejected" and not ruled and (hit := sorted(accepted & set(named))):
            issues.append(
                _record_issue(owner, ledger, number, f"changes accepted {hit} without a ruling")
            )
    return issues


#: Who writes an ADR record, and the law forbidding a hand edit of one.
_VERBS, _LAW = "a `docs(adr)` propose or accept commit", "the ADR law, specs/ADRs/AGENTS.md"


def _record_issue(owner: ModuleType, ledger: Path, line: int, message: str) -> SectionFinding:
    return specs_finding(
        code="LEDGER-ADR-SCHEMA",
        severity=Severity.ERROR,
        description=message,
        path=f"{LEDGER}:{line}",
        fix=owner.unwritten(ledger, line, _VERBS, _LAW),
    )


LEDGER_RULES: tuple[Rule[Path], ...] = (
    Rule(
        ("LEDGER-ADR-SCHEMA",),
        "ledgers",
        adr_record_issues,
        fix_help=load_owner("dd-bug-resolution", "_ledger").unwritten(
            Path("<specs>") / LEDGER, "the record named", _VERBS, _LAW
        ),
    ),
)
