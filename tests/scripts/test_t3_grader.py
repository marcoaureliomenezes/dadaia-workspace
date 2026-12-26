"""T3's organise grader, ``filled()``, over one specs tree judged by the library's own checkers."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

from tests.helpers.oslib import write_text

pytestmark = [pytest.mark.medium, pytest.mark.slow(reason="filled() spawns the two checkers")]
_REPO = Path(__file__).resolve().parents[2]
_SKILLS = _REPO / "dadaia_workspace/public/skills"
_DELIVERED = json.dumps(
    {
        "id": "sub",
        "ts": "2026-01-01",
        "disposition": "delivered",
        "release": None,
        "reason": None,
        "summary": "subtract\u2028done",
        "entry": None,
    },
    ensure_ascii=False,
)


@pytest.mark.parametrize(
    ("line", "held"),
    [("{bad", False), (_DELIVERED, True)],
    ids=["a-line-the-checker-refuses", "an-accepted-record-holding-u2028"],
)
def test_filled_reads_the_archive_as_its_checker_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, line: str, held: bool
) -> None:
    source = _REPO / "evals/tasks/t3-discovery/tests/test_grade.py"
    spec = importlib.util.spec_from_file_location("t3_grade", source)
    assert spec and spec.loader
    grader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(grader)
    monkeypatch.setattr(grader, "WORKSPACE", tmp_path)
    monkeypatch.setattr(grader, "BACKLOG", _SKILLS / "dd-backlog-definition/scripts/backlog.py")
    monkeypatch.setattr(grader, "RELEASE", _SKILLS / "dd-release-implementation/scripts/release.py")
    archive = tmp_path / "specs/backlog/_archive/backlog_histo.jsonl"
    archive.parent.mkdir(parents=True)
    write_text(archive, line + "\n")

    assert grader.filled(tmp_path / "specs") is held
