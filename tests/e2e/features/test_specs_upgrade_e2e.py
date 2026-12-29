"""Consumer specs-upgrade path E2E.

``dadaia specs upgrade`` re-stamps an upgradable tree (v6 or later) to the canonical
version, folding a consumer's ``memory/TECHSTACK.md`` body into ``ARCHITECTURE.md``'s
``## Tech Stack`` section and deleting the file. A tree ``state`` calls absent, malformed or foreign is
REFUSED (exit non-zero, its one fix printed) and nothing is written; a tree already at the canonical version
is a no-op (exit 0, byte-identical tree). The two scenarios are driven end-to-end through
the real CLI subprocess against a real on-disk tree.

Owner: dd-sw-engineer-sr
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from dadaia_workspace.core.specs_version import CANONICAL_SPECS_VERSION
from tests.helpers.oslib import read_text, run, write_text

_MARKER = "specs_pattern_version"


def _cli(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return run(
        [sys.executable, "-m", "dadaia_workspace.cli.main", *args], cwd=str(cwd), timeout=120.0
    )


def _snapshot(root: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()
    }


@pytest.mark.parametrize(
    ("constitution", "fix"),
    [
        (None, "specs init --specs-dir {specs}"),
        ("---\nspecs_pattern_version: 7\ngitflow: {principal: main\n---\n", "repair the YAML"),
        (
            "---\nspecs_pattern_version: 5\n---\n# C\n",
            "specs init --specs-dir {specs} --replace-foreign",
        ),
    ],
)
def test_upgrade_refuses_a_tree_state_does_not_walk_and_writes_nothing(
    tmp_path: Path, constitution: str | None, fix: str
) -> None:
    """Absent, malformed or foreign state exits non-zero, writes nothing and prints state()'s fix,
    never '0.4.x'."""
    specs = tmp_path / "specs"
    if constitution is not None:
        specs.mkdir()
        write_text(specs / "constitution.md", constitution)
    before = _snapshot(tmp_path)
    upgrade = _cli(tmp_path, "specs", "upgrade", "--specs-dir", str(specs))
    assert upgrade.returncode != 0, upgrade.stdout
    assert fix.format(specs=specs) in upgrade.stderr and "0.4.x" not in upgrade.stderr
    assert _snapshot(tmp_path) == before


def test_upgrade_at_the_canonical_version_is_a_byte_identical_no_op(tmp_path: Path) -> None:
    root = tmp_path / "consumer"
    root.mkdir()
    init = _cli(root, "specs", "init", "--specs-dir", str(root / "specs"))
    assert init.returncode == 0, init.stderr or init.stdout
    specs = root / "specs"
    assert str(CANONICAL_SPECS_VERSION) in read_text(specs / "constitution.md")
    before = _snapshot(specs)

    upgrade = _cli(root, "specs", "upgrade", "--specs-dir", str(specs))

    assert upgrade.returncode == 0, upgrade.stderr or upgrade.stdout
    assert _snapshot(specs) == before
    # --target is not an accepted flag: exit 2.
    assert _cli(root, "specs", "upgrade", "--target", "99").returncode == 2
    assert _snapshot(specs) == before


# ----------------------------------------------------------------- the upgrade hop

_V6_ARCHITECTURE = (
    "---\nslug: ARCHITECTURE\ntitle: Architecture\ntldr: Architecture.\nsummary: Architecture.\n"
    "tags:\n  - architecture\n---\n\n# Architecture\n\n## Principles\n\nThe ring holds.\n"
)
_V6_TECHSTACK = (
    "---\nslug: TECHSTACK\ntitle: Tech Stack\n---\n\n"
    "# Tech Stack\n\n## Languages\n\nCONSUMER_STACK_SENTINEL\n"
)


def _seed_v6_tree(root: Path, architecture: str) -> Path:
    """A consumer tree stamped 6, carrying ``memory/TECHSTACK.md``."""
    specs = root / "consumer" / "specs"
    (specs / "memory").mkdir(parents=True)
    write_text(specs / "constitution.md", f"---\n{_MARKER}: 6\n---\n\n# Constitution — consumer\n")
    write_text(specs / "memory" / "ARCHITECTURE.md", architecture)
    write_text(specs / "memory" / "TECHSTACK.md", _V6_TECHSTACK)
    return specs


def test_upgrade_folds_techstack_into_architecture_and_deletes_it(tmp_path: Path) -> None:
    """The stamp written is exactly CANONICAL_SPECS_VERSION."""
    specs = _seed_v6_tree(tmp_path, _V6_ARCHITECTURE)

    upgrade = _cli(tmp_path, "specs", "upgrade", "--specs-dir", str(specs))

    assert upgrade.returncode == 0, upgrade.stderr or upgrade.stdout
    assert not (specs / "memory" / "TECHSTACK.md").exists(), (
        "the upgrade hop deletes the file it folded"
    )
    architecture = read_text(specs / "memory" / "ARCHITECTURE.md")
    assert architecture.startswith(_V6_ARCHITECTURE.rstrip("\n")), (
        "the consumer's own architecture text is kept verbatim, ahead of the fold"
    )
    assert "## Tech Stack" in architecture
    # The body moved whole, minus the folded file's own frontmatter and H1 title.
    assert "## Languages\n\nCONSUMER_STACK_SENTINEL" in architecture
    assert "slug: TECHSTACK" not in architecture
    assert architecture.index("## Principles") < architecture.index("## Tech Stack")
    assert f"{_MARKER}: {CANONICAL_SPECS_VERSION}" in read_text(specs / "constitution.md")


def test_upgrade_refuses_a_two_tier_tree_without_stamping_or_writing(tmp_path: Path) -> None:
    """A v6 tree organised as Part 1 / Part 2 has nowhere safe to fold into: the upgrade
    refuses, non-zero, stamp still 6, the tree byte-identical."""
    two_tier = "# Architecture\n\n## Part 1 — Principles\n\nx\n\n## Part 2 — Implementation\n\ny\n"
    specs = _seed_v6_tree(tmp_path, two_tier)
    before = _snapshot(specs)

    upgrade = _cli(tmp_path, "specs", "upgrade", "--specs-dir", str(specs))

    assert upgrade.returncode != 0, upgrade.stdout
    assert "two-tier" in (upgrade.stderr + upgrade.stdout)
    assert _snapshot(specs) == before
    assert f"{_MARKER}: 6" in read_text(specs / "constitution.md")


def test_upgrade_from_13_removes_the_retired_adr_list_block_once(tmp_path: Path) -> None:
    specs = tmp_path / "consumer" / "specs"
    (specs / "memory").mkdir(parents=True)
    write_text(specs / "constitution.md", f"---\n{_MARKER}: 13\n---\n\n# Constitution — consumer\n")
    architecture = specs / "memory" / "ARCHITECTURE.md"
    write_text(
        architecture,
        _V6_ARCHITECTURE
        + "\n<!-- dadaia:fixed adr-list -->\n- 0001 — Old\n<!-- /dadaia:fixed adr-list -->\n",
    )

    first = _cli(tmp_path, "specs", "upgrade", "--specs-dir", str(specs))

    assert first.returncode == 0, first.stderr or first.stdout
    upgraded = read_text(architecture)
    assert "adr-list" not in upgraded
    assert upgraded.startswith(_V6_ARCHITECTURE.rstrip("\n"))
    assert _cli(tmp_path, "specs", "upgrade", "--specs-dir", str(specs)).returncode == 0
    assert read_text(architecture) == upgraded
