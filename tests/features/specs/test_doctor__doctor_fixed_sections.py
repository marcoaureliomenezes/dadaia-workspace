"""Size: SMALL. A throwaway public dir carries literal fragments; the doctor is driven
through its registry (check + fix) and the validator's own interface.
"""

from __future__ import annotations

from pathlib import Path

from dadaia_workspace.core.doctor_rules import run_section
from dadaia_workspace.features.specs.doctor import SpecsDoctor
from dadaia_workspace.features.specs.doctor_adr import LEDGER_RULES
from dadaia_workspace.features.specs.doctor_memory import MemoryValidator
from dadaia_workspace.features.specs.doctor_types import finding_path
from tests.helpers.oslib import read_text, write_text

_FRAGMENTS = {
    "slop-law": "## Slop — workspace law (fixed)\n- LAW_BULLET\n",
    "slop-code": "### Slop — code (fixed)\n- CODE_BULLET\n",
    "slop-tests": "### Slop — tests (fixed)\n- TESTS_BULLET\n",
}


def _public_dir(tmp_path: Path) -> Path:
    fixed = tmp_path / "public" / "data" / "fixed"
    fixed.mkdir(parents=True)
    for section_id, fragment in _FRAGMENTS.items():
        write_text(fixed / f"{section_id}.md", fragment)
    return tmp_path / "public"


def _block(section_id: str, body: str) -> str:
    return f"<!-- dadaia:fixed {section_id} -->\n{body}<!-- /dadaia:fixed {section_id} -->\n"


def _specs(tmp_path: Path, *, constitution: str, architecture: str, quality: str) -> Path:
    specs = tmp_path / "specs"
    (specs / "memory").mkdir(parents=True)
    write_text(specs / "constitution.md", constitution)
    write_text(specs / "memory" / "ARCHITECTURE.md", architecture)
    write_text(specs / "memory" / "QUALITY.md", quality)
    return specs


def _fixed_issues(doctor: SpecsDoctor) -> list[tuple[str, str]]:
    return [
        (i.code, Path(finding_path(i) or "").name)
        for i in doctor.check()
        if i.code.startswith("FIXED-")
    ]


def test_check_reports_missing_and_drifted_blocks_and_stays_silent_on_exact_ones(
    tmp_path: Path,
) -> None:
    """A specs rule emits a SectionFinding directly."""
    public = _public_dir(tmp_path)
    specs = _specs(
        tmp_path,
        constitution="# C\n",
        architecture="# A\n\n" + _block("slop-code", "### Slop — code (fixed)\n- OLD\n"),
        quality="# Q\n\n" + _block("slop-tests", _FRAGMENTS["slop-tests"]),
    )
    issues = MemoryValidator(specs).check_fixed_sections(public)
    assert [(i.code, i.error, i.fixable, finding_path(i)) for i in issues] == [
        ("FIXED-1", True, True, str(specs / "constitution.md")),
        ("FIXED-2", True, True, str(specs / "memory" / "ARCHITECTURE.md")),
    ]
    assert issues[0].message.startswith(
        "constitution.md: fixed law section `slop-law` is missing ("
    )
    assert issues[1].message.startswith(
        "memory/ARCHITECTURE.md: fixed law section `slop-code` differs from the library fragment ("
    )


def test_check_is_a_no_op_for_an_absent_file(tmp_path: Path) -> None:
    public = _public_dir(tmp_path)
    specs = tmp_path / "specs"
    (specs / "memory").mkdir(parents=True)
    write_text(specs / "constitution.md", "# C\n")
    issues = MemoryValidator(specs).check_fixed_sections(public)
    assert [(i.code, Path(finding_path(i) or "").name) for i in issues] == [
        ("FIXED-1", "constitution.md")
    ]


_REINSTALL = "Agent action: run `uvx dadaia-workspace init` with the workspace's directory as its first argument"


def test_check_reports_a_missing_library_fragment_as_a_non_fixable_error(tmp_path: Path) -> None:
    public = tmp_path / "public"
    (public / "data" / "fixed").mkdir(parents=True)
    specs = _specs(tmp_path, constitution="# C\n", architecture="# A\n", quality="# Q\n")
    issues = MemoryValidator(specs).check_fixed_sections(public)
    assert [(i.code, i.verdict, i.fixable) for i in issues] == [("FIXED-1", "error", False)] * 3
    assert all("library fragment" in i.message for i in issues)
    assert [i.fix for i in issues] == [_REINSTALL] * 3


def test_fix_inserts_a_missing_block_and_refreshes_a_drifted_one(tmp_path: Path) -> None:
    public = _public_dir(tmp_path)
    specs = _specs(
        tmp_path,
        constitution="# C\n",
        architecture="# A\n\n"
        + _block("slop-code", "### Slop — code (fixed)\n- OLD\n")
        + "\n## Tail\n",
        quality="# Q\n\n" + _block("slop-tests", _FRAGMENTS["slop-tests"]),
    )
    doctor = SpecsDoctor(specs, public_dir=public)
    assert _fixed_issues(doctor) == [("FIXED-1", "constitution.md"), ("FIXED-2", "ARCHITECTURE.md")]

    fixed = doctor.fix()

    assert [i.code for i in fixed if i.code.startswith("FIXED")] == ["FIXED-1", "FIXED-2"]
    assert read_text(specs / "constitution.md") == (
        "# C\n\n" + _block("slop-law", _FRAGMENTS["slop-law"])
    )
    assert read_text(specs / "memory" / "ARCHITECTURE.md") == (
        "# A\n\n" + _block("slop-code", _FRAGMENTS["slop-code"]) + "\n## Tail\n"
    )
    assert read_text(specs / "memory" / "QUALITY.md") == (
        "# Q\n\n" + _block("slop-tests", _FRAGMENTS["slop-tests"])
    )
    assert _fixed_issues(doctor) == []


_STALE = "- 0099 — Stale\n"


def _exact_specs(tmp_path: Path, *, tail: str = "") -> tuple[Path, Path, Path]:
    """Specs whose fixed blocks are exact; *tail* follows ARCHITECTURE.md's."""
    public = _public_dir(tmp_path)
    specs = _specs(
        tmp_path,
        constitution="# C\n\n" + _block("slop-law", _FRAGMENTS["slop-law"]),
        architecture="# A\n\n" + _block("slop-code", _FRAGMENTS["slop-code"]) + tail,
        quality="# Q\n\n" + _block("slop-tests", _FRAGMENTS["slop-tests"]),
    )
    return public, specs, specs / "memory" / "ARCHITECTURE.md"


def test_a_retired_adr_list_block_is_one_finding_and_fix_removes_it(tmp_path: Path) -> None:
    tail = "\n" + _block("adr-list", _STALE) + "\n## Tail\n"
    public, specs, architecture = _exact_specs(tmp_path, tail=tail)
    doctor = SpecsDoctor(specs, public_dir=public)
    found = [i for i in doctor.check() if i.code.startswith("FIXED-")]
    assert [(i.code, i.error, i.fixable, finding_path(i)) for i in found] == [
        ("FIXED-2", True, True, str(architecture))
    ]
    assert "retired section `adr-list`" in found[0].message

    doctor.fix()

    expected = "# A\n\n" + _block("slop-code", _FRAGMENTS["slop-code"]) + "\n## Tail\n"
    assert read_text(architecture) == expected
    assert _fixed_issues(doctor) == []
    doctor.fix()
    assert read_text(architecture) == expected


def test_a_ledger_that_is_not_utf8_is_one_reencode_finding_and_never_a_crash(
    tmp_path: Path,
) -> None:
    public, specs, _ = _exact_specs(tmp_path)
    (specs / "ADRs").mkdir()
    ledger = specs / "ADRs" / "decisions.jsonl"
    ledger.write_bytes(b"\xff\xfe\n")
    restore = f"Agent action: re-encode line 1 of {ledger.resolve()} as UTF-8 in place; every other line stays"

    found = SpecsDoctor(specs, public_dir=public).check()

    ledgers = run_section("ledgers", LEDGER_RULES, specs, None, specs)
    assert [i.fix for i in ledgers.findings] == [restore]
    assert [i.code for i in found if i.code == "FIXED-2"] == []


def test_a_fragment_that_is_not_utf8_is_one_reinstall_finding_never_a_refused_render(
    tmp_path: Path,
) -> None:
    public = _public_dir(tmp_path)
    (public / "data" / "fixed" / "slop-code.md").write_bytes(b"\xff\xfe\n")
    specs = _specs(
        tmp_path,
        constitution="# C\n",
        architecture="# A\n\n" + _block("slop-code", "old\n"),
        quality="# Q\n",
    )

    found = SpecsDoctor(specs, public_dir=public).check()

    assert [(i.code, i.fix) for i in found if i.code in ("FIXED-2", "SPEC-DOC-002")] == [
        ("SPEC-DOC-002", _REINSTALL)
    ]
