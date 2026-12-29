"""``scripts/ci.py`` names the failing step and exits 1, run over a tmp tree (never the
checkout): the script, ``pyproject.toml`` and a one-contract ``setup.cfg`` copied in, beside
the planted files."""

from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
import yaml

from tests.fixtures.harness_env import suite_env
from tests.fixtures.stores import fake_venv
from tests.helpers.oslib import link, read_text, run, write_text

pytestmark = pytest.mark.slow(reason="each case spawns scripts/ci.py and its tools")
_REPO = Path(__file__).resolve().parents[2]
_CONTRACT = """[importlinter]
root_package = dadaia_workspace
[importlinter:contract:one]
name = one
type = independence
modules =
    dadaia_workspace.a
    dadaia_workspace.m
"""


def _checkout(root: Path, files: dict[str, str]) -> Path:
    for d in ("scripts", "tests"):
        (root / d).mkdir(parents=True)
    for kept in ("scripts/ci.py", "scripts/covdata.py", "pyproject.toml"):
        shutil.copyfile(_REPO / kept, root / kept)
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        write_text(root / rel, text)
    return root


def _ci(checkout: Path, job: str, python: str = sys.executable) -> subprocess.CompletedProcess[str]:
    return run(
        [python, str(checkout / "scripts" / "ci.py"), job],
        cwd=checkout,
        env=suite_env(
            os.environ,
            Path.home(),
            unset=tuple(
                k
                for k in os.environ
                if k == "PYTHONDONTWRITEBYTECODE" or k.startswith(("COV_CORE_", "COVERAGE"))
            ),
        ),
        check=False,
    )


def _instance(root: Path) -> Path:
    (root / ".dadaia" / "states").mkdir(parents=True)
    write_text(root / ".dadaia" / "states" / "spec_contexts.json", '{"contexts": []}\n')
    return root


@pytest.mark.parametrize(
    ("source", "last", "code"),
    [("import os\n", "FAILED: ruff check", 1), ("x = 1\n", "ALL PASS", 0)],
)
def test_lint_exits_by_the_step_that_failed(
    tmp_path: Path, source: str, last: str, code: int
) -> None:
    files = {
        "setup.cfg": _CONTRACT,
        "dadaia_workspace/__init__.py": "",
        "dadaia_workspace/a.py": "",
    }
    done = _ci(_checkout(tmp_path, {**files, "dadaia_workspace/m.py": source}), "lint")
    assert done.stdout.splitlines()[-1] == last
    assert done.returncode == code


@pytest.mark.parametrize(
    ("check", "verdict", "code"),
    [
        ("1 == 2", "FAIL unit-fast", 1),
        ("1 == 1", "PASS unit-fast", 0),
        ("1 == 2", "FAIL integration", 1),
        ("1 == 1", "PASS integration", 0),
    ],
)
def test_unit_fast_exits_by_its_unit_tests(
    tmp_path: Path, check: str, verdict: str, code: int
) -> None:
    job = verdict.split()[1]
    size = "medium" if job == "integration" else "small"
    test = f"import pytest\n\n\n@pytest.mark.{size}\ndef test_one() -> None:\n    assert {check}\n"
    done = _ci(_checkout(tmp_path, {"tests/unit/test_one.py": test}), job)
    assert verdict in done.stdout
    assert done.returncode == code
    assert list(tmp_path.rglob("__pycache__")) == []  # no step writes bytecode into the tree


@pytest.mark.parametrize("owner", ["encloses the checkout", "owns the venv"])
def test_doctor_judges_no_instance(tmp_path: Path, owner: str) -> None:
    instance = _instance(tmp_path / "inst")
    nested = owner == "encloses the checkout"
    checkout = _checkout(instance / "repos" / "co" if nested else tmp_path / "co", {})
    if not link(str(_REPO / "dadaia_workspace"), checkout / "dadaia_workspace", is_dir=True):
        pytest.skip("the host refuses symlinks")
    done = _ci(checkout, "doctor", sys.executable if nested else str(fake_venv(instance, pth=True)))
    assert "doctor --specs-dir specs" in done.stdout
    # the doctor ran to its own verdict on the bare checkout: exit 1 on a finding, never a crash
    assert done.returncode == 1
    # a finding line, then the fix: line that clears it
    lines = done.stdout.splitlines()
    assert any(
        re.match(r"[A-Z]+-\S+ (error|warning) ", ln) and nxt.startswith("fix:")
        for ln, nxt in zip(lines, lines[1:], strict=False)
    )
    # The workspace section (WS-*) judges a resolved instance; the fenced run resolves none.
    assert [ln for ln in done.stdout.splitlines() if ln.startswith("WS-")] == []


def test_contract_coverage_writes_no_coverage_file_into_the_checkout(tmp_path: Path) -> None:
    files = {
        "dadaia_workspace/__init__.py": "",
        "dadaia_workspace/m.py": "def one() -> int:\n    return 1\n",
        "tests/unit/test_m.py": (
            "import pytest\n\nfrom dadaia_workspace.m import one\n\n\n"
            "@pytest.mark.small\ndef test_one() -> None:\n    assert one() == 1\n"
        ),
    }
    checkout = _checkout(tmp_path, files)
    (checkout / "tests" / "contract").mkdir()
    done = _ci(checkout, "contract-coverage")
    assert done.returncode == 0
    assert list(tmp_path.rglob("*coverage*")) == []


def _ci_module() -> ModuleType:
    spec = importlib.util.spec_from_file_location("ci", _REPO / "scripts" / "ci.py")
    assert spec and spec.loader
    ci = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ci)
    return ci


def _plan(*argv: str) -> list[str]:
    """``ci.py``'s step plan for *argv*, read without running a step."""
    return [f"{job}: {name}" for job, (name, _, _) in _ci_module().plan(list(argv))]


def test_job_verify_is_the_fast_check() -> None:
    assert _plan("job") == _plan() == [
        "lint: ruff format", "lint: ruff check", "lint: lint-imports", "typecheck: mypy",
        "typecheck: secret guards", "unit-fast: unit-fast", "doctor: doctor",
    ]  # fmt: skip
    (guard,) = [cmd for _, (name, cmd, _) in _ci_module().plan(["job"]) if name == "secret guards"]
    assert guard[1:] == ["scripts/guards/run.py", "no-model-api-in-ci", "workflow-never-rules"]
    assert _plan("guards") == ["guards: guards", "guards: guards --planted"]


@pytest.mark.parametrize("job", ["task", "stage"])
def test_only_the_job_level_exists(tmp_path: Path, job: str) -> None:
    done = _ci(_checkout(tmp_path, {}), job)
    assert done.returncode != 0
    assert "--- " not in done.stdout  # an unknown job runs no step
    assert f"'{job}'" in done.stderr


def test_pushes_use_linux_and_pull_requests_use_the_full_matrix() -> None:
    workflow = yaml.load(read_text(_REPO / ".github/workflows/ci.yml"), Loader=yaml.BaseLoader)
    triggers = workflow["on"]
    assert set(triggers["push"]["branches"]) >= {"feature/**", "wt/**"}
    assert set(triggers["pull_request"]["branches"]) == {"main", "develop"}
    cross_platform = [
        job
        for job in workflow["jobs"].values()
        if set(job.get("strategy", {}).get("matrix", {}).get("os", []))
        & {"windows-latest", "macos-latest"}
    ]
    assert cross_platform
    assert {job.get("if") for job in cross_platform} == {
        "${{ github.event_name == 'pull_request' }}"
    }


def _words(line: str) -> list[str]:
    """A documented line's argv: split on blanks, a double quote groups one word (no kernel splitter
    serves a documented line: the gate's own is private to its script)."""
    return [w.strip('"') for w in re.findall(r'"[^"]*"|[^\s"]+', line)]


@pytest.mark.parametrize("doc", ["tests/README.md", "tests/AGENTS.md"])
def test_documented_coverage_line_leaves_no_coverage_file_in_the_checkout(
    tmp_path: Path, doc: str
) -> None:
    """On CI, the doc's own ``pytest --cov`` line, run in a git checkout, leaves no
    coverage file there (tracked, untracked or ignored)."""
    line = next(
        ln for ln in read_text(_REPO / doc).splitlines()
        if ln.startswith("python -m pytest") and "--cov" in ln
    )  # fmt: skip
    files = {
        ".gitignore": ".coverage\n",
        "dadaia_workspace/__init__.py": "",
        "dadaia_workspace/m.py": "def one() -> int:\n    return 1\n",
        "tests/unit/test_m.py": (
            "import pytest\n\nfrom dadaia_workspace.m import one\n\n\n"
            "@pytest.mark.small\ndef test_one() -> None:\n    assert one() == 1\n"
        ),
    }
    checkout = _checkout(tmp_path, files)
    run(["git", "init", "-q"], cwd=checkout, check=True)
    tmp = tmp_path / "tmp"  # where the plugin's temp dir lives, and is gone after exit
    tmp.mkdir()
    env = suite_env(
        os.environ,
        Path.home(),
        unset=("COVERAGE_FILE",),
        overrides={"CI": "true", "TMPDIR": str(tmp)},
    )
    argv = [sys.executable, *_words(line)[1:]]
    assert run(argv, cwd=checkout, env=env, check=False).returncode == 0
    assert [p.name for p in tmp.iterdir() if p.name.startswith("dadaia-cov-")] == []
    status = run(["git", "status", "--porcelain", "--ignored"], cwd=checkout, check=True).stdout  # fmt: skip
    assert [ln for ln in status.splitlines() if "coverage" in ln] == []


def test_a_documented_line_keeps_a_quoted_multi_word_value_as_one_word() -> None:
    assert _words('python -m pytest -m "not slow" --cov=pkg') == [
        "python", "-m", "pytest", "-m", "not slow", "--cov=pkg",
    ]  # fmt: skip
