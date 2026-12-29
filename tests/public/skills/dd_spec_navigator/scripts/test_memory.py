"""dd-spec-navigator/scripts/memory.py reads specs/memory/product/ atoms and writes nothing:
its grammar is the atoms' one grammar, the schema is the library lint's (LINT-1), so `check`
judges only that every atom reads. Size: SMALL.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from dadaia_workspace.features.specs.memory_lint import lint_atom, load_frontmatter_schema
from tests.fixtures.harness_env import git_bash
from tests.helpers.oslib import read_text, run, spell, write_text
from tests.helpers.skill_scripts import stage_skill_scripts

_REPO = Path(__file__).resolve().parents[5]
_PUBLIC = _REPO / "dadaia_workspace" / "public"
_SCRIPTS = _PUBLIC / "skills" / "dd-spec-navigator" / "scripts"


@pytest.fixture
def script(tmp_path: Path) -> Path:
    """The staged shape: the sibling modules copied beside memory.py, and the release
    skill projected beside this one (the live-release reader `drift` imports)."""
    shutil.copytree(_SCRIPTS.parents[1] / "dd-release-implementation" / "scripts",
                    tmp_path / "skills" / "dd-release-implementation" / "scripts")  # fmt: skip
    staged = tmp_path / "skills" / "dd-spec-navigator" / "scripts"
    return stage_skill_scripts("dd-spec-navigator", staged) / "memory.py"


@pytest.fixture
def specs(tmp_path: Path) -> Path:
    """A copy of this repo's committed memory tree."""
    tree = tmp_path / "checkout" / "specs"
    shutil.copytree(_REPO / "specs" / "memory", tree / "memory")
    return tree


def _run(script: Path, *argv: str) -> subprocess.CompletedProcess[str]:
    return run([sys.executable, str(script), *argv], check=False)


def test_check_ignores_frontmatter_the_library_lint_owns(script: Path, specs: Path) -> None:
    """A tldr over the schema ceiling is LINT-1's finding over the one grammar's dict."""
    atom = next((specs / "memory" / "product").glob("*/*.md"))
    lines = read_text(atom).splitlines(keepends=True)
    write_text(
        atom,
        "".join(f"tldr: {'x' * 161}\n" if line.startswith("tldr: ") else line for line in lines),
    )

    assert _run(script, "check", "--specs", str(specs)).returncode == 0
    lint = lint_atom(atom, specs / "memory", load_frontmatter_schema())
    assert f"Frontmatter schema violation: '{'x' * 161}' is too long" in lint.errors


def test_a_specs_tree_without_product_names_the_cross_shell_mkdir_by_absolute_path(
    script: Path, tmp_path: Path
) -> None:
    """`check`'s finding carries the interpreter mkdir act with the absolute product folder, and
    running that line creates it."""
    bare = tmp_path / "bare" / "specs"
    (bare / "memory").mkdir(parents=True)
    product = bare / "memory" / "product"

    (finding,) = json.loads(_run(script, "check", "--specs", str(bare), "--json").stdout)

    fix = finding["fix"]
    assert fix.endswith(f" {spell(str(product))}")
    assert not fix.startswith(("mkdir", "Agent action"))
    assert run([git_bash(), "-c", fix], cwd=tmp_path).returncode == 0
    assert product.is_dir()


@pytest.mark.parametrize(
    ("line", "verdict"),
    [
        ("# owner: someone", False),
        ("tldr: >\n  folded tldr", False),
        ('tags: ["a, b", c]', True),
        ("owner: a: b", False),
        ('tags: ["a", b]', True),
    ],
)
def test_check_and_lint1_reach_one_verdict_per_atom(
    script: Path, specs: Path, line: str, verdict: bool
) -> None:
    """`check` and LINT-1 parse the atom with one grammar and accept or refuse it alike."""
    atom = next((specs / "memory" / "product").glob("*/*.md"))
    new = line if line.startswith("tags") else f"{line}\ntags: [x]"
    text = re.sub(r"^tags: .*$", lambda _: new, read_text(atom), count=1, flags=re.M)
    write_text(atom, text)

    check = _run(script, "check", "--specs", str(specs))
    lint = lint_atom(atom, specs / "memory", load_frontmatter_schema())
    parsed = not any(e.startswith("Frontmatter is outside") for e in lint.errors)

    assert (check.returncode == 0, parsed) == (verdict,) * 2
    if not verdict:
        assert atom.name in check.stdout + check.stderr


def test_every_committed_atom_parses_to_the_dict_safe_load_reads() -> None:
    """The atoms' grammar is the kernel owner; the committed tree parses to what
    `yaml.safe_load` reads from each block."""
    import yaml

    from dadaia_workspace.core.skill_owner import load_owner

    parse = load_owner("dd-spec-navigator", "_memory_schema").parse
    atoms = sorted((_REPO / "specs" / "memory" / "product").glob("*/*.md"))
    assert len(atoms) >= 29
    for atom in atoms:
        text = read_text(atom)
        data, _body, error = parse(text)
        assert error is None, atom.name
        assert data == yaml.safe_load(text.split("\n---\n", 1)[0].removeprefix("---\n")), atom.name
