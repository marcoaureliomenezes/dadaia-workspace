"""``specs init --context`` on the three tree kinds — absent scaffolds, dadaia upgrades, foreign
moves to ``specs-bkp/`` only when confirmed — each committing what it wrote on the work
branch. Size: MEDIUM (real git repo on
disk)."""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path, PurePath

import pytest
from typer.testing import CliRunner

from dadaia_workspace.cli._specs_resolution import HARNESS_SESSION_ID_ENV_VARS
from dadaia_workspace.cli.main import app
from dadaia_workspace.core import gitflow, specs_version
from dadaia_workspace.features.specs import SpecsDoctor, canon
from tests.helpers.oslib import link, make_executable, read_text, run, write_text

_PUBLIC = Path(__file__).resolve().parents[3] / "dadaia_workspace" / "public"
_runner = CliRunner()


def _git(repo: Path, *args: str) -> str:
    return run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@t.invalid", *args], cwd=repo, check=True
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Workspace with context ``c`` whose main repo ``repos/c`` has one commit."""
    states = tmp_path / ".dadaia" / "states"
    states.mkdir(parents=True)
    write_text(
        states / "spec_contexts.json",
        json.dumps({"contexts": [{"name": "c", "repo_slug": "c", "state": "alive"}]}),
    )
    main = tmp_path / "repos" / "c"
    main.mkdir(parents=True)
    _git(main, "init", "-q")
    write_text(main / "README.md", "hi\n")
    _git(main, "add", "README.md")
    _git(main, "commit", "-q", "-m", "init")
    for var in (*HARNESS_SESSION_ID_ENV_VARS, "DADAIA_CONTEXT"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.chdir(tmp_path)
    return main


def _doctor_errors(specs: Path) -> list[dict[str, object]]:
    issues = SpecsDoctor(specs, public_dir=_PUBLIC, templates_dir=_PUBLIC / "templates").check()
    return [i for i in issues if i.verdict == "error"]


def _snapshot(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def _foreign(repo: Path) -> dict[str, bytes]:
    specs = repo / "specs"
    (specs / "features").mkdir(parents=True)
    write_text(specs / "README.md", "# our specs\n")
    write_text(specs / "features" / "login.md", "login\n")
    _git(repo, "add", "specs")
    _git(repo, "commit", "-q", "-m", "foreign specs")
    write_text(specs / "features" / "draft.md", "untracked draft\n")
    return _snapshot(specs)


def test_absent_specs_scaffolds_lists_paths_and_commits_only_the_scaffold_on_the_new_branch(
    repo: Path,
) -> None:
    head = _git(repo, "rev-parse", "HEAD")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    created = {
        PurePath(ln.removeprefix("[created] ")).parts[-2:] for ln in result.output.splitlines()
    }
    assert {("specs", "constitution.md"), ("memory", "ARCHITECTURE.md")} <= created
    # A fresh scaffold is doctor-clean — no issue at all.
    assert [i.to_dict() for i in SpecsDoctor(repo / "specs").check()] == []
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(repo, "rev-parse", "HEAD~1") == head
    committed = _git(repo, "diff", "--name-only", head, "HEAD").splitlines()
    assert committed
    assert all(ln.startswith(("specs/", "AGENTS.md")) for ln in committed)
    assert _git(repo, "status", "--porcelain") == ""
    assert repo.name in read_text(repo / "AGENTS.md")
    assert f"[created] {repo / 'AGENTS.md'}" in result.output


def test_init_on_an_unborn_repo_lands_the_root_commit_on_the_work_branch(
    repo: Path, tmp_path: Path
) -> None:
    unborn = tmp_path / "repos" / "u"
    unborn.mkdir()
    _git(unborn, "init", "-q")
    states = tmp_path / ".dadaia" / "states" / "spec_contexts.json"
    write_text(
        states, json.dumps({"contexts": [{"name": "u", "repo_slug": "u", "state": "alive"}]})
    )

    result = _runner.invoke(app, ["specs", "init", "--context", "u"])

    assert result.exit_code == 0, result.output
    assert _git(unborn, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(unborn, "rev-list", "--count", "HEAD") == "1"
    assert _git(unborn, "status", "--porcelain") == ""


def test_init_with_the_work_branch_present_commits_on_it_and_cuts_no_other(repo: Path) -> None:
    _git(repo, "checkout", "-q", "-b", "feature/0.1.0")
    head = _git(repo, "rev-parse", "HEAD")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert _git(repo, "rev-parse", "HEAD~1") == head
    assert _git(repo, "branch", "--list", "feature/*").replace("*", "").split() == ["feature/0.1.0"]


def test_init_in_a_linked_worktree_whose_work_branch_is_checked_out_elsewhere_is_a_no_op(
    repo: Path, tmp_path: Path
) -> None:
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0
    tree = tmp_path / "linked"
    _git(repo, "worktree", "add", "-q", "-b", "wt/x", str(tree))
    head = _git(tree, "rev-parse", "HEAD")

    result = _runner.invoke(app, ["specs", "init", "--specs-dir", str(tree / "specs")])

    assert result.exit_code == 0, result.output
    assert "already at pattern version 14 \u2014 no-op." in result.output
    assert _git(tree, "rev-parse", "--abbrev-ref", "HEAD") == "wt/x"
    assert _git(tree, "rev-parse", "HEAD") == head


def test_init_on_another_branch_ends_on_the_work_branch(repo: Path) -> None:
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0
    _git(repo, "switch", "-q", "-c", "topic")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"


def test_init_cuts_the_work_branch_from_origin_work_when_origin_has_it(
    repo: Path, tmp_path: Path
) -> None:
    base = _git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    origin = tmp_path / "origin.git"
    _git(tmp_path, "init", "-q", "--bare", str(origin))
    _git(repo, "remote", "add", "origin", str(origin))
    _git(repo, "checkout", "-q", "-b", "feature/0.1.0")
    write_text(repo / "published.txt", "x\n")
    _git(repo, "add", "published.txt")
    _git(repo, "commit", "-q", "-m", "published work")
    tip = _git(repo, "rev-parse", "HEAD")
    _git(repo, "push", "-q", "origin", "feature/0.1.0")
    _git(repo, "checkout", "-q", base)
    _git(repo, "branch", "-q", "-D", "feature/0.1.0")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(repo, "rev-parse", "HEAD~1") == tip


def test_init_without_origin_work_cuts_the_work_branch_from_the_integration_branch(
    repo: Path,
) -> None:
    base = _git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    _git(repo, "checkout", "-q", "-b", "develop")
    write_text(repo / "integrated.txt", "x\n")
    _git(repo, "add", "integrated.txt")
    _git(repo, "commit", "-q", "-m", "integrated work")
    tip = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", base)

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(repo, "rev-parse", "HEAD~1") == tip


def _origin(repo: Path, tmp_path: Path) -> None:
    origin = tmp_path / "origin.git"
    _git(tmp_path, "init", "-q", "--bare", str(origin))
    _git(repo, "remote", "add", "origin", str(origin))


def test_init_lands_on_origin_work_that_already_tracks_the_scaffold_and_reruns_clean(
    repo: Path, tmp_path: Path
) -> None:
    base = _git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    _origin(repo, tmp_path)
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0
    tip = _git(repo, "rev-parse", "HEAD")
    _git(repo, "push", "-q", "origin", "feature/0.1.0")
    _git(repo, "checkout", "-q", base)
    _git(repo, "branch", "-q", "-D", "feature/0.1.0")

    for _ in range(2):
        result = _runner.invoke(app, ["specs", "init", "--context", "c"])

        assert result.exit_code == 0, result.output
        assert "[committed]" not in result.output
        assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
        assert _git(repo, "rev-parse", "HEAD") == tip
        assert _git(repo, "status", "--porcelain") == ""


def test_init_lands_on_an_integration_branch_that_already_tracks_the_scaffold(
    repo: Path,
) -> None:
    base = _git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0
    _git(repo, "branch", "-m", "feature/0.1.0", "develop")
    tip = _git(repo, "rev-parse", "HEAD")
    _git(repo, "checkout", "-q", base)

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(repo, "rev-parse", "HEAD") == tip
    assert _git(repo, "status", "--porcelain") == ""


def test_init_cuts_from_origin_integration_when_only_origin_holds_it(
    repo: Path, tmp_path: Path
) -> None:
    base = _git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    _origin(repo, tmp_path)
    _git(repo, "checkout", "-q", "-b", "develop")
    write_text(repo / "integrated.txt", "x\n")
    _git(repo, "add", "integrated.txt")
    _git(repo, "commit", "-q", "-m", "integrated work")
    tip = _git(repo, "rev-parse", "HEAD")
    _git(repo, "push", "-q", "origin", "develop")
    _git(repo, "checkout", "-q", base)
    _git(repo, "branch", "-q", "-D", "develop")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(repo, "rev-parse", "HEAD~1") == tip


def test_init_commits_nothing_and_prints_no_committed_line_when_the_scaffold_is_already_in(
    repo: Path,
) -> None:
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0
    _git(repo, "branch", "-m", "feature/0.1.0", "develop")
    tip = _git(repo, "rev-parse", "HEAD")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert "[committed]" not in result.output
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(repo, "rev-parse", "HEAD") == tip


def test_specs_init_writes_no_catalog(repo: Path) -> None:
    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert not (repo / "specs" / "memory" / "product" / "catalog.json").exists()


def test_an_existing_scoped_law_is_never_overwritten(repo: Path) -> None:
    write_text(repo / "AGENTS.md", "# ours\ntests: src/**\n")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert read_text(repo / "AGENTS.md") == "# ours\ntests: src/**\n"


def test_a_v6_tree_ends_v7_with_a_clean_doctor(repo: Path) -> None:
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0
    specs = repo / "specs"
    constitution = specs / "constitution.md"
    write_text(constitution, read_text(constitution).split("<!-- dadaia:fixed")[0])
    gitflow.merge_frontmatter(specs, specs_pattern_version=6)

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    assert specs_version.state(specs)[0] == "canonical"
    assert _doctor_errors(specs) == []
    assert not (repo / "specs-bkp").exists()


def test_replace_foreign_moves_to_specs_bkp_and_commits_it_with_the_scaffold(repo: Path) -> None:
    old = _foreign(repo)
    head = _git(repo, "rev-parse", "HEAD")

    result = _runner.invoke(app, ["specs", "init", "--context", "c", "--replace-foreign"])

    assert result.exit_code == 0, result.output
    assert _snapshot(repo / "specs-bkp") == old
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == "feature/0.1.0"
    assert _git(repo, "rev-parse", "HEAD~1") == head
    moved = _git(repo, "diff", "--name-status", "-M", head, "HEAD").splitlines()
    assert "R100\tspecs/README.md\tspecs-bkp/README.md" in moved
    assert "R100\tspecs/features/login.md\tspecs-bkp/features/login.md" in moved
    assert _git(repo, "status", "--porcelain") == ""
    assert _doctor_errors(repo / "specs") == []


def test_an_existing_specs_bkp_is_kept_and_the_tree_moves_to_a_stamped_child(
    repo: Path,
) -> None:
    """A prior backup is never overwritten nor deleted; the new
    one lands INSIDE specs-bkp/ — the one onboarding path baseline publishes."""
    _foreign(repo)
    (repo / "specs-bkp").mkdir()
    write_text(repo / "specs-bkp" / "old.md", "previous backup\n")

    result = _runner.invoke(app, ["specs", "init", "--context", "c", "--replace-foreign"])

    assert result.exit_code == 0, result.output
    assert read_text(repo / "specs-bkp" / "old.md") == "previous backup\n"
    assert [p.name for p in repo.glob("specs-bkp/*/features/login.md")] == ["login.md"]
    assert list(repo.glob("specs-bkp-*")) == []


# ── commit on the tree that holds the specs ────────────────────────


_INIT = ["specs", "init", "--context", "c"]
_WORK = "feature/0.1.0"
_ATOM = (
    "---\nslug: alpha\ntitle: Alpha\ntldr: Alpha\nsummary: Alpha\ntags: [alpha]\n"
    "sources:\n  - README.md\n---\n\n# Alpha\n"
)
_BAD_ATOM = _ATOM.replace("summary: Alpha\n", "")


def _commit_all(repo: Path, msg: str = "c") -> str:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", msg)
    return _git(repo, "rev-parse", "HEAD")


def _atom_path(repo: Path) -> Path:
    return repo / "specs" / "memory" / "product" / "platform" / "alpha.md"


def _plant_tree(repo: Path, stamp: int, atom: str = _ATOM) -> None:
    """A project's own specs/ at *stamp* with one atom, not yet committed."""
    specs = repo / "specs"
    canon.scaffold(specs)
    canon.scaffold_repo_law(repo, project_name="c")
    gitflow.merge_frontmatter(specs, specs_pattern_version=stamp, gitflow=gitflow.DEFAULT)
    _atom_path(repo).parent.mkdir(parents=True, exist_ok=True)
    write_text(_atom_path(repo), atom)


def _work_present(repo: Path) -> str:
    _git(repo, "branch", "-M", "main")
    _git(repo, "switch", "-q", "-c", _WORK)
    _plant_tree(repo, 13)
    tip = _commit_all(repo)
    _git(repo, "switch", "-q", "main")
    return tip


def _only_main(repo: Path) -> str:
    _git(repo, "branch", "-M", "main")
    _plant_tree(repo, 7)
    return _commit_all(repo)


def _develop_without_specs(repo: Path) -> str:
    _git(repo, "branch", "-M", "main")
    _git(repo, "branch", "develop")
    _plant_tree(repo, 13)
    return _commit_all(repo)


def _failing_atom(repo: Path) -> str:
    _git(repo, "branch", "-M", "main")
    _plant_tree(repo, 13, _BAD_ATOM)
    return _commit_all(repo)


def _fixed_atom(repo: Path) -> str:
    _failing_atom(repo)
    assert _runner.invoke(app, _INIT).exit_code == 1
    write_text(_atom_path(repo), _ATOM)
    return _git(repo, "rev-parse", "HEAD")


@pytest.mark.parametrize(
    ("plant", "code", "atom"),
    [
        pytest.param(_work_present, 0, _ATOM, id="work-branch-present-stamp-13"),
        pytest.param(_only_main, 0, _ATOM, id="only-main-stamp-7"),
        pytest.param(_develop_without_specs, 0, _ATOM, id="main-holds-specs-develop-does-not"),
        pytest.param(_failing_atom, 1, _BAD_ATOM, id="atom-fails-lint-1"),
        pytest.param(_fixed_atom, 0, _ATOM, id="atom-fixed-run-again"),
    ],
)
def test_init_ends_committed_on_the_tree_that_holds_the_specs(
    repo: Path, plant: Callable[[Path], str], code: int, atom: str
) -> None:
    tip = plant(repo)

    result = _runner.invoke(app, _INIT)

    assert result.exit_code == code, result.output
    assert f"[committed] {_WORK}" in result.output
    assert ("[refused] LINT-1" in result.output and "fix: " in result.output) == bool(code)
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == _WORK
    assert _git(repo, "rev-parse", "HEAD~1") == tip
    assert _git(repo, "status", "--porcelain") == ""
    assert read_text(_atom_path(repo)) == atom
    assert specs_version.state(repo / "specs")[0] == "canonical"


def _side_without_specs(repo: Path) -> None:
    """``main`` carries whatever is committed after this; the checkout stays on ``side``."""
    _git(repo, "branch", "-M", "main")
    _git(repo, "branch", "side")


def _on_work(repo: Path, rel: str, text: str) -> None:
    _git(repo, "branch", "-M", "main")
    _git(repo, "switch", "-q", "-c", _WORK)
    (repo / rel).parent.mkdir(parents=True, exist_ok=True)
    write_text(repo / rel, text)
    _commit_all(repo)
    _git(repo, "switch", "-q", "main")


def _malformed_destination(repo: Path) -> None:
    _on_work(repo, "specs/constitution.md", "---\ngitflow: [\n---\n# c\n")


def _file_destination(repo: Path) -> None:
    _on_work(repo, "specs", "a file\n")


def _foreign_destination(repo: Path) -> None:
    _on_work(repo, "specs/features/login.md", "login\n")


def _work_without_specs(repo: Path) -> None:
    _side_without_specs(repo)
    _git(repo, "branch", _WORK)
    _plant_tree(repo, 13)
    _commit_all(repo)


def _dirty_over_the_switch(repo: Path) -> None:
    _on_work(repo, "README.md", "theirs\n")
    write_text(repo / "README.md", "mine, uncommitted\n")


def _work_in_another_worktree(repo: Path) -> None:
    _git(repo, "worktree", "add", "-q", "-b", _WORK, str(repo.parents[1] / "held"))


def _no_identity(repo: Path) -> None:
    write_text(repo.parents[1] / "noid", "[user]\n\tuseConfigOnly = true\n")


@pytest.mark.parametrize(
    ("plant", "text"),
    [
        pytest.param(_malformed_destination, "frontmatter", id="malformed-destination"),
        pytest.param(_file_destination, "is not a directory", id="file-destination"),
        pytest.param(_foreign_destination, "--replace-foreign", id="foreign-destination"),
        pytest.param(_work_without_specs, f"into {_WORK}", id="work-branch-lacks-specs"),
        pytest.param(_dirty_over_the_switch, "README.md", id="git-refuses-the-switch"),
        pytest.param(_no_identity, "set git user.name", id="no-git-identity"),
        pytest.param(_work_in_another_worktree, "held", id="work-branch-in-another-worktree"),
    ],
)
def test_init_refuses_before_leaving_the_branch(
    repo: Path, monkeypatch: pytest.MonkeyPatch, plant: Callable[[Path], None], text: str
) -> None:
    plant(repo)
    if plant is _no_identity:
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(repo.parents[1] / "noid"))
    state = ("symbolic-ref", "HEAD"), ("status", "--porcelain"), ("for-each-ref",)
    before = [_git(repo, *args) for args in state], _snapshot(repo / "specs")

    result = _runner.invoke(app, _INIT)

    assert result.exit_code == 1 and text in result.output, result.output
    assert result.output.count("fix: ") == 1, result.output
    assert ([_git(repo, *args) for args in state], _snapshot(repo / "specs")) == before


def test_a_commit_a_hook_refuses_leaves_the_files_and_a_rerun_commits_them(repo: Path) -> None:
    hook = repo / ".git" / "hooks" / "pre-commit"
    write_text(hook, "#!/bin/sh\necho hook-says-no >&2\nexit 1\n")
    make_executable(hook)
    head = _git(repo, "rev-parse", "HEAD")

    refused = _runner.invoke(app, _INIT)

    assert refused.exit_code == 1 and "hook-says-no" in refused.output, refused.output
    assert "[committed]" not in refused.output and refused.output.count("fix: ") == 1
    assert _git(repo, "rev-parse", "--abbrev-ref", "HEAD") == _WORK
    assert _git(repo, "rev-parse", "HEAD") == head
    assert (repo / "specs" / "constitution.md").is_file()

    hook.unlink()
    again = _runner.invoke(app, _INIT)

    assert again.exit_code == 0 and f"[committed] {_WORK}" in again.output, again.output
    assert _git(repo, "status", "--porcelain") == ""


def test_replace_foreign_over_an_empty_specs_folder_commits_the_scaffold(repo: Path) -> None:
    (repo / "specs").mkdir()

    result = _runner.invoke(app, [*_INIT, "--replace-foreign"])

    assert result.exit_code == 0, result.output
    assert f"[committed] {_WORK}" in result.output
    assert _git(repo, "status", "--porcelain") == ""


def test_init_in_a_linked_worktree_commits_on_the_branch_checked_out_there(
    repo: Path, tmp_path: Path
) -> None:
    tree = tmp_path / "linked"
    _git(repo, "worktree", "add", "-q", "-b", "wt/x", str(tree))
    head = _git(tree, "rev-parse", "HEAD")

    result = _runner.invoke(app, ["specs", "init", "--specs-dir", str(tree / "specs")])

    assert result.exit_code == 0, result.output
    assert "[committed] wt/x" in result.output
    assert _git(tree, "rev-parse", "HEAD~1") == head
    assert _git(tree, "status", "--porcelain") == ""


def test_init_keeps_the_gitflow_block_of_the_branch_it_enters(repo: Path) -> None:
    _side_without_specs(repo)
    _git(repo, "switch", "-q", "-c", _WORK)
    _plant_tree(repo, 14)
    flow = gitflow.Gitflow("main", "next", "feature/")
    gitflow.merge_frontmatter(repo / "specs", gitflow=flow)
    _commit_all(repo)
    _git(repo, "switch", "-q", "side")

    result = _runner.invoke(app, _INIT)

    assert result.exit_code == 0, result.output
    assert gitflow.read_gitflow(repo / "specs")[0] == flow


# ── the gitflow flags ──────────────────────────────────────────────


@pytest.mark.parametrize(("head", "principal"), [("trunk", "trunk"), ("develop", "master")])
def test_fresh_tree_writes_the_detected_gitflow_and_names_it(
    repo: Path, head: str, principal: str
) -> None:
    """origin/HEAD=trunk: trunk.
    HEAD=develop, master present: master."""
    for ref in {head, "master"}:
        _git(repo, "update-ref", f"refs/remotes/origin/{ref}", "HEAD")
    _git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", f"refs/remotes/origin/{head}")

    result = _runner.invoke(app, ["specs", "init", "--context", "c"])

    assert result.exit_code == 0, result.output
    flow, warning = gitflow.read_gitflow(repo / "specs")
    assert (flow, warning) == (gitflow.Gitflow(principal, "develop", "feature/"), None)
    assert f"[gitflow] principal {principal}, integration develop, work" in result.output


def test_flags_merge_into_an_existing_tree_and_rerun_is_a_no_op(repo: Path) -> None:
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0
    constitution = repo / "specs" / "constitution.md"
    write_text(constitution, read_text(constitution).replace("---\n#", "owner: me\n---\n#", 1))
    flags = ["--principal", "trunk", "--integration", "next", "--work-prefix", "work/"]

    first = _runner.invoke(app, ["specs", "init", "--context", "c", *flags])
    snapshot = _snapshot(repo / "specs")
    second = _runner.invoke(app, ["specs", "init", "--context", "c", *flags])

    assert first.exit_code == 0 and second.exit_code == 0, first.output + second.output
    assert gitflow.read_gitflow(repo / "specs")[0] == gitflow.Gitflow("trunk", "next", "work/")
    assert "owner: me" in read_text(constitution)
    assert _snapshot(repo / "specs") == snapshot


def test_an_invalid_flag_refuses_with_a_fix_that_clears_it(repo: Path) -> None:
    """The fix names the detected values and clears the refusal."""
    _git(repo, "update-ref", "refs/remotes/origin/master", "HEAD")
    result = _runner.invoke(app, ["specs", "init", "--context", "c", "--integration", "master"])
    assert result.exit_code == 1 and not (repo / "specs").exists()
    fix = "--principal master --integration develop --work-prefix feature/"
    assert result.output.rstrip().endswith(f"specs init --context c {fix}"), result.output
    assert _runner.invoke(app, ["specs", "init", "--context", "c", *fix.split()]).exit_code == 0


#: The registry placeholders a shipped law template carries (literal, the law's own).
_PLACEHOLDERS = (
    "<!-- zones -->",
    "<!-- canon -->",
    "<!-- root -->",
    "<!-- specs-canon -->",
)


def _symlinked(repo: Path) -> None:
    real = repo.parents[1] / "elsewhere-specs"
    canon.scaffold(real)
    gitflow.merge_frontmatter(real, specs_pattern_version=6)
    write_text(real / "memory" / "atom.md", "---\nslug: x\nagent_tier: self-pull\n---\n")
    assert link(str(real), (repo / "specs"), is_dir=True)


_SPECS = "repos/c/specs"
_REFUSALS = [
    pytest.param(_foreign, ["specs", "init", "--context", "c"], "--replace-foreign", id="AC4.4-foreign-tree-non-tty"),
    pytest.param(_symlinked, ["specs", "init", "--context", "c"], "symlink", id="finding-7-symlinked-context-root"),
    # Every verb refuses a symlinked specs root at the one seam.
    pytest.param(_symlinked, ["specs", "upgrade", "--specs-dir", _SPECS], "symlink", id="B5-upgrade-symlinked-root"),
    pytest.param(_symlinked, ["doctor", "--specs-dir", _SPECS, "--fix"], "symlink", id="B5-doctor-fix-symlinked-root"),
    # A typo never becomes repos/alpah/.
    pytest.param(lambda r: None, ["specs", "init", "--context", "alpah"], "context list", id="B2-unregistered-context"),
    pytest.param(lambda r: None, ["specs", "init"], "specs init --context` with it", id="ADR-0045-no-context-resolved"),
]  # fmt: skip


@pytest.mark.parametrize(("plant", "argv", "text"), _REFUSALS)
def test_a_refusal_names_its_fix_and_writes_nothing(
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    plant: Callable[[Path], object],
    argv: list[str],
    text: str,
) -> None:
    monkeypatch.setattr(sys, "prefix", str(repo.parent / "host-venv"))  # no workspace CLI
    plant(repo)
    workspace = repo.parents[1]
    before = _snapshot(workspace)

    result = _runner.invoke(app, argv)

    assert result.exit_code != 0 and text in result.output, result.output
    assert _snapshot(workspace) == before


def test_specs_init_writes_every_law_rendered(repo: Path) -> None:
    """specs/AGENTS.md carries the canon
    table; no law file `specs init` writes
    (specs tree and repo law) keeps a registry placeholder."""
    assert _runner.invoke(app, ["specs", "init", "--context", "c"]).exit_code == 0

    assert "| Area | Members |" in read_text(repo / "specs" / "AGENTS.md")
    raw = [
        f"{path.relative_to(repo)}: {marker}"
        for path in sorted(repo.rglob("*.md"))
        if ".git" not in path.parts
        for marker in _PLACEHOLDERS
        if marker in read_text(path)
    ]
    assert raw == []
