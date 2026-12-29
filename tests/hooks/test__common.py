"""Unit tests for dadaia_workspace.hooks._common shared primitives.

CRIT: CWE-22 sanitize_session_id and the apply_patch multi-header extractor (feeds the
FROZEN/PROTECTED most-restrictive rule) are kept as standalone tests — never merged away.
``resolve_session_id`` precedence lives in test_common_sid_precedence.py (the single owner
of that seam, shared by gate/heartbeat/ctx-inject).
"""

from __future__ import annotations

import os
import sys

from dadaia_workspace.core import invocation
from dadaia_workspace.hooks import _common
from tests.helpers.oslib import run


def test_target_path_forms() -> None:
    # tool_name / is_write_tool.
    assert _common.is_write_tool("Write")
    assert _common.is_write_tool("apply_patch")
    assert not _common.is_write_tool("Read")

    # Direct keys.
    assert _common.target_path({"tool_input": {"file_path": "/a/b.py"}}) == "/a/b.py"
    assert _common.target_path({"path": "/c.py"}) == "/c.py"
    assert _common.target_path({"tool_input": {"notebook_path": "/n.ipynb"}}) == "/n.ipynb"
    # apply_patch header extraction.
    cmd = "*** Begin Patch\n*** Add File: repos/x/foo.py\n+code\n*** End Patch"
    assert _common.target_path({"tool_input": {"command": cmd}}) == "repos/x/foo.py"
    # Unparseable → empty.
    assert _common.target_path({"tool_input": {}}) == ""
    # Backcompat: target_path() keeps its single-value contract (first header) for
    # callers not yet migrated to target_paths().
    multi_cmd = (
        "*** Begin Patch\n"
        "*** Update File: README.md\n"
        "*** Update File: specs/backlog/_archive/x.md\n"
        "*** End Patch"
    )
    assert _common.target_path({"tool_input": {"command": multi_cmd}}) == "README.md"


def test_target_paths_multi_file_all_headers() -> None:
    """target_paths() returns ALL apply_patch file headers, so the gate classifies every file."""
    assert _common.target_paths({"tool_input": {"file_path": "/a/b.py"}}) == ["/a/b.py"]
    assert _common.target_paths({"path": "/c.py"}) == ["/c.py"]
    assert _common.target_paths({"tool_input": {"notebook_path": "/n.ipynb"}}) == ["/n.ipynb"]

    cmd = (
        "*** Begin Patch\n"
        "*** Update File: README.md\n"
        "+ok\n"
        "*** Update File: specs/backlog/_archive/x.md\n"
        "+frozen\n"
        "*** Delete File: .dadaia/sessions/runtime/y.ptr\n"
        "*** Update File: notes/old.md\n"
        "*** Move to: AGENTS.md\n"
        "+moved\n"
        "*** End Patch"
    )
    assert _common.target_paths({"tool_input": {"command": cmd}}) == [
        "README.md",
        "specs/backlog/_archive/x.md",
        ".dadaia/sessions/runtime/y.ptr",
        "notes/old.md",
        "AGENTS.md",
    ]

    assert _common.target_paths({"tool_input": {}}) == []


def test_sanitize_session_id_strips_traversal() -> None:
    """The hooks strip session ids through the one rule in core.invocation."""
    # CWE-22: a session id with '/' or '..' must never survive as a path component.
    assert invocation.sanitize_session_id("../../etc/passwd") == "etcpasswd"
    assert invocation.sanitize_session_id("abc-123_XYZ") == "abc-123_XYZ"
    assert invocation.sanitize_session_id(None) == ""


def test_stdin_is_read_as_utf8_whatever_codec_the_host_pipe_defaults_to() -> None:
    """A UTF-8 payload holding a non-ASCII path reads whole, never as ``{}`` (a gate fail-open)."""
    code = "from dadaia_workspace.hooks import _common; print(ord(_common.read_stdin_json()['p']))"
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    done = run([sys.executable, "-c", code], input='{"p": "\u00c1"}', env=env)
    assert (done.returncode, done.stdout.strip()) == (0, "193")
