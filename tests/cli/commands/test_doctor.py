"""A doctor fix line CLEARS its own finding.

A fix line that is one runnable command says nothing about what the
command DOES: ``rm -rf specs/audits/<audit>`` is one executable command, passes the
gate, and destroys the record the finding exists to protect. This module closes the gap
by EXECUTING each fix line against a tree where the finding was planted, and re-running
the very rule that emitted it.

Every planted finding's description also passes the dead-verb scanner
(``features.specs.citations``).

Two verdicts, one per rule class:

* a rule that carries ``fix_help`` — the command runs (``bash -c``, cwd = the fixture)
  and the rule must then emit nothing;
* a rule that carries none — its remedy is judgment, so every finding it emits must be
  WARNING: a warning never exits 1, so the operator is informed, never stalled.

The registry below is the census: a rule with no plant is skipped with the reason it
cannot be exercised here, and the census test pins that every rule is accounted for.

size: MEDIUM.
"""

from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import site
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from dadaia_workspace import container
from dadaia_workspace.cli.commands.doctor import (
    _build_specs_doctor,
    _ledgers_section,
    _specs_section,
)
from dadaia_workspace.cli.help_digest import command_paths
from dadaia_workspace.cli.main import app
from dadaia_workspace.core import platform
from dadaia_workspace.core.cli_line import fix_line
from dadaia_workspace.core.doctor_rules import Rule, SectionFinding, rule_fix, run_section
from dadaia_workspace.core.specs_version import CANONICAL_SPECS_VERSION
from dadaia_workspace.core.workspace_layout import LEVEL1_SEEDS, occupied, provisioned_zones
from dadaia_workspace.features.spec_context.doctor import DoctorService
from dadaia_workspace.features.specs import canon
from dadaia_workspace.features.specs.citations import dead_verb_citations
from dadaia_workspace.features.specs.doctor import SpecsDoctor
from dadaia_workspace.features.specs.rules import RULES as SPECS_RULES
from dadaia_workspace.infrastructure.git_subprocess import GitSubprocessClient
from tests.features.specs.test_doctor import _make_clean_specs_tree
from tests.fixtures.harness_env import run_bash, suite_env
from tests.fixtures.stores import context_store, own_venv_python, own_venv_workspace
from tests.helpers import worktree_ws
from tests.helpers.cli_root import live_root
from tests.helpers.oslib import link, read_text, run, write_text
from tests.helpers.oslib import read_text as os_read_text
from tests.helpers.oslib import write_text as os_write_text

_RELEASE = "1.2.3"


@dataclass(frozen=True)
class Plant:
    """How to make one rule fire, and how to fill its fix line's ``<placeholders>``."""

    plant: Callable[[Path], None]
    substitutions: dict[str, str] = field(default_factory=dict)


def _plant_missing_memory_document(root: Path) -> None:
    (root / "specs" / "memory" / "QUALITY.md").unlink()


def _plant_headingless_memory_document(root: Path) -> None:
    quality = root / "specs" / "memory" / "QUALITY.md"
    write_text(quality, "---\nslug: quality\n---\n\nno heading here\n")


def _plant_nothing(root: Path) -> None:
    """The fixture already carries it (no audits/, bugs/ dirs; no backlog/_archive/)."""


def _plant_placeholder_atom(root: Path) -> None:
    atom = root / "specs" / "memory" / "product" / "testarea" / "raw.md"
    write_text(atom, "---\nslug: SLUG_PLACEHOLDER\n---\n# TITLE_PLACEHOLDER\n")


def _plant_missing_root_agents(root: Path) -> None:
    (root / "specs" / "AGENTS.md").unlink(missing_ok=True)


def _plant_fixed_block_gone(root: Path) -> None:
    """A memory document whose fixed law block was deleted by hand."""
    quality = root / "specs" / "memory" / "QUALITY.md"
    text = read_text(quality)
    head, _, rest = text.partition("<!-- dadaia:fixed slop-tests -->")
    write_text(quality, head + rest.partition("<!-- /dadaia:fixed slop-tests -->\n")[2])


def _plant_fixed_block_drifted(root: Path) -> None:
    """A memory document whose fixed law block was edited by hand."""
    quality = root / "specs" / "memory" / "QUALITY.md"
    text = read_text(quality)
    write_text(
        quality,
        text.replace(
            "<!-- dadaia:fixed slop-tests -->\n", "<!-- dadaia:fixed slop-tests -->\n- edited\n"
        ),
    )


def _plant_gitflow_gone(root: Path) -> None:
    """A current dadaia tree whose constitution frontmatter has no gitflow block."""
    constitution = root / "specs" / "constitution.md"
    write_text(
        constitution,
        f"---\nspecs_pattern_version: {CANONICAL_SPECS_VERSION}\n---\n" + read_text(constitution),
    )


def _plant_status_line_gone(root: Path) -> None:
    """A 173-line TASKS.md with a lowercase status token on line 3, and a SPEC.md with
    no status line: both fire."""
    release = root / "specs" / "releases" / _RELEASE / "rc-1"
    write_text(release / "SPEC.md", "# Spec\n\nContent.\n")
    write_text(release / "TASKS.md", "# Tasks\n\n**Status:** approved\n" + "- t\n" * 170)


def _plant_dispositioned_audit(root: Path) -> None:
    audit = root / "specs" / "audits" / "20260101-lifecycle"
    audit.mkdir(parents=True)
    (root / "specs" / "audits" / "_archive").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "audits" / "_archive" / "audits_histo.jsonl").touch()
    write_text(audit / "AUDIT.md", "# Audit\n")
    write_text(
        audit / "FINDINGS.jsonl",
        json.dumps(
            {
                "id": "20260101-lifecycle-F001",
                "pillar": "specs",
                "severity": "LOW",
                "refs": ["specs/constitution.md"],
                "claim": "a claim",
                "evidence": "an evidence line",
                "disposition": "resolved",
                "release": _RELEASE,
                "reason": None,
            }
        )
        + "\n",
    )


def _plant_legacy_state_name(root: Path) -> None:
    """The legacy state-file name, renamed by `doctor --fix`."""
    state = root / "specs" / "releases" / _RELEASE / "_RELEASE.json"
    state.rename(state.with_name("RELEASE.json"))


def _plant_stray_dotfile(root: Path) -> None:
    # Untracked and with no canon home — the case a ``git mv`` fix line could not serve
    (root / "specs" / ".DS_Store").write_bytes(b"\x00")


def _plant_orphan_wt(root: Path) -> None:
    """An unmerged orphan: a lane branch carries a commit and has no tree."""
    repo, tree = root / "repos/r", root / "worktrees/r/0.5.0/wt-hotfix-b"
    worktree_ws.git(repo, "checkout", "-q", "feature/0.5.0")
    worktree_ws.git(repo, "worktree", "add", "-q", "-b", "wt/0.5.0/wt-hotfix-b", str(tree))
    worktree_ws.commit(tree, "src/a.py")
    worktree_ws.git(repo, "worktree", "remove", str(tree))


#: code -> how to make it fire: the eight remedies, plus the memory-document pair
#: they share a shape with.
PLANTS: dict[str, Plant] = {
    # The doctor's own repairs, run as
    # printed (`doctor --fix --specs-dir <specs>`).
    "TREE-4": Plant(_plant_nothing),
    # The workspace section's WORKTREE rule, proven by its own test below.
    "WORKTREE": Plant(_plant_orphan_wt),
    "TREE-5": Plant(_plant_missing_root_agents),
    "SPEC-DOC-034": Plant(_plant_nothing),
    "FIXED-1": Plant(_plant_fixed_block_gone),
    "FIXED-2": Plant(_plant_fixed_block_drifted),
    "TREE-3": Plant(_plant_missing_memory_document),
    "SPEC-DOC-046": Plant(_plant_legacy_state_name),
}


def _git(root: Path, *args: str) -> None:
    run(
        ["git", *args],
        cwd=root,
        check=True,
        env=suite_env(
            {}, root, overrides={"PATH": "/usr/bin:/bin", "GIT_CONFIG_GLOBAL": "/dev/null"}
        ),
    )


@pytest.fixture(scope="module")
def clean_repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A git-backed fixture tree, built once per module: a fix line may legitimately be a
    `git rm`/`git mv`."""
    root = tmp_path_factory.mktemp("clean")
    _make_clean_specs_tree(root, _RELEASE)
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "fixture@example.invalid")
    _git(root, "config", "user.name", "fixture")
    return root


@pytest.fixture
def repo(tmp_path: Path, clean_repo: Path) -> Path:
    """This test's own copy of the clean tree — every plant and fix mutates it."""
    shutil.copytree(clean_repo, tmp_path, symlinks=True, dirs_exist_ok=True)
    return tmp_path


def _doctor(root: Path) -> SpecsDoctor:
    """The specs doctor the CLI builds for *root* (templates, public tree, repo root)."""
    doctor = _build_specs_doctor(root / "specs", None, live_root())
    assert doctor is not None
    return doctor


def _run_rule(root: Path, rule: Rule[SpecsDoctor]) -> list[SectionFinding]:
    return rule.run(_doctor(root))


def _resolve(fix: str, plant: Plant) -> str:
    command = fix
    for token, value in plant.substitutions.items():
        command = command.replace(token, value)
    assert "<" not in command, f"unsubstituted placeholder left in:\n{command}"
    return command


_PLANTED_RULES: list[tuple[str, Rule[SpecsDoctor]]] = [
    (code, rule) for rule in SPECS_RULES for code in rule.codes if code in PLANTS
]


@pytest.mark.parametrize(("code", "rule"), _PLANTED_RULES, ids=[code for code, _ in _PLANTED_RULES])
def test_the_fix_line_clears_the_finding_it_was_stamped_on(
    code: str, rule: Rule[SpecsDoctor], repo: Path
) -> None:
    """Plant the finding, run the rule's OWN fix line, and the rule falls silent."""
    root = repo
    plant = PLANTS[code]
    plant.plant(root)
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "fixture")

    before = _run_rule(root, rule)
    assert before, f"{code}: the fixture did not make the rule fire"
    whole_before = _whole(root)
    if code == "TREE-3":  # one finding for one fact
        assert [f[0] for f in whole_before if "memory/QUALITY.md" in f[1]] == ["TREE-3"]
    dead = [
        v
        for issue in before
        for line in issue.message.splitlines()
        for v in dead_verb_citations(
            f"`{line}`", rel=code, command_paths=command_paths(live_root())
        )
    ]
    assert not dead, f"{code}: the finding cites a verb that does not exist: {dead}"

    if rule.fix_help is None:
        assert all(issue.verdict == "warning" for issue in before), (
            f"{code} carries no fix line, so it must never exit 1 — "
            f"got {[i.verdict for i in before]}"
        )
        return

    # Run the fix PRINTED on the finding
    # (its own, or the rule's default stamped by the doctor), never the rule default blind.
    # The fixture is no workspace: the fix names the CLI of the venv running this suite.
    (printed, *_) = run_section("specs", [rule], _doctor(root), None, root / "specs").findings
    # No `<…>` placeholder survives into a printed fix.
    assert not re.search(r"<[^<>]+>", printed.fix), f"{code}: placeholder in {printed.fix}"
    command = _resolve(printed.fix, plant)
    done = run_bash(command, cwd=root, check=False)
    # `doctor --fix` exits 1 while the fixture's unrelated findings remain; the judge is:
    # re-run the WHOLE doctor — this
    # finding (its message) is gone and the fix created no new error elsewhere.
    after = _whole(root)
    assert (code, printed.message, printed.error) not in after, (
        f"{code}: survives\n{command}\n{done.stderr}"
    )
    new_errors = {f for f in after - whole_before if f[2]}
    assert not new_errors, f"{code}: the fix created {new_errors}"


_FLOW = "gitflow: {principal: trunk, integration: next, work: work/}\n"


def _commit_constitution(root: Path, *, committed: bool, worktree: bool) -> None:
    """HEAD's constitution holds a gitflow block iff *committed*; the working copy iff *worktree*."""
    constitution = root / "specs" / "constitution.md"
    for has_block, commit in ((committed, True), (worktree, False)):
        head = f"---\nspecs_pattern_version: {CANONICAL_SPECS_VERSION}\n{_FLOW if has_block else ''}---\n"
        write_text(constitution, head + "# C\n")
        if commit:
            _git(root, "add", "-A")
            _git(root, "commit", "-qm", "constitution")


def test_gitflow_1_judges_the_committed_constitution_not_the_working_tree(repo: Path) -> None:
    """A gitflow block dropped in the working tree only is no finding; a block added only in
    the working tree is still one, worded as the gates word it."""
    _commit_constitution(repo, committed=True, worktree=False)
    assert _doctor(repo)._coherence.check_gitflow() == []

    _commit_constitution(repo, committed=False, worktree=True)
    [finding] = _doctor(repo)._coherence.check_gitflow()
    warning = GitSubprocessClient().gitflow(repo)[1]
    assert warning is not None and warning in finding.message


def test_gitflow_1_fix_is_one_agent_action_that_commits_and_performing_it_clears_it(
    repo: Path,
) -> None:
    _commit_constitution(repo, committed=False, worktree=False)
    rule = next(r for r in SPECS_RULES if "GITFLOW-1" in r.codes)
    (printed, *_) = run_section("specs", [rule], _doctor(repo), None, repo / "specs").findings
    fix = printed.fix
    assert fix.startswith("Agent action: ") and fix.count("Agent action:") == 1, fix
    assert "specs init" in fix and "commit" in fix and "constitution.md" in fix, fix
    assert not re.search(r"<[^<>]+>", fix), fix
    from dadaia_workspace.infrastructure.git_subprocess import gitflow_fix

    assert fix == gitflow_fix(repo / "specs")

    with pytest.MonkeyPatch.context() as mp:
        mp.chdir(repo)
        CliRunner().invoke(app, ["specs", "init", "--specs-dir", str(repo / "specs")])
    assert _doctor(repo)._coherence.check_gitflow() == []


def test_the_no_gitflow_warning_names_the_committed_constitution_and_hints_nothing(
    tmp_path: Path,
) -> None:
    _git(tmp_path, "init", "-q")
    warning = GitSubprocessClient().gitflow(tmp_path)[1]
    assert warning is not None and "no committed specs/constitution.md" in warning
    assert "hint:" not in warning


def test_spec_doc_046_never_clobbers_a_canonical_state_file(repo: Path) -> None:
    """With both names on disk SPEC-DOC-046 is silent, and a fix stamped before
    `_RELEASE.json` appeared re-checks and renames nothing."""
    release = repo / "specs" / "releases" / _RELEASE
    _plant_legacy_state_name(repo)
    doctor = _doctor(repo)
    [stale] = [i for i in doctor.check() if i.code == "SPEC-DOC-046"]
    write_text(release / "_RELEASE.json", "{}")
    assert [i for i in doctor.check() if i.code == "SPEC-DOC-046"] == []
    doctor.fix([stale])
    assert (release / "RELEASE.json").is_file()
    assert read_text(release / "_RELEASE.json") == "{}"


def _whole(root: Path) -> set[tuple[str, str, bool]]:
    """Every finding of the whole specs section: (code, message, error-class)."""
    report = _specs_section(_doctor(root), None)
    return {(f.code, f.message, f.error) for f in report.findings}


def _iter_fix_helps() -> list[tuple[str, Any]]:
    return [("/".join(r.codes), rule_fix(r, Path()) or None) for r in SPECS_RULES]


#: a bare ``rm`` invocation with a recursive flag, at the head of the line or of any
#: segment of a chain. ``git rm -r`` is deliberately NOT matched: it stages a removal
#: that git history still holds.
_BARE_RECURSIVE_RM = re.compile(r"(?:^|&&|;|\|)\s*rm\s+-[a-zA-Z]*r")


@pytest.mark.parametrize(("codes", "fix"), _iter_fix_helps(), ids=[c for c, _ in _iter_fix_helps()])
def test_no_fix_line_deletes_a_record_without_recording_it(codes: str, fix: str | None) -> None:
    """A bare recursive ``rm`` is never a fix: what the finding protects goes with it.

    The class, not the one line that was found: any ``rm -r``/``rm -rf``/``rm -fr``
    anywhere in the chain, not only as its opening token.
    """
    if fix is None:
        return
    assert not _BARE_RECURSIVE_RM.search(fix), (
        f"{codes}: a bare recursive `rm` destroys the subject instead of "
        "dispositioning it — chain the record step ahead of the removal, "
        "relocate instead of deleting, or drop the fix line"
    )


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    write_text(path, text)


def _append(path: Path, text: str) -> None:
    write_text(path, read_text(path) + text)


#: error findings no command can repair
#: (the remedy is the agent's content): each carries an `Agent action:` naming its file.
AGENT_ACTION: dict[str, Callable[[Path], None]] = {
    "SPEC-DOC-002": _plant_headingless_memory_document,
    "MEM-PLACEHOLDER-1": _plant_placeholder_atom,
    "SPEC-DOC-004": _plant_status_line_gone,
    "TREE-8": _plant_stray_dotfile,
    "LINT-1": lambda r: _write(r / "specs" / "memory" / "product" / "testarea" / "x.md", "# X\n"),
    "SPEC-DOC-026": lambda r: _write(r / f"specs/releases/_archive/{_RELEASE}/SPEC.md", "# S\n"),
}  # fmt: skip


@pytest.mark.parametrize("code", sorted(AGENT_ACTION))
def test_an_agent_action_names_the_file_to_change(code: str, repo: Path) -> None:
    """An unfixable error's fix is one
    `Agent action:` line naming the finding's own file — never a placeholder."""
    root = repo
    AGENT_ACTION[code](root)
    ledgers = _ledgers_section(None, root / "specs")
    found = [f for f in (*_specs_section(_doctor(root), None).findings, *ledgers.findings) if f.code == code]  # fmt: skip
    assert found, f"{code}: the fixture did not make the rule fire"
    for finding in found:
        assert finding.fix.startswith("Agent action: "), finding.fix
        assert str(repo) in finding.fix and not re.search(r"<[^<>]+>", finding.fix)


def _active_entry(slug: str, title: str, status: str) -> dict[str, object]:
    return {
        "id": slug, "title": title, "opened": "2026-08-10", "status": status,
        "description": f"{slug} needs a change.", "provenance": "operator request",
    }  # fmt: skip


def test_an_untraced_origin_id_is_cleared_by_its_printed_fix(repo: Path) -> None:
    """After the sweep, a carried entry with
    no exit is an error on the real Origin line; its printed fix writes the pointer back."""
    specs = repo / "specs"
    _write(specs / "backlog/BACKLOG.json", json.dumps(
        {"schema": "backlog-v1", "active": [_active_entry("pending", "c", "candidate")]}))  # fmt: skip
    spec = specs / "releases" / _RELEASE / "rc-1" / "SPEC.md"
    os_write_text(spec, os_read_text(spec).replace("operator-demand", "backlog:pending"))

    def origin_errors() -> list[SectionFinding]:
        found = _ledgers_section(None, specs).findings
        rows = [f for f in found if "Origin" in f.message]
        assert all(f.error for f in rows), rows  # a listing row never reaches the doctor
        return rows

    assert origin_errors() == []  # before the sweep the carried id is only listed
    state = specs / "releases" / _RELEASE / "_RELEASE.json"
    sweep = {
        "ts": "2026-01-01T00:00:00Z",
        "agent": "a",
        "kind": "summary",
        "text": "delivered: none; carried: none; backlog exits: none",
    }
    write_text(state, json.dumps({**json.loads(os_read_text(state)), "log": [sweep]}))

    [before] = origin_errors()
    assert before.message.startswith(f"releases/{_RELEASE}/rc-1/SPEC.md:5 "), before.message
    run_bash(before.fix, cwd=repo, check=True)
    assert origin_errors() == []


# ── TREE-5 remedies are honest ─────────────────────────


def _doctor_json(specs: Path, *flags: str) -> list[dict[str, str]]:
    result = CliRunner().invoke(app, ["doctor", "--json", *flags, "--specs-dir", str(specs)])
    findings: list[dict[str, str]] = json.loads(result.output)["sections"]["specs"]["findings"]
    return findings


#: Literal lines of the rendered canon table and the registry placeholders (the law's own).
_AREA_HEADER = "| Area | Members |"
_ROOT_ROW = "| root | `AGENTS.md constitution.md memory/ releases/ backlog/ bugs/ audits/ ADRs/` |"
_PLACEHOLDERS = (
    "<!-- zones -->",
    "<!-- canon -->",
    "<!-- root -->",
    "<!-- specs-canon -->",
)


def test_doctor_fix_renders_a_raw_law_copy_and_clears_its_finding(repo: Path) -> None:
    """A raw specs/AGENTS.md (the template an
    older `specs init` copied) is flagged by `dadaia doctor` as refreshable; `dadaia
    doctor --fix` renders it and the TREE-5 finding is gone."""
    specs = repo / "specs"
    public = Path(__file__).resolve().parents[3] / "dadaia_workspace" / "public"
    law = specs / "AGENTS.md"
    law.write_bytes((public / "templates" / "specs-AGENTS.md").read_bytes())

    def root_law_findings() -> list[str]:
        messages = [f["message"] for f in _doctor_json(specs) if f["code"] == "TREE-5"]
        return [m for m in messages if m.startswith("specs/AGENTS.md ")]

    before = root_law_findings()
    assert len(before) == 1 and "refreshed losslessly" in before[0], before

    _doctor_json(specs, "--fix")

    text = read_text(law)
    assert _AREA_HEADER in text and _ROOT_ROW in text
    assert not [p for p in _PLACEHOLDERS if p in text]
    assert root_law_findings() == []


def test_a_worktree_finding_is_cleared_by_its_merge_fix(tmp_path: Path) -> None:
    """An unmerged orphan wt/* carries the owner's `worktree.py merge`; its chain —
    merge refuses with the re-attach, the re-attached (unlocked) tree is still ours and
    `ready`, the reviewed merge lands — ends with no finding."""
    root = worktree_ws.make_workspace(tmp_path)
    PLANTS["WORKTREE"].plant(root)
    doctor = worktree_ws.registered_doctor(root)
    for _ in range(3):
        if not (found := doctor.check_worktrees("c")):
            break
        worktree_ws.approve(
            root, worktree_ws.git(root / "repos/r", "rev-parse", "wt/0.5.0/wt-hotfix-b").strip()
        )
        command = found[0].fix
        done = run_bash(command, cwd=root)
        if done.returncode:
            (refix,) = worktree_ws.fixes(done)
            run_bash(refix.removeprefix("fix: "), check=True)
    assert doctor.check_worktrees("c") == []


def _plant_file(entry: Path, _outside: Path) -> None:
    write_text(entry, "# mine\n")


def _plant_link(entry: Path, outside: Path) -> None:
    assert link(str(outside), entry, is_dir=False)


def _identity(entry: Path) -> tuple[int, str]:
    """lstat identity: the inode plus the link target or the content — never followed."""
    body = os.readlink(entry) if entry.is_symlink() else read_text(entry)
    return entry.lstat().st_ino, body


@pytest.mark.parametrize(
    ("present", "plant"),
    [(".dadaiaignore", _plant_file), ("prompt.md", _plant_file), ("prompt.md", _plant_link)],
    ids=["dadaiaignore", "prompt", "dangling-link"],
)
def test_the_session_lane_re_creates_missing_core_and_rewrites_none(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    present: str,
    plant: Callable[[Path, Path], None],
) -> None:
    """The SessionStart lane re-creates a missing level-1
    entry (`.dadaiaignore`, `prompt.md`, every provisioned zone) and rewrites no present one —
    a dangling link is present, never written through."""
    (tmp_path / ".dadaia" / "states").mkdir(parents=True)
    write_text(tmp_path / ".dadaia" / "states" / "spec_contexts.json", "{}")
    outside = tmp_path / "outside" / "pwned.md"
    outside.parent.mkdir()
    plant(tmp_path / present, outside)
    planted = _identity(tmp_path / present)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        container,
        "build_doctor_service",
        lambda root: DoctorService(
            context_store(root / ".dadaia/states"), GitSubprocessClient(), root
        ),
    )

    lane = CliRunner().invoke(app, ["doctor", "--fix", "--expired-only", "--quiet"])

    assert lane.exit_code == 0, lane.output
    assert all(occupied(tmp_path / name) for name in LEVEL1_SEEDS) and not outside.exists()
    assert all((tmp_path / ".dadaia" / zone.name).is_dir() for zone in provisioned_zones())
    assert _identity(tmp_path / present) == planted


@pytest.mark.slow(reason="a real doctor child process")
def test_the_real_doctor_prints_every_fix_as_one_whole_line(tmp_path: Path) -> None:
    """A workspace, a specs and a ledger finding, through a `dadaia doctor` subprocess at a long
    root with COLUMNS unset: no `fix:` line wraps."""
    ws = own_venv_workspace(tmp_path / ("w" * max(1, 61 - len(str(tmp_path)))))
    expired = ws / ".dadaia" / "tmp" / "agent" / "20200101"
    expired.mkdir(parents=True)
    os.utime(expired, (0, 0))
    specs = ws / "repos" / "demo" / "specs"
    canon.scaffold(specs, project_name="demo")
    outside = tmp_path / "outside.md"
    write_text(outside, "# Quality\n")
    (specs / "memory" / "QUALITY.md").unlink()
    assert link(str(outside), specs / "memory" / "QUALITY.md", is_dir=False)
    write_text(specs / "backlog" / "BACKLOG.json", "{}\n")
    env = {k: v for k, v in os.environ.items() if k != "COLUMNS"}
    env["PYTHONPATH"] = os.pathsep.join(
        [str(Path(canon.__file__).parents[3]), *site.getsitepackages()]
    )
    argv = [str(own_venv_python(ws)), "-m", "dadaia_workspace", "doctor", "--specs-dir", str(specs)]

    done = run(argv, cwd=ws, env=env, timeout=120)

    assert done.returncode == 1, done.stdout + done.stderr
    lines = done.stdout.splitlines()
    assert {"WS-tmp-expired", "FIXED-1", "LEDGER-BACKLOG-SCHEMA"} <= {
        ln.split(" ", 1)[0] for ln in lines
    }
    assert [ln for ln in lines if ln.startswith("fix: ")], done.stdout
    # a wrapped fix would leave a continuation line that is neither a finding nor a `fix:` line
    assert [ln for ln in lines if ln and not re.match(r"(fix: |[A-Z][A-Za-z0-9-]+ )", ln)] == []


_UNBOUND = dict.fromkeys(("DADAIA_CONTEXT", "DADAIA_SESSION_ID", "CLAUDE_CODE_SESSION_ID"))


def alive_projects(ws: Path, *names: str) -> None:
    """Register *names* ALIVE, each a main repo of its own name; no repo is made."""
    rows = [
        {"name": n, "state": "alive", "repo_slug": n, "repo_url": f"file:///nowhere/{n}.git",
         "created_at": "2026-01-01T00:00:00Z", "alive_since": "2026-01-01T00:00:00Z",
         "dead_since": None, "current_branch": None}
        for n in names
    ]  # fmt: skip
    states = ws / ".dadaia" / "states" / "spec_contexts.json"
    write_text(states, json.dumps({"schema_version": "2", "contexts": rows}))


def scaffolded(ws: Path, name: str) -> Path:
    """``repos/<name>/specs`` as ``specs init`` leaves it."""
    specs = ws / "repos" / name / "specs"
    specs.parent.mkdir(parents=True)
    run = CliRunner().invoke(app, ["specs", "init", "--specs-dir", str(specs)])
    assert run.exit_code == 0, run.output
    return specs


def stamp(specs: Path, version: int) -> None:
    constitution = specs / "constitution.md"
    current = f"specs_pattern_version: {CANONICAL_SPECS_VERSION}"
    write_text(
        constitution,
        read_text(constitution).replace(current, f"specs_pattern_version: {version}"),
    )


def _behind(ws: Path, *flags: str) -> tuple[int, dict[str, tuple[str, str]]]:
    """``doctor --json``'s exit code and its SPECS-BEHIND lines: message -> (verdict, fix)."""
    with contextlib.chdir(ws):
        run = CliRunner().invoke(app, ["doctor", *flags, "--json"], env=_UNBOUND)
    found = json.loads(run.stdout)["sections"]["workspace"]["findings"]
    lines = {f["message"]: (f["verdict"], f["fix"]) for f in found if f["code"] == "SPECS-BEHIND"}
    return run.exit_code, lines


def test_doctor_lists_every_alive_project_that_is_not_current(tmp_path: Path) -> None:
    """One warning per ALIVE project behind, none for a current one (a stray file or an
    edited law file included) or for one whose repo is gone; the exit code is untouched."""
    ws = own_venv_workspace(tmp_path / "ws")
    names = ("current", "stray", "edited", "absent", "gone", "old", "alien", "repair",
             "hop", "broken", "aside", "latin")  # fmt: skip
    specs = {n: scaffolded(ws, n) for n in names if n not in ("absent", "gone", "alien", "aside")}
    for name in ("absent", "alien", "aside"):
        (ws / "repos" / name).mkdir(parents=True)
    (ws / "repos/alien/specs").mkdir()
    (specs["hop"] / "releases" / "_ideas").mkdir()
    write_text(specs["stray"] / "notes.txt", "x\n")
    _append(specs["edited"] / "AGENTS.md", "\nOurs.\n")
    stamp(specs["old"], 13)
    write_text(ws / "repos/alien/specs/readme.md", "# not dadaia\n")
    (specs["repair"] / "memory" / "QUALITY.md").unlink()
    write_text(specs["hop"] / "releases" / "_ideas" / "AGENTS.md", "# ideas\n")
    write_text(specs["broken"] / "constitution.md", "---\n: [\n---\n")
    write_text(ws / "repos/aside/specs", "a file\n")
    (specs["latin"] / "memory" / "QUALITY.md").write_bytes(b"# Quality \xe9\n")
    alive_projects(ws, *names)

    code, lines = _behind(ws)

    cli = fix_line(ws)
    stamped = f"at stamp {CANONICAL_SPECS_VERSION} with 1 pending repair(s) or migration step(s)"
    expected = {
        "'absent' specs tree is absent": f"{cli} specs init --context absent",
        "'old' specs tree is upgradable": f"{cli} specs init --context old",
        "'alien' specs tree is foreign": f"{cli} specs init --context alien --replace-foreign",
        f"'repair' specs tree is {stamped}": f"{cli} specs init --context repair",
        f"'hop' specs tree is {stamped}": f"{cli} specs init --context hop",
    }
    broken, aside, latin = (
        next(m for m in lines if m.startswith(start))
        for start in ("'broken' specs tree is malformed", "'aside' specs tree is file", "'latin' ")
    )
    assert set(lines) == {*expected, broken, aside, latin}
    assert {m: lines[m] for m in expected} == {m: ("warning", f) for m, f in expected.items()}
    assert lines[broken][1].startswith("Agent action: repair the YAML frontmatter of ")
    assert lines[aside][1].startswith("Agent action: move ")
    assert lines[latin][1].startswith("Agent action: re-encode line 1 of ")
    assert "QUALITY.md is not valid UTF-8" in latin
    assert _behind(ws, "--specs-dir", str(specs["current"]))[1] == lines
    assert _behind(ws, "--context", "current") == (code, lines)
    assert _behind(ws, "--expired-only")[1] == {}
    alive_projects(ws, "current")
    assert _behind(ws) == (code, {})
    alive_projects(ws, "current", "absent")
    assert _behind(ws)[0] == code
    assert not [m for m in _behind(ws, "--redact")[1] if "absent'" in m]


@pytest.mark.parametrize(
    ("entry", "version"),
    [
        pytest.param("memory/product", CANONICAL_SPECS_VERSION, id="linked-dir"),
        pytest.param("memory/product", 13, id="linked-dir-upgradable"),
        pytest.param("memory/ARCHITECTURE.md", CANONICAL_SPECS_VERSION, id="linked-file"),
    ],
)
def test_the_fix_line_of_a_project_holding_a_refused_link_removes_the_link(
    tmp_path: Path, entry: str, version: int
) -> None:
    ws = own_venv_workspace(tmp_path / "ws")
    specs = scaffolded(ws, "linked")
    stamp(specs, version)
    write_text(specs / "memory" / "TECHSTACK.md", "# Tech Stack\n\nPython.\n")
    planted, outside = specs / entry, tmp_path / "outside"
    is_dir = planted.is_dir()
    shutil.move(planted, outside)
    assert link(str(outside), planted, is_dir=is_dir)
    alive_projects(ws, "linked")

    ((message, (_, fix)),) = _behind(ws)[1].items()

    assert str(planted) in message
    ran = run_bash(fix, cwd=ws)
    assert ran.returncode == 0, ran.stderr
    assert not platform.is_link(planted)
    init = f"{fix_line(ws)} specs init --context linked"
    assert [f for _, f in _behind(ws)[1].values()] == [init]


def test_a_tree_the_os_refuses_to_read_never_hides_the_other_projects(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ws = own_venv_workspace(tmp_path / "ws")
    locked = scaffolded(ws, "locked") / "constitution.md"
    (ws / "repos" / "absent").mkdir(parents=True)
    alive_projects(ws, "locked", "absent")
    real = platform.read_text

    def refusing(path: Path, *args: str) -> str:
        if path == locked:
            raise PermissionError(13, "Permission denied", str(path))
        return real(path, *args)

    monkeypatch.setattr(platform, "read_text", refusing)

    lines = _behind(ws, "--specs-dir", str(tmp_path / "nowhere"))[1]

    (refused,) = [m for m in lines if m.startswith("'locked' ")]
    assert lines[refused][1].startswith("Agent action: restore read access to ")
    assert "'absent' specs tree is absent" in lines
