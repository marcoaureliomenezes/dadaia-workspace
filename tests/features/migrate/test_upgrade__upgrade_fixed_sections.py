"""``specs upgrade`` on a v6 tree ends stamped canonical WITH its fixed law sections, so the specs
doctor reports 0 errors. The repair is the doctor's one writer, so the seam is the `specs upgrade`
verb. Size: SMALL (CliRunner)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from dadaia_workspace.cli.main import app
from dadaia_workspace.core import specs_version
from dadaia_workspace.core.fixed_sections import FIXED_SECTIONS
from dadaia_workspace.core.gitflow import merge_frontmatter
from dadaia_workspace.features.specs import SpecsDoctor, canon
from tests.helpers.oslib import read_text, write_text

_PUBLIC = Path(__file__).resolve().parents[3] / "dadaia_workspace" / "public"
#: specs/bugs/AGENTS.md as published at 570af642 (its sha256 is in shipped-hashes.json).
_SHIPPED_BUGS_LAW = Path(__file__).resolve().parents[2] / "fixtures/shipped/bugs-AGENTS.570af642.md"
_FIXED_BLOCK = re.compile(
    r"\n*<!-- dadaia:fixed [\w-]+ -->\n.*?<!-- /dadaia:fixed [\w-]+ -->\n", re.S
)


def _v6_tree(tmp_path: Path) -> Path:
    """A 0.4.6-era tree: canon files, stamp 6, no fixed law blocks anywhere."""
    specs = tmp_path / "repo" / "specs"
    canon.scaffold(specs, project_name="v6")
    for rel, _ in FIXED_SECTIONS:
        path = specs / rel
        write_text(path, _FIXED_BLOCK.sub("\n", read_text(path)))
    merge_frontmatter(specs, specs_pattern_version=6)
    return specs


@pytest.mark.medium
def test_a_v6_tree_ends_canonical_with_fixed_sections_and_a_clean_doctor(tmp_path: Path) -> None:
    """The hop, then the doctor's repair set — a superseded shipped scoped
    law (a real published specs/bugs/AGENTS.md) is refreshed too: no TREE-5, no FIXED."""
    specs = _v6_tree(tmp_path)
    (specs / "bugs" / "AGENTS.md").write_bytes(_SHIPPED_BUGS_LAW.read_bytes())

    result = CliRunner().invoke(app, ["specs", "upgrade", "--specs-dir", str(specs)])

    assert result.exit_code == 0, result.output
    assert specs_version.state(specs)[0] == "canonical"
    for rel, _ in FIXED_SECTIONS:
        assert f"fix FIXED-1 {specs / rel}" in result.output
    issues = SpecsDoctor(specs, public_dir=_PUBLIC, templates_dir=_PUBLIC / "templates").check()
    assert [i.code for i in issues if i.code == "TREE-5" or i.code.startswith("FIXED")] == []
    assert [i for i in issues if i.verdict == "error"] == []


def test_dry_run_plans_the_fixed_sections_and_writes_nothing(tmp_path: Path) -> None:
    specs = _v6_tree(tmp_path)
    write_text(specs / "memory" / "TECHSTACK.md", "# Tech Stack\n\nx\n")
    write_text(specs / "memory" / "product" / "catalog.json", "{}")
    ideas_law = "releases/_ideas/AGENTS.md"  # a file under a folder a hop removes
    for rel in (ideas_law, "releases/1.0.0/SPEC.md", "releases/1.0.1/rc-1/SPEC.md"):
        (specs / rel).parent.mkdir(parents=True)
        write_text(specs / rel, "# Spec\n\n**Status:** Aprovado\n")
    before = {p: p.read_bytes() for p in specs.rglob("*") if p.is_file()}

    result = CliRunner().invoke(app, ["specs", "upgrade", "--specs-dir", str(specs), "--dry-run"])

    assert result.exit_code == 0, result.output
    assert "[refused]" not in result.output
    assert result.output.count("would fix FIXED-1") == len(FIXED_SECTIONS)
    assert {p: p.read_bytes() for p in specs.rglob("*") if p.is_file()} == before


@pytest.mark.medium
@pytest.mark.parametrize("flags", [["--dry-run"], []], ids=["dry-run", "real"])
def test_a_canonical_tree_reports_a_no_op_only_with_nothing_to_repair(
    flags: list[str], tmp_path: Path
) -> None:
    specs = tmp_path / "repo" / "specs"
    canon.scaffold(specs, project_name="p")
    argv = ["specs", "upgrade", "--specs-dir", str(specs), *flags]
    assert "no-op" in CliRunner().invoke(app, argv).output
    (specs / "bugs" / "AGENTS.md").unlink()

    result = CliRunner().invoke(app, argv)

    assert result.exit_code == 0, result.output
    assert "fix TREE-5" in result.output
    assert "no-op" not in result.output


@pytest.mark.medium
@pytest.mark.parametrize("flags", [["--dry-run"], []], ids=["dry-run", "real"])
def test_a_canonical_tree_with_a_refused_repair_reports_no_no_op(
    flags: list[str], tmp_path: Path
) -> None:
    specs = tmp_path / "repo" / "specs"
    canon.scaffold(specs, project_name="p")
    write_text(specs / "stray.txt", "x")

    result = CliRunner().invoke(app, ["specs", "upgrade", "--specs-dir", str(specs), *flags])

    assert result.exit_code == 1, result.output
    assert f"[refused] TREE-8 {specs / 'stray.txt'}" in result.output
    assert "no-op" not in result.output
