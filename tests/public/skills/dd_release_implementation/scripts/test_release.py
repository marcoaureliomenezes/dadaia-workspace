"""dd-release-implementation/scripts/release.py owns _RELEASE.json,
the candidate trio and releases_histo.jsonl (the release ledger verbs
move into a stdlib skill script). Size: SMALL.

The script reads its two schemas from ``scripts/schemas/`` BESIDE itself — copies
`public stage` makes — so every test stages the folder exactly as stage does.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from unittest.mock import ANY

import pytest

from dadaia_workspace.core.cli_line import git_line, shell_line
from dadaia_workspace.infrastructure.ledger_scripts import load_owner
from tests.fixtures.harness_env import git_bash
from tests.helpers.oslib import read_text, run, spell, write_text
from tests.helpers.release_state import PLAN
from tests.helpers.skill_scripts import stage_skill_scripts

_PUBLIC = Path(__file__).resolve().parents[5] / "dadaia_workspace" / "public"
_SCRIPTS = _PUBLIC / "skills" / "dd-release-implementation" / "scripts"
_SCHEMAS = (
    _SCRIPTS / "schemas" / "release-state-v1.schema.json",
    _PUBLIC
    / "skills"
    / "dd-backlog-definition"
    / "scripts"
    / "schemas"
    / "histo-record-v1.schema.json",
)
_TRIO = ("SPEC.md", "PLAN.md", "TASKS.md")
_TS = "2026-09-22T00:00:00Z"


@pytest.fixture
def script(tmp_path: Path) -> Path:
    """The staged shape: release.py with both schema copies beside it, and the spec
    navigator's scripts projected as its sibling skill (the drift decider it imports)."""
    return (
        stage_skill_scripts(
            "dd-release-implementation",
            tmp_path / "skills" / "dd-release-implementation" / "scripts",
        )
        / "release.py"
    )


def _run(script: Path, *argv: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    return run([sys.executable, str(script), *argv], check=False, cwd=str(cwd) if cwd else None)


#: The live candidate's two milestone stamps: what a state in CLOSURE has logged.
_RC1_MILESTONES = [
    {"ts": f"2026-01-0{day}T00:00:00Z", "agent": "release.py", "kind": "milestone",
     "candidate": "rc-1", "milestone": name, "sha": sha, "text": f"Candidate {name} at {sha}."}
    for day, name, sha in ((1, "defined", "aaaaaaa"), (2, "implemented", "beef123"))
]  # fmt: skip


def _state(release_id: str, **over: object) -> dict[str, object]:
    document: dict[str, object] = {
        "schema": "release-state-v1",
        "release": release_id,
        "phase": "DEFINITION",
        "defined": None,
        "implemented": None,
        "shipped": None,
        "log": [],
    }
    document.update(over)
    return document


def _release(specs: Path, release_id: str, **over: object) -> Path:
    """One live release directory: its state document and the candidate's trio."""
    release_dir = specs / "releases" / release_id
    (release_dir / "rc-1").mkdir(parents=True, exist_ok=True)
    for name in _TRIO:
        body = {"TASKS.md": "- [x] T-1 — done\n", "PLAN.md": PLAN}.get(
            name, "**Origin:** operator-demand\n"
        )
        write_text(
            release_dir.joinpath("rc-1", name), f"# {name}\n\n**Status:** Approved\n\n{body}"
        )
    write_text(
        release_dir.joinpath("_RELEASE.json"),
        json.dumps(_state(release_id, **over), indent=2, ensure_ascii=False) + "\n",
    )
    return release_dir


def _specs(root: Path) -> Path:
    specs = root / "specs"
    (specs / "releases" / "_archive").mkdir(parents=True, exist_ok=True)
    write_text(specs / "releases" / "_archive" / "releases_histo.jsonl", "")
    return specs


def _read(path: Path) -> dict[str, object]:
    document: dict[str, object] = json.loads(read_text(path))
    return document


def _tree_hash(root: Path) -> list[tuple[str, str]]:
    """Every file under *root* as (relative posix path, sha256) — the transaction probe."""
    return sorted(
        (
            p.relative_to(root).as_posix(),
            hashlib.sha256(p.read_bytes()).hexdigest(),
        )
        for p in root.rglob("*")
        if p.is_file()
    )


# ── new ───────────────────────────────────────────────────────────────────────


def test_new_writes_the_spec_stub_and_the_state_in_one_act(script: Path, tmp_path: Path) -> None:
    """A U+2028 inside a bug record is text, not a line break: the bugs: origin seeds the SPEC from
    it."""
    specs = _specs(tmp_path)
    bug = {"id": "ls-probe", "title": "t\u2028x", "repro": "r"}
    (specs / "bugs").mkdir()
    write_text(specs / "bugs/BUGS.jsonl", json.dumps(bug, ensure_ascii=False) + "\n")
    result = _run(script, "new", "0.6.0", "--specs", str(specs), "--origin", "bugs:ls-probe")
    assert result.returncode == 0, result.stderr
    release_dir = specs / "releases" / "0.6.0"
    spec_md = read_text(release_dir / "rc-1/SPEC.md")
    assert "**Status:** Draft" in spec_md and "### FR1 — t\u2028x" in spec_md
    assert sorted(p.name for p in release_dir.iterdir()) == ["_RELEASE.json", "rc-1"]
    state = _read(release_dir / "_RELEASE.json")
    assert state["schema"] == "release-state-v1"
    assert state["phase"] == "DEFINITION"
    assert state["release"] == "0.6.0"
    assert "rc" not in state


def test_new_refuses_a_second_live_release_with_one_fix_line(script: Path, tmp_path: Path) -> None:
    """Exactly one live release, ever. The refusal writes nothing."""
    specs = _specs(tmp_path)
    _release(specs, "0.5.0")
    before = _tree_hash(specs)
    result = _run(script, "new", "0.6.0", "--specs", str(specs))
    assert result.returncode == 1
    assert "0.5.0" in result.stderr
    fixes = [line for line in result.stderr.splitlines() if line.startswith("fix: ")]
    assert len(fixes) == 1, result.stderr
    assert not (specs / "releases" / "0.6.0").exists()
    assert _tree_hash(specs) == before


_SEVERAL = (
    "multiple live release directories carry _RELEASE.json: 0.5.0, 0.6.0 — exactly one is allowed"
)


def _fix_several(specs: Path) -> str:
    return (
        f"Agent action: keep one of 0.5.0, 0.6.0 live under {specs / 'releases'};"
        " ship or move out the others"
    )


def test_check_refuses_several_live_releases_naming_each_and_the_act(
    script: Path, tmp_path: Path
) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0")
    _release(specs, "0.6.0")
    result = _run(script, "check", "--specs", str(specs), "--json")
    assert result.returncode == 1
    found = [f for f in json.loads(result.stdout) if "multiple live" in f["message"]]
    assert [(f["message"], f["fix"]) for f in found] == [(_SEVERAL, _fix_several(specs))]


def test_a_verb_refuses_several_live_releases_with_the_one_fix_line(
    script: Path, tmp_path: Path
) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0")
    _release(specs, "0.6.0")
    result = _run(script, "phase", "IMPLEMENTATION", "--specs", str(specs))
    assert result.returncode == 1
    assert f"[error] {_SEVERAL}" in result.stderr
    assert [ln for ln in result.stderr.splitlines() if ln.startswith("fix: ")] == [
        f"fix: {_fix_several(specs)}"
    ]


def test_a_live_spec_in_definition_passes_check_with_no_bug_window_section(
    script: Path, tmp_path: Path
) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0", phase="DEFINITION")
    spec_md = specs / "releases" / "0.5.0" / "rc-1" / "SPEC.md"
    write_text(
        spec_md, "# SPEC\n\n**Status:** Draft\n\n**Origin:** operator-demand\n\n## 1. Problem\n"
    )
    found = _run(script, "check", "--specs", str(specs))
    assert found.returncode == 0, found.stdout + found.stderr
    assert "releases/0.5.0/rc-1/SPEC.md:1 " not in found.stdout


def test_a_verb_with_no_live_release_hands_new_to_the_agent(script: Path, tmp_path: Path) -> None:
    """With no live release the one fix is the agent's `new`, version unchosen."""
    specs = _specs(tmp_path)
    result = _run(script, "phase", "IMPLEMENTATION", "--specs", str(specs))
    assert result.returncode == 1
    assert result.stderr.splitlines()[-1] == (
        f"fix: Agent action: run `{shell_line(sys.executable, str(script), 'new', '--specs', str(specs))}` "
        "with the release version you choose"
    )


def test_new_births_the_stacked_candidate_on_a_closed_live_release(
    script: Path, tmp_path: Path
) -> None:
    """`new <id>` on the live release in CLOSURE births the next candidate's folder on a SPEC
    stub, never touches the closed candidate, resets phase to DEFINITION and leaves the
    milestones standing (`phase IMPLEMENTATION` restamps `defined`)."""
    specs = _specs(tmp_path)
    release_dir = _release(
        specs,
        "0.5.0",
        phase="CLOSURE",
        defined={"sha": "aaaaaaa", "ts": "2026-01-01T00:00:00Z"},
        implemented={"sha": "beef123", "ts": "2026-01-02T00:00:00Z"},
        log=_RC1_MILESTONES,
    )
    closed = _tree_hash(release_dir / "rc-1")
    result = _run(script, "new", "0.5.0", "--specs", str(specs))
    assert result.returncode == 0, result.stderr
    assert "**Status:** Draft" in read_text(release_dir / "rc-2/SPEC.md")
    assert sorted(p.name for p in (release_dir / "rc-2").iterdir()) == ["SPEC.md"]
    assert _tree_hash(release_dir / "rc-1") == closed
    state = _read(release_dir / "_RELEASE.json")
    assert state["phase"] == "DEFINITION"
    assert state["defined"] == {"sha": "aaaaaaa", "ts": "2026-01-01T00:00:00Z"}
    assert state["implemented"] == {"sha": "beef123", "ts": "2026-01-02T00:00:00Z"}
    notes = [entry["text"] for entry in state["log"] if entry["kind"] == "note"]
    assert notes == ["Candidate born on 0.5.0 (stacked on the closed prior candidate)"]


def test_new_refuses_the_same_id_while_its_candidate_is_open(script: Path, tmp_path: Path) -> None:
    """A candidate is stacked only on a CLOSURE state: mid-IMPLEMENTATION the live trio
    is still being worked, and the refusal names the phase verb that unblocks it."""
    specs = _specs(tmp_path)
    _release(specs, "0.5.0", phase="IMPLEMENTATION")
    before = _tree_hash(specs)
    result = _run(script, "new", "0.5.0", "--specs", str(specs))
    assert result.returncode == 1
    assert "IMPLEMENTATION" in result.stderr
    fixes = [line for line in result.stderr.splitlines() if line.startswith("fix: ")]
    assert len(fixes) == 1 and "phase CLOSURE" in fixes[0], result.stderr
    assert _tree_hash(specs) == before


def test_new_refuses_a_non_semver_id(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    assert _run(script, "new", "v0.6.0", "--specs", str(specs)).returncode == 1


# ── phase ─────────────────────────────────────────────────────────────────────


def test_phase_implementation_stamps_defined(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0")
    result = _run(script, "phase", "IMPLEMENTATION", "--specs", str(specs))
    assert result.returncode == 0, result.stderr
    state = _read(specs / "releases" / "0.5.0" / "_RELEASE.json")
    assert state["phase"] == "IMPLEMENTATION"
    assert isinstance(state["defined"], dict)
    assert set(state["defined"]) == {"ts"}


def test_phase_closure_stamps_the_implemented_milestone(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0", phase="IMPLEMENTATION")
    result = _run(script, "phase", "CLOSURE", "--specs", str(specs))
    assert result.returncode == 0, result.stderr
    state = _read(specs / "releases" / "0.5.0" / "_RELEASE.json")
    assert state["phase"] == "CLOSURE"
    assert state["implemented"] == {"ts": state["implemented"]["ts"]}
    # the slot holds the live candidate's stamp; the log keeps every one.
    assert state["log"][-1] == {"ts": ANY, "agent": "release.py", "kind": "milestone",
                                "candidate": "rc-1", "milestone": "implemented",
                                "text": ANY}  # fmt: skip


def test_phase_implementation_refuses_an_unapproved_trio(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    release_dir = _release(specs, "0.5.0")
    write_text(release_dir / "rc-1/PLAN.md", "# PLAN\n\n**Status:** Draft\n")
    result = _run(script, "phase", "IMPLEMENTATION", "--specs", str(specs))
    assert result.returncode == 1
    assert "PLAN.md" in result.stderr


def test_phase_refuses_a_sha_flag(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0")
    assert (
        _run(script, "phase", "IMPLEMENTATION", "--sha", "zz", "--specs", str(specs)).returncode
        == 2
    )


# ── check ─────────────────────────────────────────────────────────────────────


def test_check_is_clean_on_a_valid_tree(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0", phase="IMPLEMENTATION")
    result = _run(script, "check", "--specs", str(specs))
    assert result.returncode == 0, result.stdout


@pytest.mark.parametrize(
    ("log", "needle"),
    [
        ([("new", "note"), ("x", "dispositions")], "dispositions"),
        ([("x", "dispositions"), ("new", "note")], None),
    ],
)
def test_check_judges_a_definition_release(
    script: Path, tmp_path: Path, log: list[tuple[str, str]], needle: str | None
) -> None:
    """A closure entry after the candidate's birth note is a finding under DEFINITION;
    a stacked candidate's inherited closure entries, logged before its birth, are not."""
    specs = _specs(tmp_path)
    entries = [{"ts": _TS, "agent": f"release.py {a}", "kind": k, "text": k} for a, k in log]
    _release(specs, "0.5.0", log=entries)
    result = _run(script, "check", "--specs", str(specs))
    if needle:
        assert result.returncode == 1 and needle in result.stdout, result.stdout
    else:
        assert result.returncode == 0, result.stdout


def test_a_definition_finding_stamps_the_commit_that_touched_the_trio(
    script: Path, tmp_path: Path
) -> None:
    """The phase fix is the plain verb: no commit is named, since none is stored."""
    root, specs, _ = _memory_repo(tmp_path, script)
    entries = [  # a closure entry logged after the birth note; the trio's bytes unchanged
        {"ts": _TS, "agent": f"release.py {a}", "kind": k, "text": k}
        for a, k in (("new", "note"), ("x", "dispositions"))
    ]
    _release(specs, "0.5.0", log=entries)
    write_text(root / "dadaia_workspace/features/alpha/core.py", "x = 3\n")
    _git(root, "commit", "-qam", "implementation after the trio")
    fixes = [
        f["fix"] for f in json.loads(_run(script, "check", "--json", "--specs", str(specs)).stdout)
    ]
    assert fixes and all(
        f.endswith(f"phase IMPLEMENTATION --specs {spell(str(specs))}") for f in fixes
    ), fixes


def test_check_reports_a_schema_violation_and_emits_json(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    release_dir = _release(specs, "0.5.0")
    write_text(
        release_dir.joinpath("_RELEASE.json"),
        json.dumps({"schema": "release-state-v1", "release": "0.5.0"}) + "\n",
    )
    result = _run(script, "check", "--specs", str(specs), "--json")
    assert result.returncode == 1
    findings = json.loads(result.stdout)
    assert findings and all(f["code"] == "LEDGER-RELEASE-SCHEMA" for f in findings)


def test_check_reports_out_of_order_log_timestamps(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    _release(
        specs,
        "0.5.0",
        phase="IMPLEMENTATION",
        log=[
            {"ts": "2026-02-01T00:00:00Z", "agent": "a", "kind": "note", "text": "later"},
            {"ts": "2026-01-01T00:00:00Z", "agent": "a", "kind": "note", "text": "earlier"},
        ],
    )
    result = _run(script, "check", "--specs", str(specs))
    assert result.returncode == 1
    assert "precedes" in result.stdout


def test_check_finds_the_specs_tree_by_walking_up_from_cwd(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    (tmp_path / ".git").mkdir()
    _release(specs, "0.5.0", phase="IMPLEMENTATION")
    nested = tmp_path / "a" / "b"
    nested.mkdir(parents=True)
    assert _run(script, "check", cwd=nested).returncode == 0


# ── every refusal carries exactly one runnable `fix:` ─────────────────────────


def _in_phase(root: Path, script: Path, phase: str) -> Path:
    """A tree whose next verb runs: DEFINITION open, IMPLEMENTATION done, CLOSURE reconciled."""
    if phase == "CLOSURE":
        return _reconciled_closure(root, script)
    specs = _specs(root)
    _release(specs, "0.5.0", phase=phase)
    return specs


@pytest.mark.parametrize(
    ("phase", "argv"),
    [
        ("DEFINITION", ("phase", "CLOSURE")),
        ("IMPLEMENTATION", ("phase", "IMPLEMENTATION")),
        ("CLOSURE", ("phase", "DEFINITION")),
        ("CLOSURE", ("phase", "ARCHIVED")),
        ("DEFINITION", ("ship", "--pr", "7")),
        ("IMPLEMENTATION", ("ship", "--pr", "7")),
        ("CLOSURE", ("ship", "--pr", "zero")),
    ],
)
def test_every_refusal_carries_one_fix_that_is_not_itself_refused(
    script: Path, tmp_path: Path, phase: str, argv: tuple[str, ...]
) -> None:
    """A refusal exits 1, writes nothing, prints one `fix:` — and that fix, run as printed in the
    same state, is not refused; under a spaced specs path too."""
    specs = _in_phase(tmp_path / "a b", script, phase)
    _git(specs.parent.parent, "init", "-q", specs.parent.name)
    _git(
        specs.parent,
        "-c",
        "user.name=t",
        "-c",
        "user.email=t@t.invalid",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        "base",
    )
    before = _tree_hash(specs)
    result = _run(script, *argv, "--specs", str(specs))
    assert result.returncode == 1, result.stdout
    assert _tree_hash(specs) == before
    fixes = [
        line.removeprefix("fix: ")
        for line in result.stderr.splitlines()
        if line.startswith("fix: ")
    ]
    assert len(fixes) == 1, result.stderr
    # no `<n>` — the PR number is the operator's act, supplied as it says.
    act = re.fullmatch(r"Agent action: run `(.+)` with --pr set to the promote PR's .+", fixes[0])
    command = f"{act[1]} --pr 7" if act else fixes[0]
    assert "<" not in fixes[0] and (act is not None) == (phase == "CLOSURE"), fixes[0]
    command = command.replace("$(git rev-parse --short HEAD)", "abc1234")
    done = run([git_bash(), "-c", command])
    assert done.returncode == 0, (command, done.stderr)


# ── memory ────────────────────────────────────────────────────────────────────


_ATOM = "---\nslug: {0}\ntitle: {0}\ntldr: {0}\nsummary: {0}\ntags: [{0}]\nsources:\n  - dadaia_workspace/features/{0}/**\n---\n\n# {0}\n"


def _git(root: Path, *argv: str) -> str:
    return run(["git", *argv], cwd=root, check=True).stdout.strip()


_PASS = "chore(release): rc-1 memory pass recorded — 1 reviewed, 0 changed"


def _memory_repo(
    tmp_path: Path, script: Path, prior: tuple[str, str] | None = None
) -> tuple[Path, Path, str]:
    """A git repo whose one atom `alpha` covers `features/alpha`, committed at *base*;
    the live release is in CLOSURE, its IMPLEMENTATION phase commit is base, and the code moved since;
    *prior* (release, candidate) puts that candidate's memory pass before base."""
    root = tmp_path / "repo"
    specs = _specs(root)
    code = root / "dadaia_workspace" / "features" / "alpha" / "core.py"
    code.parent.mkdir(parents=True)
    write_text(code, "x = 1\n")
    atom = specs / "memory" / "product" / "platform" / "alpha.md"
    atom.parent.mkdir(parents=True)
    write_text(atom, _ATOM.format("alpha"))
    _git(root.parent, "init", "-q", root.name)
    _git(root, "config", "user.email", "fixture@example.invalid")
    _git(root, "config", "user.name", "fixture")
    if prior:
        write_text(root / "older.txt", "x\n")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "older")
        (specs / "releases" / prior[0]).mkdir(parents=True)
        write_text(specs / "releases" / prior[0] / "milestone.md", "x\n")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", _PASS.replace("rc-1", prior[1]))
        write_text(code, "x = 0\n")
        _git(root, "commit", "-qam", "lane landed between the candidates")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "--allow-empty", "-m", "chore(release): rc-1 phase IMPLEMENTATION")
    base = _git(root, "rev-parse", "HEAD")
    _release(specs, "0.5.0", phase="CLOSURE", defined={"ts": _TS}, implemented={"ts": _TS})
    write_text(code, "x = 2\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "code moved")
    return root, specs, base


def _reconciled_closure(tmp_path: Path, script: Path) -> Path:
    """`_memory_repo` with its one atom rewritten and the `memory` entry recorded: ready."""
    root, specs, _ = _memory_repo(tmp_path, script)
    atom = specs / "memory" / "product" / "platform" / "alpha.md"
    write_text(atom, _ATOM.format("alpha") + "rewritten\n")
    _git(root, "commit", "-qam", "atom reconciled")
    assert _memory(script, root, specs, changed="alpha").returncode == 0
    return specs


def _memory(script: Path, root: Path, specs: Path, **lists: str):
    argv = [f"--{name}={value}" for name, value in lists.items()]
    return _run(script, "memory", *argv, "--specs", str(specs), cwd=root)


def _log(specs: Path) -> list[dict[str, object]]:
    return _read(specs / "releases" / "0.5.0" / "_RELEASE.json")["log"]  # type: ignore[return-value]


def test_memory_prints_the_subject_its_commit_carries(script: Path, tmp_path: Path) -> None:
    root, specs, _ = _memory_repo(tmp_path, script)
    result = _memory(script, root, specs, reviewed="alpha", changed="")
    assert result.returncode == 0, result.stderr
    assert "commit subject: chore(release): rc-1 memory pass recorded" in result.stdout.splitlines()


def test_memory_derives_its_window_and_records_since_and_until(
    script: Path, tmp_path: Path
) -> None:
    root, specs, base = _memory_repo(tmp_path, script)
    write_text(
        specs / "memory" / "product" / "platform" / "alpha.md",
        _ATOM.format("alpha") + "rewritten\n",
    )
    _git(root, "commit", "-qam", "atom reconciled")

    result = _memory(script, root, specs, reviewed="", changed="alpha")

    assert result.returncode == 0, result.stderr
    entry = _log(specs)[-1]
    assert entry["kind"] == "memory"
    assert entry["since"] == base
    assert entry["until"] == _git(root, "rev-parse", "HEAD")
    assert entry["reviewed"] == [] and entry["changed"] == ["alpha"]
    assert _run(script, "check", "--specs", str(specs)).returncode == 0


def test_a_memory_rerun_over_the_same_window_appends_nothing(script: Path, tmp_path: Path) -> None:
    specs = _reconciled_closure(tmp_path, script)
    root = specs.parent
    before = [json.dumps(e, sort_keys=True) for e in _log(specs) if e["kind"] == "memory"]

    result = _memory(script, root, specs, changed="alpha")

    assert result.returncode == 0, result.stderr
    after = [json.dumps(e, sort_keys=True) for e in _log(specs) if e["kind"] == "memory"]
    assert after == before


def test_the_first_memory_run_at_the_implementation_phase_commit_records_its_entry(
    script: Path, tmp_path: Path
) -> None:
    """With HEAD at the IMPLEMENTATION phase commit and no memory entry yet, the run is
    the first reconciliation, never "already reconciled": it records since == until."""
    root, specs, _ = _memory_repo(tmp_path, script)
    write_text(
        specs / "releases/0.5.0/milestone.md", "x\n"
    )  # a milestone commit touches its release folder
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "chore(release): rc-1 phase IMPLEMENTATION")
    head = _git(root, "rev-parse", "HEAD")

    result = _memory(script, root, specs, reviewed="alpha", changed="")

    assert result.returncode == 0, result.stderr
    entries = [e for e in _log(specs) if e["kind"] == "memory"]
    assert [(e["since"], e["until"]) for e in entries] == [(head, head)]


def test_memory_takes_no_caller_chosen_window_or_worklist(script: Path, tmp_path: Path) -> None:
    """The caller no longer picks the window: `--since` and `--worklist` are gone."""
    root, specs, base = _memory_repo(tmp_path, script)
    for flag in (["--since", base], ["--worklist", str(tmp_path / "empty.json")]):
        result = _run(script, "memory", *flag, "--reviewed=alpha", "--specs", str(specs), cwd=root)
        assert result.returncode == 2, flag
    assert _log(specs) == []


def test_memory_refuses_an_empty_closure_over_a_moved_window(script: Path, tmp_path: Path) -> None:
    """The code moved since defined.sha, so the derived worklist names `alpha` — a
    closure dispositioning nothing is refused."""
    root, specs, _ = _memory_repo(tmp_path, script)

    result = _memory(script, root, specs, reviewed="", changed="")

    assert result.returncode == 1
    assert "'alpha'" in result.stderr
    assert _log(specs) == []


def test_memory_refuses_a_record_that_leaves_one_memory_file_unnamed(
    script: Path, tmp_path: Path
) -> None:
    """The photo page and the canonical files are named like any atom."""
    root, specs, _ = _memory_repo(tmp_path, script)
    for name in ("AGENTS.md", "ARCHITECTURE.md", "QUALITY.md", "product/index.md"):
        write_text(specs / "memory" / name, "# x\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "memory files")

    refused = _memory(script, root, specs, reviewed="alpha,index,QUALITY", changed="")

    assert refused.returncode == 1
    (fix,) = [ln for ln in refused.stderr.splitlines() if ln.startswith("fix: ")]
    assert "'ARCHITECTURE'" in fix and "'index'" not in fix, fix
    assert _log(specs) == []
    result = _memory(script, root, specs, reviewed="alpha,index,QUALITY,ARCHITECTURE", changed="")
    assert result.returncode == 0, result.stderr
    assert _log(specs)[-1]["reviewed"] == ["alpha", "index", "QUALITY", "ARCHITECTURE"]


def test_memory_refuses_a_name_that_is_no_memory_file(script: Path, tmp_path: Path) -> None:
    root, specs, _ = _memory_repo(tmp_path, script)

    result = _memory(script, root, specs, reviewed="alpha", changed="ghost")

    assert result.returncode == 1
    assert "'ghost' is no memory file's slug" in result.stderr
    assert _log(specs) == []


def _unit(root: Path, name: str) -> str:
    """Commit a tracked unit no atom covers; returns its path."""
    (root / f"dadaia_workspace/features/{name}").mkdir(parents=True)
    write_text(root / f"dadaia_workspace/features/{name}/core.py", "y = 1\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", f"{name} unit")
    return f"dadaia_workspace/features/{name}"


def _cover(root: Path, specs: Path, name: str) -> None:
    write_text(specs / f"memory/product/platform/{name}.md", _ATOM.format(name))
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", f"{name} atom")


def _fix(result) -> str:
    return next(ln for ln in result.stderr.splitlines() if ln.startswith("fix:"))


def test_memory_names_the_atom_act_for_an_uncovered_unit_without_its_path(
    script: Path, tmp_path: Path
) -> None:
    root, specs, _ = _memory_repo(tmp_path, script)
    unit = _unit(root, "beta")

    result = _memory(script, root, specs, reviewed="alpha", changed="")

    assert result.returncode == 1 and f"unit '{unit}' is covered by no atom" in result.stderr
    fix = _fix(result)
    assert "write an atom whose `sources` glob covers the unit" in fix and unit not in fix, fix
    assert _log(specs) == []


def test_memory_accepts_the_atom_written_in_the_window_for_a_unit_that_predates_it(
    script: Path, tmp_path: Path
) -> None:
    """The unit lies before the window's start; the atom created in the window is `changed`."""
    root, specs, _ = _memory_repo(tmp_path, script)
    _unit(root, "beta")
    write_text(specs / "releases/0.5.0/milestone.md", "x\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "chore(release): rc-1 phase IMPLEMENTATION")
    refused = _memory(script, root, specs, reviewed="alpha", changed="")
    _cover(root, specs, "beta")

    result = _memory(script, root, specs, reviewed="alpha", changed="beta")

    assert refused.returncode == 1 and "beta" in refused.stderr
    assert result.returncode == 0, result.stderr
    assert [e["changed"] for e in _log(specs) if e["kind"] == "memory"] == [["beta"]]


def test_memory_refuses_a_stranger_atom_whose_file_did_not_move_in_the_window(
    script: Path, tmp_path: Path
) -> None:
    root, specs, _ = _memory_repo(tmp_path, script)

    result = _memory(script, root, specs, reviewed="alpha", changed="ghost")

    assert result.returncode == 1 and "'ghost' is no memory file's slug" in result.stderr
    assert "memory" in _fix(result) and "drift" in _fix(result)


def test_memory_refuses_a_changed_slug_whose_atom_never_moved(script: Path, tmp_path: Path) -> None:
    """A `changed` atom git says did not move over since..HEAD changed nothing."""
    root, specs, _ = _memory_repo(tmp_path, script)

    result = _memory(script, root, specs, reviewed="", changed="alpha")

    assert result.returncode == 1
    assert "did not move" in result.stderr
    assert _log(specs) == []


def test_memory_opens_the_next_window_at_the_previous_until(script: Path, tmp_path: Path) -> None:
    """The second reconciliation starts where the first closed, and names every memory file
    though no code moved since."""
    root, specs, _ = _memory_repo(tmp_path, script)
    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0
    _git(root, "commit", "-qam", _PASS.replace("rc-1", "rc-0"))  # a previous candidate's pass
    recorded = _git(root, "rev-parse", "HEAD")

    result = _memory(script, root, specs, reviewed="alpha", changed="")

    assert result.returncode == 0, result.stderr
    assert _log(specs)[-1]["since"] == recorded


def test_the_window_opens_at_the_previous_candidates_pass_not_the_live_implementation_commit(
    script: Path, tmp_path: Path
) -> None:
    """A commit landed between two candidates (a lane or hotfix) sits after the previous
    pass and before the live IMPLEMENTATION commit: the window must include it."""
    root, specs, _ = _memory_repo(tmp_path, script, prior=("0.5.0", "rc-0"))
    prior = _git(root, "log", "-1", "--format=%H", "--grep", "rc-0 memory pass")

    drift = _run(script, "drift", "--specs", str(specs), cwd=root)

    assert drift.stdout.splitlines()[0] == f"[drift] since {prior}"


def test_a_same_named_candidate_of_an_earlier_release_is_a_previous_pass(
    script: Path, tmp_path: Path
) -> None:
    """Only the live candidate's passes in the live release are its own: an earlier release's
    pass by a same-named candidate is a previous pass."""
    root, specs, _ = _memory_repo(tmp_path, script, prior=("0.4.9", "rc-1"))
    prior = _git(root, "log", "-1", "--format=%H", "--grep", "rc-1 memory pass")

    drift = _run(script, "drift", "--specs", str(specs), cwd=root)

    assert drift.stdout.splitlines()[0] == f"[drift] since {prior}"


def test_a_commit_rebased_under_the_live_candidates_own_pass_stays_on_the_worklist(
    script: Path, tmp_path: Path
) -> None:
    """The live candidate's own pass is not a window bound: `worktree sync` rebases commits
    that landed after it under it, and a window opening there would skip them."""
    root, specs, base = _memory_repo(tmp_path, script)
    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0
    _git(root, "commit", "-qam", _PASS)
    work = _git(root, "branch", "--show-current")
    _git(root, "checkout", "-q", "-b", "moved", "HEAD~1")
    (root / "dadaia_workspace" / "features" / "beta").mkdir()
    write_text(root / "dadaia_workspace" / "features" / "beta" / "core.py", "y = 1\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "lane landed after the pass")
    _git(root, "checkout", "-q", work)
    _git(root, "rebase", "-q", "moved")

    drift = _run(script, "drift", "--specs", str(specs), cwd=root)

    assert drift.returncode == 1, drift.stderr
    assert drift.stdout.splitlines()[0] == f"[drift] since {base}"
    assert "ADD dadaia_workspace/features/beta" in drift.stdout


def test_a_commit_rebased_under_two_own_passes_stays_on_the_worklist(
    script: Path, tmp_path: Path
) -> None:
    """A rerun records a second pass: the window still opens at the previous candidate's."""
    root, specs, _ = _memory_repo(tmp_path, script, prior=("0.5.0", "rc-0"))
    prior = _git(root, "log", "-1", "--format=%H", "--grep", "rc-0 memory pass")
    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0
    _git(root, "commit", "-qam", _PASS)
    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0
    _git(root, "commit", "-qam", _PASS)
    work = _git(root, "branch", "--show-current")
    _git(root, "checkout", "-q", "-b", "moved", "HEAD~2")
    (root / "dadaia_workspace" / "features" / "beta").mkdir()
    write_text(root / "dadaia_workspace" / "features" / "beta" / "core.py", "y = 1\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "hotfix synced under both passes")
    _git(root, "checkout", "-q", work)
    _git(root, "rebase", "-q", "moved")

    drift = _run(script, "drift", "--specs", str(specs), cwd=root)

    assert drift.returncode == 1, drift.stderr
    assert drift.stdout.splitlines()[0] == f"[drift] since {prior}"
    assert "ADD dadaia_workspace/features/beta" in drift.stdout


@pytest.mark.parametrize("rewrite", ["rebase", "fold"])
def test_a_recorded_bound_a_rewrite_unreached_widens_to_the_newest_reachable_bound(
    script: Path, tmp_path: Path, rewrite: str
) -> None:
    """The commit `until` names is gone from HEAD's history: the window reopens at the newest
    recorded bound HEAD still reaches, so every atom source that moved under the rewrite is
    still on the worklist, and `memory` records that wider window with no hand edit."""
    root, specs, base = _memory_repo(tmp_path, script)
    extra = root / "dadaia_workspace" / "features" / "alpha" / "extra.py"
    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0
    _git(root, "commit", "-qam", "memory entry")
    stale = _log(specs)[-1]["until"]
    if rewrite == "rebase":
        work = _git(root, "branch", "--show-current")
        _git(root, "checkout", "-q", "-b", "moved", "HEAD~2")
        write_text(extra, "moved\n")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "feature moved")
        _git(root, "checkout", "-q", work)
        _git(root, "rebase", "-q", "moved")
    else:
        write_text(extra, "after the entry\n")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "code after the entry")
        _git(root, "reset", "-q", "--soft", base)
        _git(root, "commit", "-qm", "folded")
    ancestor = run(["git", "merge-base", "--is-ancestor", stale, "HEAD"], cwd=root)
    assert ancestor.returncode == 1  # the rewrite dropped the recorded bound

    drift = _run(script, "drift", "--specs", str(specs), cwd=root)
    memory = _memory(script, root, specs, reviewed="alpha", changed="")

    assert drift.returncode == 1, drift.stderr
    assert drift.stdout.splitlines() == [
        f"[drift] since {base}",
        "  alpha specs/memory/product/platform/alpha.md",
        "    UPDATE 2 source files changed: dadaia_workspace/features/alpha/core.py, "
        "dadaia_workspace/features/alpha/extra.py",
    ]
    assert memory.returncode == 0, memory.stderr
    assert _log(specs)[-1]["since"] == base


def test_a_ledger_with_no_reachable_bound_opens_its_window_at_the_root_commit(
    script: Path, tmp_path: Path
) -> None:
    """No memory entry and a `defined.sha` no rewrite left reachable: the window opens at the
    root commit, so the closure runs with no hand edit."""
    root, specs, base = _memory_repo(tmp_path, script)
    gone = _git(root, "commit-tree", "-p", base, "-m", "rewritten away", "HEAD^{tree}")
    _release(specs, "0.5.0", phase="CLOSURE", defined={"sha": gone, "ts": _TS},
             implemented={"sha": gone, "ts": _TS})  # fmt: skip
    code = root / "dadaia_workspace" / "features" / "alpha" / "core.py"
    write_text(code, "x = 3\n")
    _git(root, "commit", "-qam", "code after the rewrite")

    drift = _run(script, "drift", "--specs", str(specs), cwd=root)
    memory = _memory(script, root, specs, reviewed="alpha", changed="")

    assert drift.returncode == 1, drift.stderr
    assert drift.stdout.splitlines() == [
        f"[drift] since {base}",
        "  alpha specs/memory/product/platform/alpha.md",
        "    UPDATE 1 source files changed: dadaia_workspace/features/alpha/core.py",
    ]
    assert memory.returncode == 0, memory.stderr
    assert _log(specs)[-1]["since"] == base


def test_a_shallow_clone_with_no_reachable_bound_names_the_cut_and_its_fix_clears_it(
    script: Path, tmp_path: Path
) -> None:
    """The root of a shallow clone is its boundary, not the window's start: with no recorded
    bound reachable the verb refuses with the cut, and unshallowing makes it list the atom."""
    root, specs, base = _memory_repo(tmp_path, script)
    gone = _git(root, "commit-tree", "-p", base, "-m", "rewritten away", "HEAD^{tree}")
    _release(specs, "0.5.0", phase="CLOSURE", defined={"sha": gone, "ts": _TS},
             implemented={"sha": gone, "ts": _TS})  # fmt: skip
    for n in (1, 2):
        write_text(root / f"later{n}.txt", "later\n")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", f"later {n}")
    clone = tmp_path / "clone"
    _git(tmp_path, "clone", "-q", "--depth", "2", f"file://{root}", str(clone))

    refused = _run(script, "drift", "--specs", str(clone / "specs"), cwd=clone)
    fix = refused.stderr.splitlines()[-1].removeprefix("fix: ")
    run([git_bash(), "-c", fix], check=True)
    cleared = _run(script, "drift", "--specs", str(clone / "specs"), cwd=clone)

    assert refused.returncode == 1
    assert refused.stderr.splitlines() == [
        "[error] no recorded window bound is reachable: a shallow clone lacks the window's history",
        f"fix: {git_line(clone, 'fetch', '--unshallow')}",
    ]
    assert cleared.returncode == 1, cleared.stderr
    assert cleared.stdout.splitlines() == [
        f"[drift] since {base}",
        "  alpha specs/memory/product/platform/alpha.md",
        "    UPDATE 1 source files changed: dadaia_workspace/features/alpha/core.py",
    ]


def test_a_rerun_after_the_second_reconciliation_appends_nothing(
    script: Path, tmp_path: Path
) -> None:
    """The no-op reads the LAST memory record's until, not the first one's."""
    root, specs, _ = _memory_repo(tmp_path, script)
    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0
    _git(root, "commit", "-qam", _PASS)
    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0

    result = _memory(script, root, specs, reviewed="", changed="")

    assert result.returncode == 0, result.stderr
    assert len([e for e in _log(specs) if e["kind"] == "memory"]) == 2


@pytest.mark.parametrize("phase", ["DEFINITION", "IMPLEMENTATION"])
def test_memory_writes_with_no_candidate_in_closure(
    script: Path, tmp_path: Path, phase: str
) -> None:
    """The pass is per release: the operator orders it in any phase, and `check` accepts it."""
    root, specs, _ = _memory_repo(tmp_path, script)
    state = specs / "releases" / "0.5.0" / "_RELEASE.json"
    write_text(state, json.dumps({**_read(state), "phase": phase}, indent=2) + "\n")

    result = _memory(script, root, specs, reviewed="alpha", changed="")

    assert result.returncode == 0, result.stderr
    assert [e["kind"] for e in _log(specs)] == ["memory"]
    assert _run(script, "check", "--specs", str(specs)).returncode == 0


def test_the_window_with_no_earlier_pass_opens_at_the_release_first_implementation(
    script: Path, tmp_path: Path
) -> None:
    """One pass per release covers every candidate: the second one's drift starts where the first did."""
    root, specs, _ = _memory_repo(tmp_path, script)
    release = specs / "releases" / "0.5.0"
    write_text(release / "rc-1" / "milestone.md", "x\n")  # the commit touches its release
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "chore(release): rc-1 phase IMPLEMENTATION")
    base = _git(root, "rev-parse", "HEAD")
    (specs / "releases" / "0.5.0" / "rc-2").mkdir()
    write_text(specs / "releases" / "0.5.0" / "rc-2" / "SPEC.md", "**Origin:** operator-demand\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "chore(release): rc-2 phase IMPLEMENTATION")

    result = _run(script, "drift", "--json", "--specs", str(specs), cwd=root)

    assert json.loads(result.stdout)["since"] == base, result.stderr


def test_check_is_clean_when_a_source_moves_after_the_memory_entry(
    script: Path, tmp_path: Path
) -> None:
    """Memory references the code, never repeats it — a commit after the entry leaves check
    clean."""
    specs = _reconciled_closure(tmp_path, script)
    root = specs.parent
    _git(root, "commit", "-qam", _PASS)
    write_text(root / "dadaia_workspace" / "features" / "alpha" / "core.py", "x = 3\n")
    _git(root, "commit", "-qam", "code moved after the entry")

    result = _run(script, "check", "--specs", str(specs), cwd=root)

    assert result.returncode == 0, result.stdout


# ── ship ──────────────────────────────────────────────────────────────────────


def test_ship_refuses_a_release_with_no_memory_record_and_ships_with_one(
    script: Path, tmp_path: Path
) -> None:
    """A candidate closes with no memory record (`check` is clean); the release does not ship
    without one — `ship` exits 1 with one fix, nothing written."""
    root, specs, _ = _memory_repo(tmp_path, script)
    assert _run(script, "check", "--specs", str(specs)).returncode == 0
    before = _tree_hash(specs)
    refused = _run(script, "ship", "--pr", "261", "--specs", str(specs))
    assert refused.returncode == 1
    assert "`kind: memory`" in refused.stderr
    (fix,) = [x for x in refused.stderr.splitlines() if x.startswith("fix: ")]
    assert "drift" in fix and "memory" in fix
    assert _tree_hash(specs) == before

    assert _memory(script, root, specs, reviewed="alpha", changed="").returncode == 0
    shipped = _run(script, "ship", "--pr", "261", "--specs", str(specs))
    assert shipped.returncode == 0, shipped.stderr


def test_ship_refuses_an_invalid_phase_without_a_traceback(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0", phase="BOGUS")
    bogus = _run(script, "ship", "--pr", "261", "--specs", str(specs))
    assert bogus.returncode == 1 and "Traceback" not in bogus.stderr, bogus.stderr


def test_ship_records_the_promote_and_new_births_the_next(script: Path, tmp_path: Path) -> None:
    """A reconciled CLOSURE ships by verb; the folder moves to `_archive/<v>/`;
    `shipped` is the one PR field,
    an archived state without an int-or-null `shipped.pr` is a finding, a
    truncated one a finding with a fix and no traceback; the histo `summary` null."""
    specs = _reconciled_closure(tmp_path, script)
    result = _run(script, "ship", "--pr", "261", "--specs", str(specs))
    assert result.returncode == 0, result.stderr
    archived = specs / "releases/_archive/0.5.0"
    assert not (specs / "releases/0.5.0").exists() and (archived / "rc-1/TASKS.md").is_file()
    assert _read(archived / "_RELEASE.json")["shipped"] == {"pr": 261, "ts": ANY}
    records = load_owner("dd-bug-resolution", "_ledger").records(
        specs / "releases/_archive/releases_histo.jsonl"
    )
    assert [(r["id"], r["disposition"], r["summary"]) for r in records] == [
        ("0.5.0", "delivered", None)
    ]
    assert _run(script, "new", "0.5.1", "--specs", str(specs)).returncode == 0
    assert _run(script, "check", "--specs", str(specs)).returncode == 0
    state = _read(archived / "_RELEASE.json")
    write_text(archived / "_RELEASE.json", json.dumps({**state, "shipped": None}))
    assert "no shipped" in _run(script, "check", "--specs", str(specs)).stdout
    write_text(archived / "_RELEASE.json", '{"schema": ')  # truncated
    truncated = _run(script, "check", "--json", "--specs", str(specs))
    assert truncated.returncode == 1 and "Traceback" not in truncated.stderr
    assert json.loads(truncated.stdout)[0]["path"] == "releases/_archive/0.5.0/_RELEASE.json"
    schema = json.loads(read_text(_SCHEMAS[0]))
    assert schema["properties"]["phase"]["enum"] == ["DEFINITION", "IMPLEMENTATION", "CLOSURE"]


def _histo_line(release_id: str, release: str) -> str:
    """One `delivered` ship-ledger line: *release_id* shipped inside *release*."""
    record = {"id": release_id, "ts": _TS, "disposition": "delivered", "release": release,
              "reason": None, "entry": None, "summary": None}  # fmt: skip
    return json.dumps(record) + "\n"


def test_ship_passes_an_id_an_older_release_folded_in(script: Path, tmp_path: Path) -> None:
    """A line whose `release` differs from its `id` is a candidate folded into that release,
    not that id's ship."""
    specs = _reconciled_closure(tmp_path, script)
    histo = specs / "releases/_archive/releases_histo.jsonl"
    write_text(histo, _histo_line("0.5.0", "0.4.5"))

    result = _run(script, "ship", "--pr", "261", "--specs", str(specs))

    assert result.returncode == 0, result.stderr
    records = load_owner("dd-bug-resolution", "_ledger").records(histo)
    assert [(r["id"], r["release"], r["disposition"]) for r in records] == [
        ("0.5.0", "0.4.5", "delivered"),
        ("0.5.0", "0.5.0", "delivered"),
    ]
    assert (specs / "releases/_archive/0.5.0/_RELEASE.json").is_file()
    assert not (specs / "releases/0.5.0").exists()
    assert _run(script, "check", "--specs", str(specs)).returncode == 0


def test_ship_refuses_a_release_the_ledger_already_holds(script: Path, tmp_path: Path) -> None:
    specs = _reconciled_closure(tmp_path, script)
    write_text(specs / "releases/_archive/releases_histo.jsonl", _histo_line("0.5.0", "0.5.0"))
    before = _tree_hash(specs)

    refused = _run(script, "ship", "--pr", "261", "--specs", str(specs))

    assert refused.returncode == 1
    assert "'0.5.0' ships twice (first at line 1)" in refused.stderr
    assert _tree_hash(specs) == before


# ── closure with an open bug, ship with no PR ─────────────────────────────────


def _closed_rc(tmp_path: Path, *bugs: dict[str, object]) -> Path:
    """Release 0.5.0 in CLOSURE, and a bug ledger holding *bugs*."""
    specs = _specs(tmp_path)
    _release(
        specs,
        "0.5.0",
        phase="CLOSURE",
        implemented={"sha": "beef123", "ts": _TS},
        log=_RC1_MILESTONES,
    )
    (specs / "bugs").mkdir()
    write_text(specs / "bugs" / "BUGS.jsonl", "".join(json.dumps(b) + "\n" for b in bugs))
    return specs


def _found(bug: str, status: str) -> dict[str, object]:
    return {"id": bug, "status": status}


def test_new_stacks_while_an_open_bug_waits_for_the_ship_gate(script: Path, tmp_path: Path) -> None:
    """Candidate closure has no mandatory bug-batch gate; ship owns open bugs."""
    specs = _closed_rc(tmp_path, _found("still-open", "open"))
    assert _run(script, "new", "0.5.0", "--specs", str(specs)).returncode == 0


def test_ship_refuses_every_open_bug_without_derived_candidate_fields(
    script: Path, tmp_path: Path
) -> None:
    """Ship judges the persisted open status, not a derived candidate placement."""
    specs = _reconciled_closure(tmp_path, script)
    ledger = specs / "bugs" / "BUGS.jsonl"
    ledger.parent.mkdir(exist_ok=True)
    write_text(ledger, json.dumps(_found("a-bug", "open")) + "\n")
    before = _tree_hash(specs)
    refused = _run(script, "ship", "--pr", "261", "--specs", str(specs))
    assert refused.returncode == 1 and "a-bug" in refused.stderr
    fixes = [x for x in refused.stderr.splitlines() if x.startswith("fix: ")]
    assert len(fixes) == 1 and "resolve a-bug" in fixes[0]
    assert _tree_hash(specs) == before
    write_text(ledger, json.dumps(_found("done", "resolved")) + "\n")
    shipped = _run(script, "ship", "--pr", "261", "--specs", str(specs))
    assert shipped.returncode == 0, shipped.stderr


def test_ship_records_a_null_pr_when_none_is_given(script: Path, tmp_path: Path) -> None:
    """No host is assumed: `--pr` is the promote PR's number when there is one; its absence is
    `pr: null` in the archived state, and `check` accepts it."""
    specs = _reconciled_closure(tmp_path, script)
    shipped = _run(script, "ship", "--specs", str(specs))
    assert shipped.returncode == 0, shipped.stderr
    archived = specs / "releases/_archive/0.5.0/_RELEASE.json"
    assert _read(archived)["shipped"] == {"pr": None, "ts": ANY}
    assert _run(script, "check", "--specs", str(specs)).returncode == 0


def test_new_help_states_the_origin_grammar_the_parser_enforces(script: Path) -> None:
    grammar = load_owner("dd-release-implementation", "_release_schema")._ORIGIN_GRAMMAR
    result = _run(script, "new", "--help")
    assert result.returncode == 0
    assert grammar in " ".join(result.stdout.split())


# ── one DAG decider ──────────────────────────────────────────────────

_DAG_HEAD = (
    "## DAG\n\n| job | waits on | wave | W: |\n|---|---|---|---|\n| Job 1 | — | 1 | `src/x.py` |\n"
)


def test_check_prints_the_dag_error_phase_refuses_with(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    release_dir = _release(specs, "0.5.0")
    plan = _DAG_HEAD + "| Job 2 | — | 1 | `src/x.py` |\n"
    write_text(release_dir / "rc-1" / "PLAN.md", f"# PLAN.md\n\n**Status:** Approved\n\n{plan}")
    phase = _run(script, "phase", "IMPLEMENTATION", "--specs", str(specs))
    check = _run(script, "check", "--specs", str(specs))
    assert phase.returncode == 1
    message = phase.stderr.splitlines()[0].removeprefix("[error] ")
    assert "`W:` sets overlap" in message
    assert check.returncode == 1
    assert message in check.stdout + check.stderr


def test_origin_names_the_right_fix_for_each_cause(script: Path, tmp_path: Path) -> None:
    """A missing SPEC and a non-canonical Origin line are different acts to unblock."""
    spec = tmp_path / "SPEC.md"
    write_text(spec, "# S\n\n**Origin:** nonsense\n")

    unreadable = _run(script, "origin", str(tmp_path / "absent.md"))
    malformed = _run(script, "origin", str(spec))

    assert [r.returncode for r in (unreadable, malformed)] == [1, 1]
    assert unreadable.stderr.splitlines()[-1] == (
        "fix: Agent action: pass the path of an existing SPEC.md"
    )
    assert malformed.stderr.splitlines()[-1] == "fix: Agent action: edit its `**Origin:**` line"


def test_check_reports_a_histo_record_that_is_not_valid_json(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    _release(specs, "0.5.0", phase="IMPLEMENTATION")
    write_text(specs / "releases" / "_archive" / "releases_histo.jsonl", "{\n")
    assert _run(script, "check", "--specs", str(specs)).returncode == 1


def test_check_reports_a_release_directory_without_its_state(script: Path, tmp_path: Path) -> None:
    specs = _specs(tmp_path)
    (_release(specs, "0.5.0") / "_RELEASE.json").unlink()

    done = _run(script, "check", "--specs", str(specs))

    assert done.returncode == 1
    assert "release directory carries no _RELEASE.json" in done.stdout
