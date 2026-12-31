"""One CLI spelling; both platform forms are pinned."""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path, PurePosixPath, PureWindowsPath

import pytest

from dadaia_workspace.core import cli_line
from dadaia_workspace.core.platform import Capabilities, workspace_cli_path
from dadaia_workspace.core.skill_owner import load_owner
from tests.helpers import oslib
from tests.helpers.oslib import read_text, write_text


def test_posix_cli_path_and_fix_line(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("dadaia_workspace.core.platform.PLATFORM", Capabilities.detect("linux"))
    root = PurePosixPath("/ws/my ws")
    assert workspace_cli_path(root) == PurePosixPath("/ws/my ws/.dadaia/.venv/bin/dadaia")
    assert (
        cli_line.fix_line(root, "context", "bind", "a b")
        == "'/ws/my ws/.dadaia/.venv/bin/dadaia' context bind 'a b'"
    )


def test_windows_cli_path_and_fix_line(monkeypatch: pytest.MonkeyPatch) -> None:
    """Forward slashes; a part with a blank quoted whole, `-c` code one word; a head with a blank
    has no spelling that runs in cmd, PowerShell and Git Bash alike, so the line is an Agent action."""
    monkeypatch.setattr("dadaia_workspace.core.platform.PLATFORM", Capabilities.detect("win32"))
    root = PureWindowsPath(r"C:\ws\my ws")
    assert workspace_cli_path(root) == PureWindowsPath(
        r"C:\ws\my ws\.dadaia\.venv\Scripts\dadaia.exe"
    )
    assert cli_line.fix_line(PureWindowsPath(r"C:\ws"), "doctor", "--fix") == (
        "C:/ws/.dadaia/.venv/Scripts/dadaia.exe doctor --fix"
    )
    cli = r"C:\ws\my ws\.dadaia\.venv\Scripts\dadaia.exe"  # the Agent action shows the real value
    assert cli_line.fix_line(root, "doctor", "--fix") == (
        f"Agent action: run {cli} doctor --fix, quoting {cli} for your shell"
    )
    monkeypatch.setattr("sys.executable", r"C:\my ws\python.exe")
    assert cli_line.mkdir_line(PureWindowsPath(r"C:\my ws\tmp")) == (
        'Agent action: run C:\\my ws\\python.exe -c "import pathlib, sys; '
        'pathlib.Path(sys.argv[1]).mkdir(parents=True, exist_ok=True)" "C:/my ws/tmp", '
        "quoting C:\\my ws\\python.exe for your shell"
    )
    assert (
        cli_line.shell_line("git", "-C", r"C:\ws\repos\app", "status")
        == "git -C C:/ws/repos/app status"
    )


@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_cli_line_renders_every_argv_as_the_kernel_does(
    platform: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One producer: the package's renderers are the kernel's `command`, an unspellable word's
    Agent action included, so no argv is spelled two ways."""
    caps = Capabilities.detect(platform)
    monkeypatch.setattr("dadaia_workspace.core.platform.PLATFORM", caps)
    owner = load_owner("dd-bug-resolution", "_platform")
    kernel = owner.detect(platform)
    for argv in (
        ("git", "commit", "-m", "it's $HOME"),
        ("uvx", "dadaia-workspace", "init", "C:/Users/Shared/Jo$x/my ws"),
        ("C:/Program Files/x.exe", "a b"),
    ):
        assert cli_line.shell_line(*argv) == owner.command(*argv, caps=kernel)
    assert cli_line.git_line(
        "C:/Users/Shared/my ws", "commit", "-m", "it's $HOME"
    ) == owner.command(
        "git", "-C", "C:/Users/Shared/my ws", "commit", "-m", "it's $HOME", caps=kernel
    )


@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_cli_line_words_and_mkdir_are_the_kernels_own(
    platform: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The door adds nothing: the words and the mkdir act are the kernel's, the host's caps included."""
    monkeypatch.setattr("dadaia_workspace.core.platform.PLATFORM", Capabilities.detect(platform))
    kernel, caps = load_owner("dd-bug-resolution", "_platform"), oslib.detect(platform)
    root = PurePosixPath("/ws")
    assert cli_line.cli_words(root, "doctor") == kernel.cli_words(root, "doctor", caps=caps)
    assert cli_line.mkdir_line(root / "t") == kernel.mkdir_line(root / "t", caps=caps)


_SHELL = ["powershell", "-NoProfile", "-Command"] if oslib.detect().windows else ["sh", "-c"]


@pytest.mark.medium
def test_mkdir_line_runs_for_a_path_holding_a_quote_and_a_blank(tmp_path: Path) -> None:
    """The path is an argv word of the interpreter line, never text inside its code."""
    made = tmp_path / "it's here" / "deep"
    done = oslib.run([*_SHELL, cli_line.mkdir_line(made)])
    assert (done.returncode, made.is_dir()) == (0, True), done.stderr


@pytest.mark.medium
@pytest.mark.parametrize("kind", ["file", "directory", "dangling", "loop", "ancestor"])
def test_materialize_line_runs_for_a_path_holding_a_quote_and_a_blank(
    tmp_path: Path, kind: str
) -> None:
    target = tmp_path / "it's a target"
    if kind == "file":
        write_text(target, "kept")
    elif kind == "directory":
        target.mkdir()
        write_text(target / "atom.md", "kept")
    link = tmp_path / "it's a link"
    pointed = {"loop": link, "ancestor": tmp_path}.get(kind, target)
    assert oslib.link(str(pointed), link, is_dir=kind in ("directory", "ancestor"))
    done = oslib.run([*_SHELL, cli_line.materialize_line(link)])
    assert (done.returncode, oslib.is_link(link)) == (0, False), done.stderr
    if kind in ("dangling", "loop", "ancestor"):
        assert not link.exists()
    else:
        assert read_text(link / "atom.md" if kind == "directory" else link) == "kept"


def test_no_workspace_names_the_cli_of_the_running_venv(monkeypatch: pytest.MonkeyPatch) -> None:
    """CI over a bare checkout runs the CLI from a venv outside any workspace: the fix
    line names THAT executable, never a workspace-relative path that does not exist."""
    monkeypatch.setattr("dadaia_workspace.core.platform.PLATFORM", Capabilities.detect("linux"))
    monkeypatch.setattr("sys.prefix", "/cache/venvs/proj")
    cli = str(Path("/cache/venvs/proj", "bin", "dadaia"))
    assert cli_line.fix_line(None, "doctor", "--fix") == cli_line.shell_line(cli, "doctor", "--fix")


def test_the_kernel_spells_the_fix_line_and_the_reinstall_act(tmp_path: Path) -> None:
    assert cli_line.spell_fix("do it") == "fix: do it"
    assert (
        cli_line.reinstall_fix(tmp_path)
        == "Agent action: run `uvx dadaia-workspace init` with the workspace's directory as its first argument"
    )
    (tmp_path / ".dadaia" / "states").mkdir(parents=True)
    write_text(tmp_path / ".dadaia" / "states" / "spec_contexts.json", "{}")
    assert cli_line.reinstall_fix(tmp_path / "specs") == cli_line.shell_line(
        "uvx", "dadaia-workspace", "init", str(tmp_path.resolve())
    )


def test_the_reinstall_fix_of_a_root_win32_cannot_spell_is_an_act(tmp_path: Path) -> None:
    root = tmp_path / "a$b"
    (root / ".dadaia" / "states").mkdir(parents=True)
    write_text(root / ".dadaia" / "states" / "spec_contexts.json", "{}")
    fix = load_owner("dd-bug-resolution", "_jsonl").reinstall_fix(
        root / "specs", oslib.detect("win32")
    )
    assert fix == (
        f"Agent action: run uvx dadaia-workspace init {root.resolve()}, "
        f"quoting {root.resolve()} for your shell"
    )


def test_no_string_outside_the_kernel_spells_a_fix_line_by_hand() -> None:
    package = Path(cli_line.__file__).resolve().parents[1]
    spelled = re.compile(r"(?<![\w-])fix:")
    hits: list[str] = []
    for path in package.rglob("*.py"):
        if path.name == "_refusal.py":  # the kernel
            continue
        tree = ast.parse(read_text(path))
        docs = {id(n.body[0].value) for n in ast.walk(tree)
                if isinstance(n, ast.Module | ast.FunctionDef | ast.ClassDef) and n.body
                and isinstance(n.body[0], ast.Expr)}  # fmt: skip
        hits += [
            f"{path.relative_to(package)}:{n.lineno}"
            for n in ast.walk(tree)
            if isinstance(n, ast.Constant)
            and isinstance(n.value, str)
            and id(n) not in docs
            and spelled.search(n.value)
        ]
    assert hits == []


def test_cli_line_and_the_scripts_specs_render_one_argv_as_one_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The pinned pair: a skill script's own line is the package's, a blank included."""
    monkeypatch.setattr("sys.executable", str(tmp_path / "py" / "python"))
    specs = load_owner("dd-bug-resolution", "_specs")
    script = tmp_path / "s p" / "x.py"

    assert specs.script(script).inline() == cli_line.shell_line(
        sys.executable, str(script.resolve())
    )


_PKG = Path(cli_line.__file__).resolve().parents[1]
#: The POSIX shim's one label line, whole: its exception is keyed by this text, never its number.
_SHIM = "dadaia_workspace/public/scripts/pre-push-ci-gate.sh"
_SHIM_LABEL = r'    echo "[pre-push]   fix: Agent action: install the workspace venv (re-run \`uvx dadaia-workspace init\` at the workspace root)." >&2'


def _action_label_hits(pkg: Path) -> list[str]:
    """Each `Agent action:` / `Operator action:` line of *pkg*'s `.py` and `.sh` files, but the
    kernel producer and the shim's one exact line; a second copy of that line is a hit."""
    label = re.compile(r"(Agent|Operator) action:")
    producer = "dadaia_workspace/public/skills/dd-bug-resolution/scripts/_platform.py"
    hits: list[str] = []
    for p in sorted([*pkg.rglob("*.py"), *pkg.rglob("*.sh")]):
        rel = p.relative_to(pkg.parent).as_posix()
        if rel == producer:
            continue
        exempt = rel == _SHIM
        for n, line in enumerate(read_text(p).splitlines(), 1):
            if not label.search(line):
                continue
            if exempt and line == _SHIM_LABEL:
                exempt = False
                continue
            hits.append(f"{rel}:{n}")
    return hits


def test_only_the_producer_spells_an_action_label() -> None:
    assert _action_label_hits(_PKG) == []


def test_a_second_action_label_line_in_the_shim_is_a_hit(tmp_path: Path) -> None:
    shim = tmp_path / _SHIM
    shim.parent.mkdir(parents=True)
    write_text(shim, f"{_SHIM_LABEL}\n{_SHIM_LABEL}\n")
    assert _action_label_hits(tmp_path / "dadaia_workspace") == [f"{_SHIM}:2"]
