"""`memory.py drift --since <sha>` is the worklist a closure
reconciles from. Size: SMALL.

The fixture is a real, tiny git repository rather than the live tree: the verb's answer is
a function of a commit window, and a window fabricated by patching `git` would assert the
patch. Every case below is a property of the window, never of this repo's atom count.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from dadaia_workspace.core.cli_line import git_line
from tests.fixtures.harness_env import git_bash
from tests.helpers.oslib import command, replace, run, write_text
from tests.helpers.skill_scripts import stage_skill_scripts

pytestmark = pytest.mark.slow(reason="runs git over a tmp repository")

_REPO = Path(__file__).resolve().parents[5]
_SCRIPTS = _REPO / "dadaia_workspace" / "public" / "skills" / "dd-spec-navigator" / "scripts"

_ATOM = """\
---
slug: {slug}
title: {slug}
tldr: {slug}
summary: {slug}
tags: [{slug}]
sources:{sources}
---

# {slug}
"""


def _git(cwd: Path, *argv: str) -> str:
    return run(["git", *argv], cwd=cwd, check=True).stdout.strip()


@pytest.fixture
def script(tmp_path: Path) -> Path:
    """memory.py staged alone: the navigator imports nothing from any other skill."""
    staged = tmp_path / "skills" / "dd-spec-navigator" / "scripts"
    return stage_skill_scripts("dd-spec-navigator", staged) / "memory.py"


@pytest.fixture
def repo(tmp_path: Path, script: Path) -> Path:
    """A repository carrying two feature packages, one hook, and one atom that declares
    the first package as its source — the second package and the hook are uncovered."""
    root = tmp_path / "fixture-repo"
    for package in ("alpha", "beta"):
        (root / "dadaia_workspace" / "features" / package).mkdir(parents=True)
        write_text(root / "dadaia_workspace" / "features" / package / "__init__.py", "")
        write_text(root / "dadaia_workspace" / "features" / package / "core.py", "x = 1\n")
    (root / "dadaia_workspace" / "hooks").mkdir(parents=True)
    write_text(root / "dadaia_workspace" / "hooks" / "ctx_inject.py", "y = 1\n")
    area = root / "specs" / "memory" / "product" / "platform"
    area.mkdir(parents=True)
    write_text(
        area / "alpha.md",
        _ATOM.format(slug="alpha", sources="\n  - dadaia_workspace/features/alpha/**"),
    )

    _git(root.parent, "init", "-q", root.name)
    _git(root, "config", "user.email", "fixture@example.invalid")
    _git(root, "config", "user.name", "fixture")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "base")
    return root


def _run(script: Path, repo: Path, *argv: str) -> subprocess.CompletedProcess[str]:
    return run(
        [sys.executable, str(script), "drift", "--specs", str(repo / "specs"), *argv],
        check=False,
        cwd=repo,
    )


def test_a_changed_source_lists_its_atom_with_the_matched_path(script: Path, repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")
    write_text(repo / "dadaia_workspace" / "features" / "alpha" / "core.py", "x = 2\n")
    _git(repo, "commit", "-aqm", "touch alpha")

    result = _run(script, repo, "--since", base, "--json")

    assert result.returncode == 1, result.stderr
    report = json.loads(result.stdout)
    assert report["since"] == base
    assert report["atoms"] == [
        {
            "slug": "alpha",
            "path": "specs/memory/product/platform/alpha.md",
            "matched": ["dadaia_workspace/features/alpha/core.py"],
        }
    ]


def test_every_code_directory_no_atom_covers_is_listed(script: Path, repo: Path) -> None:
    base = _git(repo, "rev-parse", "HEAD")

    report = json.loads(_run(script, repo, "--since", base, "--json").stdout)

    assert report["uncovered"] == [
        "dadaia_workspace/features/beta",
        "dadaia_workspace/hooks",
    ]


def test_a_window_with_nothing_drifted_exits_zero(script: Path, repo: Path) -> None:
    """Coverage for beta and the hook too: an empty worklist is the only exit-0 state."""
    area = repo / "specs" / "memory" / "product" / "platform"
    write_text(
        area / "beta.md",
        _ATOM.format(
            slug="beta",
            sources=(
                "\n  - dadaia_workspace/features/beta/**\n  - dadaia_workspace/hooks/ctx_inject.py"
            ),
        ),
    )
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "cover beta")
    base = _git(repo, "rev-parse", "HEAD")
    write_text(repo / "README.md", "unrelated\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "unrelated change")

    result = _run(script, repo, "--since", base, "--json")

    assert result.returncode == 0, result.stdout
    files = [
        {"slug": s, "path": f"specs/memory/product/platform/{s}.md", "delete": [], "thin": []}
        for s in ("alpha", "beta")
    ]
    assert json.loads(result.stdout) == {
        "since": base,
        "atoms": [],
        "uncovered": [],
        "files": files,
    }


def _commit(repo: Path, message: str) -> str:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", message)
    return _git(repo, "rev-parse", "HEAD")


def _files(script: Path, repo: Path, since: str) -> dict[str, dict[str, object]]:
    report = json.loads(_run(script, repo, "--since", since, "--json").stdout)
    return {f["slug"]: f for f in report["files"]}


def test_a_name_the_code_dropped_inside_the_window_is_listed_with_its_line(
    script: Path, repo: Path
) -> None:
    """A name still in the code, a name absent at both ends and a name only `specs/` or
    `docs/` keep are told apart from a name the window removed."""
    code = repo / "dadaia_workspace" / "features" / "alpha" / "core.py"
    write_text(code, "def old_helper(): ...\ndef kept_helper(): ...\nFLAG = '--old-flag'\n")
    write_text(repo / "dadaia_workspace" / "features" / "alpha" / "gone_module.py", "x = 1\n")
    atom = repo / "specs" / "memory" / "product" / "platform" / "alpha.md"
    write_text(
        atom,
        _ATOM.format(slug="alpha", sources="\n  - dadaia_workspace/features/alpha/**")
        + "\n- `kept_helper` and `never_there` stay.\n"
        + "- Call `alpha.old_helper --old-flag` or read `features/alpha/gone_module.py`.\n",
    )
    base = _commit(repo, "cite the code")
    write_text(code, "def kept_helper(): ...\n")
    (repo / "dadaia_workspace" / "features" / "alpha" / "gone_module.py").unlink()
    (repo / "docs").mkdir()
    write_text(repo / "docs" / "old.md", "old_helper gone_module --old-flag\n")
    _commit(repo, "drop the helper, the flag and the module")

    listed = _files(script, repo, base)["alpha"]["delete"]
    shown = _run(script, repo, "--since", base)

    assert listed == [
        {"line": 14, "name": "--old-flag"},
        {"line": 14, "name": "gone_module"},
        {"line": 14, "name": "old_helper"},
    ]
    assert shown.returncode == 1
    assert f"    DELETE :14 old_helper left the code since {base}\n" in shown.stdout


def test_an_item_over_the_ceiling_is_listed_with_its_line_and_length(
    script: Path, repo: Path
) -> None:
    """An item is its text with its continuation lines, whitespace collapsed; one at the
    ceiling, one in a fixed block and one in canonical memory are not listed."""
    atom = repo / "specs" / "memory" / "product" / "platform" / "alpha.md"
    write_text(
        atom,
        _ATOM.format(slug="alpha", sources="\n  - dadaia_workspace/features/alpha/**")
        + f"\n- {'a' * 500}\n"
        + f"- {'b' * 250}\n  {'c' * 250}\n"
        + f"\n<!-- dadaia:fixed x -->\n- {'d' * 600}\n<!-- /dadaia:fixed x -->\n",
    )
    write_text(repo / "specs" / "memory" / "ARCHITECTURE.md", f"- {'e' * 600}\n")
    base = _commit(repo, "long items")

    files = _files(script, repo, base)
    shown = _run(script, repo, "--since", base)

    assert files["alpha"]["thin"] == [{"line": 14, "chars": 501}]
    assert files["ARCHITECTURE"]["thin"] == []
    assert shown.returncode == 1
    assert "    THIN :14 501 chars (ceiling 500)\n" in shown.stdout


def test_every_memory_file_is_listed_in_path_order_and_reads_when_nothing_is_computed(
    script: Path, repo: Path
) -> None:
    """The photo page and the canonical files are on the worklist, the scoped law is not;
    `READ` lines alone exit 0. The order is the repo-relative POSIX text's, in the lines
    and in the changed atoms."""
    memory = repo / "specs" / "memory"
    for name in ("AGENTS.md", "ARCHITECTURE.md", "QUALITY.md", "product/index.md"):
        write_text(memory / name, "# x\n")
    for feature in ("beta", "hooks"):
        source = "hooks" if feature == "hooks" else "features/beta"
        write_text(
            memory / "product" / "platform" / f"{feature}.md",
            _ATOM.format(slug=feature, sources=f"\n  - dadaia_workspace/{source}/**"),
        )
    (memory / "product" / "platform-cli").mkdir()
    write_text(
        memory / "product" / "platform-cli" / "gamma.md",
        _ATOM.format(slug="gamma", sources="\n  - dadaia_workspace/hooks/**"),
    )
    base = _commit(repo, "memory")

    result = _run(script, repo, "--since", base)

    assert result.returncode == 0, result.stdout
    assert result.stdout.splitlines() == [
        f"[drift] since {base}",
        "  ARCHITECTURE specs/memory/ARCHITECTURE.md",
        "    READ",
        "  QUALITY specs/memory/QUALITY.md",
        "    READ",
        "  index specs/memory/product/index.md",
        "    READ",
        "  gamma specs/memory/product/platform-cli/gamma.md",
        "    READ",
        "  alpha specs/memory/product/platform/alpha.md",
        "    READ",
        "  beta specs/memory/product/platform/beta.md",
        "    READ",
        "  hooks specs/memory/product/platform/hooks.md",
        "    READ",
    ]

    write_text(repo / "dadaia_workspace" / "hooks" / "ctx_inject.py", "y = 2\n")
    _commit(repo, "touch the hook")
    report = json.loads(_run(script, repo, "--since", base, "--json").stdout)

    assert [atom["slug"] for atom in report["atoms"]] == ["gamma", "hooks"]


def test_a_files_lines_print_delete_update_thin_then_the_uncovered_units_add(
    script: Path, repo: Path
) -> None:
    code = repo / "dadaia_workspace" / "features" / "alpha" / "core.py"
    write_text(code, "def old_helper(): ...\n")
    atom = repo / "specs" / "memory" / "product" / "platform" / "alpha.md"
    write_text(
        atom,
        _ATOM.format(slug="alpha", sources="\n  - dadaia_workspace/features/alpha/**")
        + f"\n- `old_helper` {'a' * 500}\n",
    )
    base = _commit(repo, "cite")
    write_text(code, "x = 2\n")
    _commit(repo, "drop")

    result = _run(script, repo, "--since", base)

    assert result.returncode == 1, result.stderr
    assert result.stdout.splitlines() == [
        f"[drift] since {base}",
        "  alpha specs/memory/product/platform/alpha.md",
        f"    DELETE :13 old_helper left the code since {base}",
        "    UPDATE 1 source files changed: dadaia_workspace/features/alpha/core.py",
        "    THIN :13 513 chars (ceiling 500)",
        "  uncovered",
        "    ADD dadaia_workspace/features/beta",
        "    ADD dadaia_workspace/hooks",
    ]


def test_a_repo_with_no_code_outside_specs_lists_its_memory(script: Path, tmp_path: Path) -> None:
    """A specs-only tree cites a name no code holds at either end: nothing to delete."""
    root = tmp_path / "specs-only"
    memory = root / "specs" / "memory"
    memory.mkdir(parents=True)
    write_text(memory / "ARCHITECTURE.md", "- `old_helper` is cited.\n")
    _git(root.parent, "init", "-q", root.name)
    _git(root, "config", "user.email", "fixture@example.invalid")
    _git(root, "config", "user.name", "fixture")
    base = _commit(root, "specs only")

    result = _run(script, root, "--since", base)

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines()[1:] == [
        "  ARCHITECTURE specs/memory/ARCHITECTURE.md",
        "    READ",
    ]


def test_an_atom_that_declares_no_sources_covers_nothing(script: Path, repo: Path) -> None:
    """An atom with no `sources` matches no change, and the package it used to cover is
    uncovered."""
    atom = repo / "specs" / "memory" / "product" / "platform" / "alpha.md"
    write_text(atom, _ATOM.format(slug="alpha", sources=""))
    _git(repo, "commit", "-aqm", "alpha drops its source")
    base = _git(repo, "rev-parse", "HEAD")
    write_text(repo / "dadaia_workspace" / "features" / "alpha" / "core.py", "x = 2\n")
    _git(repo, "commit", "-aqm", "touch alpha")

    report = json.loads(_run(script, repo, "--since", base, "--json").stdout)

    assert report["atoms"] == []
    assert "dadaia_workspace/features/alpha" in report["uncovered"]


def test_an_unreadable_atom_is_a_refusal_with_the_check_that_names_it(
    script: Path, repo: Path
) -> None:
    """An atom whose frontmatter does not parse stops the worklist: the refusal names the file
    and the `memory.py check` that finds it, never a silent window over the other atoms."""
    atom = repo / "specs" / "memory" / "product" / "platform" / "alpha.md"
    write_text(atom, "---\nslug: [unclosed\n---\n\n# alpha\n")
    _git(repo, "commit", "-aqm", "break alpha frontmatter")
    base = _git(repo, "rev-parse", "HEAD")

    shown = _refusal(
        script, f"d.report(__import__('pathlib').Path({str(repo / 'specs')!r}), {base!r})"
    )

    assert len(shown) == 2, shown
    assert "alpha.md" in shown[0]
    assert shown[1].endswith("memory.py check")


def test_drift_requires_since_and_resolves_no_window_itself(script: Path, repo: Path) -> None:
    """The window resolver is the release skill's alone: the human tool is told its start."""
    result = _run(script, repo)

    assert result.returncode == 2
    assert "--since" in result.stderr


def _fix(script: Path, since: str, specs: Path) -> str:
    """The finished `drift --since` line over its own words, the tree last."""
    return command(sys.executable, str(script), "drift", "--since", since, "--specs", str(specs))


@pytest.mark.parametrize("orphaned", ["since", "until"])
@pytest.mark.parametrize("where", ["fixture-repo", "sp ace"])
def test_a_bound_head_does_not_reach_refuses_as_a_clean_clone_would(
    script: Path, repo: Path, orphaned: str, where: str
) -> None:
    """A rebased-away sha still in the object store is refused by the one decider every verb
    calls, as a single-branch clone (which lacks it) refuses it; its fix line, followed, runs."""
    moved = repo.with_name(where)
    replace(repo, moved)
    repo = moved
    base = _git(repo, "rev-parse", "HEAD")
    write_text(repo / "README.md", "dropped\n")
    _git(repo, "add", "README.md")
    _git(repo, "commit", "-qm", "dropped by a rebase")
    orphan = _git(repo, "rev-parse", "HEAD")
    _git(repo, "reset", "-q", "--hard", base)
    bounds = {"since": base, "until": base, orphaned: orphan}
    call = f"d.report(__import__('pathlib').Path({str(repo / 'specs')!r}), {bounds['since']!r}, {bounds['until']!r})"

    message, fix = _refusal(script, call)

    assert message == (
        f"{orphan} is not an ancestor of HEAD — a clone of this branch lacks it (a rebase rewrote it)"
    )
    assert fix == _fix(script, base, repo / "specs")
    followed = run([git_bash(), "-c", fix], cwd=repo)
    assert followed.returncode == 1 and followed.stdout.startswith(f"[drift] since {base}\n")


def test_a_bound_sharing_no_history_with_head_is_refused_with_a_since_from_heads_history(
    script: Path, repo: Path
) -> None:
    root = _git(repo, "rev-parse", "HEAD")
    stranger = _git(
        repo, "commit-tree", "-m", "unrelated", "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
    )

    message, fix = _refusal(
        script, f"d.report(__import__('pathlib').Path({str(repo / 'specs')!r}), {stranger!r})"
    )

    assert message == (
        f"{stranger} is not an ancestor of HEAD — a clone of this branch lacks it (a rebase rewrote it)"
    )
    assert fix == _fix(script, root, repo / "specs")


def test_a_bound_a_shallow_clone_holds_beyond_its_cut_names_the_cut_not_a_rebase(
    script: Path, repo: Path, tmp_path: Path
) -> None:
    """A shallow clone that fetched an
    older bound by sha holds it, yet HEAD does not reach it through the cut history; the
    refusal names the cut and its fix line, never a rebase."""
    older = _git(repo, "rev-parse", "HEAD")
    write_text(repo / "later.txt", "later\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "later")
    clone = tmp_path / "clone"
    _git(tmp_path, "clone", "-q", "--depth", "1", f"file://{repo}", str(clone))
    _git(clone, "fetch", "-q", "--depth", "1", "origin", older)
    shown = _refusal(
        script, f"d.report(__import__('pathlib').Path({str(clone / 'specs')!r}), {older!r})"
    )

    assert shown == [
        f"{older} is out of reach: a shallow clone lacks the window's history",
        git_line(clone, "fetch", "--unshallow"),
    ]


def _refusal(script: Path, call: str) -> list[str]:
    """The message and fix line of the `Refusal` the python *call* raises, in the staged skill."""
    code = (
        f"import sys; sys.path[:0] = [{str(script.parents[2] / 'dd-bug-resolution' / 'scripts')!r}]; import _memory_drift as d, _platform; _platform.use_utf8_stdio()\n"
        f"try: {call}\nexcept d.Refusal as r: print(r); print(r.fix)"
    )
    done = run([sys.executable, "-c", code], check=True)
    return done.stdout.splitlines()


def test_an_absent_bound_is_named_not_in_this_clone_with_the_fetch_that_brings_it(
    script: Path, repo: Path
) -> None:
    """The decider tells three bounds apart: an absent one is neither a cut nor a rebase."""
    absent = "0" * 40
    shown = _refusal(
        script, f"d.report(__import__('pathlib').Path({str(repo / 'specs')!r}), {absent!r})"
    )

    assert shown == [
        f"{absent} is not in this clone",
        git_line(repo, "fetch", "origin", absent),
    ]


def test_the_absent_bound_fix_line_fetches_the_object_and_moves_the_refusal_on(
    script: Path, repo: Path, tmp_path: Path
) -> None:
    """Following the fix line brings in a bound held only on another branch of the origin: the
    refusal is then the rebase one, whose own fix line names the next command."""
    branch = _git(repo, "branch", "--show-current")
    _git(repo, "checkout", "-q", "-b", "side")
    write_text(repo / "side.txt", "s\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "side")
    side = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", branch)
    clone = tmp_path / "clone"
    _git(
        tmp_path, "clone", "-q", "--single-branch", "--branch", branch, f"file://{repo}", str(clone)
    )
    head = _git(clone, "rev-parse", "HEAD")
    call = f"d.report(__import__('pathlib').Path({str(clone / 'specs')!r}), {side!r})"

    before = _refusal(script, call)
    run([git_bash(), "-c", before[1]], check=True)
    after = _refusal(script, call)

    assert before[1] == git_line(clone, "fetch", "origin", side)
    assert after == [
        f"{side} is not an ancestor of HEAD — a clone of this branch lacks it (a rebase rewrote it)",
        _fix(script, head, clone / "specs"),
    ]


def test_a_git_read_that_fails_in_a_shallow_clone_names_the_cut(
    script: Path, repo: Path, tmp_path: Path
) -> None:
    """A caller that passes no bound (release.py, _release_tree.py) gets the same cut naming."""
    write_text(repo / "later.txt", "later\n")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", "later")
    clone = tmp_path / "clone"
    _git(tmp_path, "clone", "-q", "--depth", "1", f"file://{repo}", str(clone))

    shown = _refusal(
        script,
        f"d.git(__import__('pathlib').Path({str(clone)!r}), 'rev-parse', '--verify', '-q', 'nope')",
    )

    assert shown == [
        f"git rev-parse --verify -q nope failed in {clone}: a shallow clone lacks the window's history",
        git_line(clone, "fetch", "--unshallow"),
    ]


def _release_drift(script: Path, repo: Path, state: dict[str, object]) -> dict[str, object]:
    """`release.py drift` over a live release carrying *state*: the release skill is
    projected beside the navigator, as `public install` lays it out."""
    release = stage_skill_scripts(
        "dd-release-implementation", script.parents[2] / "dd-release-implementation" / "scripts"
    )
    (repo / "specs" / "releases" / "9.9.9" / "rc-1").mkdir(parents=True)
    full = {"schema": "release-state-v1", "release": "9.9.9", "phase": "CLOSURE", "defined": None,
            "implemented": None, "shipped": None, "log": [], **state}  # fmt: skip
    write_text(repo / "specs" / "releases" / "9.9.9" / "_RELEASE.json", json.dumps(full))
    result = run([sys.executable, str(release / "release.py"), "drift", "--specs", str(repo / "specs"),
         "--json"], check=False, cwd=repo)  # fmt: skip
    assert result.returncode in (0, 1), result.stderr
    return dict(json.loads(result.stdout))


def test_the_closure_window_opens_at_the_live_release_defined_sha(script: Path, repo: Path) -> None:
    """The closure worklist is asked with no sha; with no memory entry the window opens at
    defined.sha."""
    base = _git(repo, "rev-parse", "HEAD")
    write_text(repo / "dadaia_workspace" / "features" / "alpha" / "core.py", "x = 2\n")
    _git(repo, "commit", "-aqm", "touch alpha")

    report = _release_drift(script, repo, {"defined": {"sha": base, "ts": "2026-01-01T00:00:00Z"}})

    assert report["since"] == base
    assert [a["slug"] for a in report["atoms"]] == ["alpha"]  # type: ignore[union-attr]


def test_the_closure_window_opens_at_the_last_memory_entry_until(script: Path, repo: Path) -> None:
    """The window start is the newest commit subjected as an earlier candidate's memory pass."""
    base = _git(repo, "rev-parse", "HEAD")
    (repo / "specs/releases/9.9.9").mkdir(parents=True)
    write_text(repo / "specs/releases/9.9.9/memory.md", "later\n")
    _git(repo, "add", "specs")
    _git(repo, "commit", "-qm", "chore(release): rc-0 memory pass recorded — 0 reviewed, 0 changed")
    until = _git(repo, "rev-parse", "HEAD")
    state = {"defined": {"sha": base, "ts": "2026-01-01T00:00:00Z"}}

    assert _release_drift(script, repo, state)["since"] == until


@pytest.mark.parametrize(
    ("path", "unit"),
    [
        ("main.py", None),
        ("cmd/tool/main.go", "cmd/tool"),
        ("src/lex.c", "src"),
        (".github/workflows/ci.yml", None),
    ],
)
def test_any_tracked_file_makes_its_directory_a_unit(
    script: Path, repo: Path, path: str, unit: str | None
) -> None:
    """No language list — a `.c` dir is a unit; a unit is a directory, so a
    root-level file or one under a dot-dir is never listed."""
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    write_text(repo / path, "z = 1\n")
    _git(repo, "add", path)
    _git(repo, "commit", "-qm", "code")
    base = _git(repo, "rev-parse", "HEAD")

    report = json.loads(_run(script, repo, "--since", base, "--json").stdout)

    if unit is None:
        assert report["uncovered"] and not [u for u in report["uncovered"] if path.startswith(u)]
    else:
        assert unit in report["uncovered"]


def test_drift_in_repo_a_answers_for_a_under_a_foreign_git_dir(
    script: Path, repo: Path, tmp_path: Path
) -> None:
    """The navigator runner: GIT_DIR and GIT_WORK_TREE both on repo B (GIT_DIR alone
    lets git take the cwd as the work tree and pass by accident); the window of A still reads A."""
    base = _git(repo, "rev-parse", "HEAD")
    write_text(repo / "dadaia_workspace" / "features" / "alpha" / "core.py", "x = 2\n")
    _git(repo, "commit", "-aqm", "touch alpha")
    other = tmp_path / "other"
    _git(tmp_path, "init", "-q", other.name)
    _git(other, "config", "user.email", "fixture@example.invalid")
    _git(other, "config", "user.name", "fixture")
    write_text(other / "unrelated.txt", "b\n")
    _git(other, "add", "-A")
    _git(other, "commit", "-qm", "other")
    env = {**os.environ, "GIT_DIR": str(other / ".git"), "GIT_WORK_TREE": str(other)}

    result = run([sys.executable, str(script), "drift", "--specs", str(repo / "specs"), "--since", base,
         "--json"], check=False, cwd=repo, env=env)  # fmt: skip

    assert result.returncode == 1, result.stderr
    assert json.loads(result.stdout)["atoms"] == [
        {
            "slug": "alpha",
            "path": "specs/memory/product/platform/alpha.md",
            "matched": ["dadaia_workspace/features/alpha/core.py"],
        }
    ]


def test_a_git_read_that_fails_outside_a_cut_reruns_that_read_for_its_diagnosis(
    script: Path, tmp_path: Path
) -> None:
    """A failure no fetch or unshallow clears is git's own text, with the failing read as the fix."""
    empty = tmp_path / "empty"
    _git(tmp_path, "init", "-q", empty.name)

    shown = _refusal(
        script, f"d.git(__import__('pathlib').Path({str(empty)!r}), 'rev-parse', 'HEAD')"
    )

    assert shown[0].startswith("git rev-parse HEAD: ")
    assert shown[-1] == git_line(empty, "rev-parse", "HEAD")
