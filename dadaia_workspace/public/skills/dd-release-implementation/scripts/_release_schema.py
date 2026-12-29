#!/usr/bin/env python3
"""The release ledger's vocabulary; schema reading and validation are `_ledger`'s."""

from __future__ import annotations

import datetime as _dt
import functools
import re
from pathlib import Path
from typing import Any

import _git
from _grammar import (
    APPROVED,
    STATE,
    candidate_dir,
    candidate_number,
    extract_status,
    sole_live,
)
from _jsonl import parse_object
from _ledger import load_schema
from _platform import act, read_text
from _refusal import Refusal
from _specs import script

State = dict[str, Any]
SCRIPT = script(Path(__file__).parent / "release.py")
CODE = "LEDGER-RELEASE-SCHEMA"
HISTO = "releases/_archive/releases_histo.jsonl"
#: One candidate's documents, born in its own `rc-<N>/` and never rewritten after closure; the
#: SPEC is required past DEFINITION, the PLAN is judged when it exists.
CANDIDATE_DOCS = ("SPEC.md", "PLAN.md")
#: The lifecycle phases, read from the `release-state-v1` enum; a shipped release moves whole to `_archive/<v>/`.
PHASES = tuple(load_schema("release-state-v1")["properties"]["phase"]["enum"])
DEFINITION, IMPLEMENTATION, CLOSURE = PHASES
#: A release ships `delivered` — the one histo disposition this ledger writes.
DELIVERED = "delivered"
#: The Origin clause kinds, each at most once on the line.
ORIGIN_KINDS = ("backlog", "bugs", "findings")
_ORIGIN_RE = re.compile(r"^\*\*Origin:\*\*[ \t]*(.*?)[ \t]*$", re.MULTILINE)
_ORIGIN_GRAMMAR = "operator-demand | backlog:<ids>; bugs:<ids>; findings:<ids>, each kind once"


#: The closure summary grammar: `delivered: …; carried: …; backlog exits: …`.
SUMMARY = re.compile(
    r"delivered: (?P<delivered>.+?); carried: (?P<carried>.+?); backlog exits: (?P<exits>.+)"
)


def closure_summary(state: dict[str, Any]) -> dict[str, str]:
    """The live candidate's closure summary as ``delivered``, ``carried`` and ``exits``: the
    last `kind: summary` entry at or after ``defined.ts``, past DEFINITION; empty when none
    or malformed; the word ``none`` reads as an empty field."""
    since = str((state.get("defined") or {}).get("ts") or "")
    if state.get("phase") == "DEFINITION":
        return {}
    for entry in reversed(state.get("log") or []):
        if entry.get("kind") == "summary" and str(entry.get("ts")) >= since:
            found = SUMMARY.fullmatch(str(entry.get("text", "")))
            fields = found.groupdict() if found else {}
            return {name: "" if text == "none" else text for name, text in fields.items()}
    return {}


class ShallowClone(ValueError):
    """*specs* sits in a shallow clone: no instant can be placed in its cut history."""


class UnreadableRelease(ValueError):
    """A release state or the history `candidate_at` reads is unreadable; ``args[1]`` is the act."""


def live_id(specs: Path) -> str:
    """The ONE live release id; none live raises :class:`UnreadableRelease`, several the kernel
    ``Refusal``, each with its act."""
    from _specs import choice, script  # the entry point's bootstrap resolves it

    release = script(Path(__file__).resolve().parent / "release.py")
    if (live := sole_live(specs)) is None:
        raise choice(UnreadableRelease("no live release under specs/releases/ — nothing to operate on",
                                release("new")), "with the release version you choose")  # fmt: skip
    return live


def utc(ts: str) -> _dt.datetime:
    """An instant in UTC: an offset converts, `Z` is UTC, and none is UTC, never the host's zone."""
    at = _dt.datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return at.replace(tzinfo=_dt.UTC) if at.tzinfo is None else at.astimezone(_dt.UTC)


def read_state(path: Path) -> State:
    """The one reader of a state document, refusing anything this script cannot read in full."""
    fix = act("agent", f"repair {path} until `{SCRIPT.inline('check')}` passes")
    try:
        text = read_text(path)
    except OSError as exc:
        raise Refusal(f"{path.name} cannot be read ({exc})", fix) from exc
    return parse_object(text, fix)


@functools.cache
def releases(specs: Path) -> dict[str, tuple[_dt.datetime, _dt.datetime | None]]:
    """Each release id, live or archived -> its span: first `log` ts, `shipped.ts` or None."""
    spans: dict[str, tuple[_dt.datetime, _dt.datetime | None]] = {}
    for path in [*(specs / "releases").glob(f"*/{STATE}"), *(specs / "releases/_archive").glob(f"*/{STATE}")]:  # fmt: skip
        try:
            state = read_state(path)
            shipped = (state.get("shipped") or {}).get("ts")
            spans[path.parent.name] = (
                utc(state["log"][0]["ts"]),
                utc(shipped) if shipped else None,
            )
        except (Refusal, ValueError, LookupError, TypeError, AttributeError) as exc:
            raise UnreadableRelease(f"{path} has no readable first log ts and shipped ts ({exc})",
                             act("agent", f"repair {path} until `release.py check` passes")) from None  # fmt: skip
    return spans


@functools.cache
def candidate_adds(specs: Path) -> list[tuple[_dt.datetime, str, str]]:
    """Each candidate's birth as (instant, release, rc): a commit adding exactly one
    rc-<N>/SPEC.md whose status reads non-Approved; a shallow history is refused."""
    if _git.shallow(specs):
        raise ShallowClone(f"{specs} is in a shallow clone: a release candidate read from a cut history "
                           "would be stamped wrong for good")  # fmt: skip
    try:
        _git.git(specs, "rev-parse", "-q", "--verify", "HEAD")
    except RuntimeError:  # a repo with no commit yet holds no birth
        return []
    try:
        log = _git.git(specs, "log", "--diff-filter=A", "--name-only", "--format=%x00%H %cI", "--",
                       ":(glob)releases/**/rc-*/SPEC.md")  # fmt: skip
    except RuntimeError as exc:
        from _platform import git_line  # the entry point's bootstrap resolves it

        raise UnreadableRelease(
            f"cannot read the history of {specs}: {exc}", git_line(specs, "fsck")
        ) from None
    adds = []
    for commit in log.split("\0")[1:]:
        sha, *paths = commit.split()
        if len(paths) != 2:  # the instant, then exactly one added SPEC.md
            continue
        if extract_status(_git.git(specs, "show", f"{sha}:{paths[1]}", check=False)) != APPROVED:
            parts = paths[1].split("/")
            adds.append((utc(paths[0]), parts[-3], parts[-2]))
    return adds


def candidate_at(specs: Path, instant: str) -> dict[str, str]:
    """The ONE answer to "which candidate held *instant*": the release whose half-open span
    holds it, the rc born last before it in that release, else ``unknown``; raises
    :class:`ShallowClone`, :class:`UnreadableRelease`, or ``ValueError`` for a bad *instant*."""
    when = utc(instant)
    adds = candidate_adds(specs)
    held = (r for r, (start, end) in releases(specs).items() if start <= when and (end is None or when < end))  # fmt: skip
    release = next(held, "unknown")
    born = [(t, rc) for t, r, rc in adds if r == release and t <= when]
    return {"release": release, "rc": max(born)[1] if born else "unknown"}


def origin(text: str) -> dict[str, list[str]]:
    """The ids the first ``**Origin:**`` line carries, by kind; ``{}`` for operator-demand.
    The ONE Origin parser: raises ``ValueError`` saying what is wrong."""
    match = _ORIGIN_RE.search(text)
    if match is None:
        raise ValueError(f"has no `**Origin:**` line ({_ORIGIN_GRAMMAR})")
    carried: dict[str, list[str]] = {}
    for clause in [] if match.group(1) == "operator-demand" else match.group(1).split(";"):
        kind, _, ids = clause.strip().partition(":")
        cited = [i.strip() for i in ids.split(",") if i.strip()]
        if kind not in ORIGIN_KINDS or kind in carried or not cited:
            raise ValueError(f"Origin {match.group(1)!r} is not canonical: {_ORIGIN_GRAMMAR}")
        carried[kind] = cited
    return carried


def origin_line(text: str) -> int:
    """The 1-based line :func:`origin` reads, 1 when there is none."""
    match = _ORIGIN_RE.search(text)
    return text.count("\n", 0, match.start()) + 1 if match else 1


def _milestone_rc(state: dict[str, Any]) -> int:
    """The number of the last ``milestone`` entry's candidate; 0 when the log has none."""
    entries = state.get("log") or []
    names = [str(e.get("candidate")) for e in entries if e.get("kind") == "milestone"]
    return candidate_number(names)


def _last_rc(release_dir: Path, state: dict[str, Any] | None) -> int:
    """The ONE rule for "the last candidate": the last ``milestone`` entry's, else the highest
    ``rc-<N>`` folder, else 1 for a live release's legacy flat trio, else 0. With no state the
    trio is not counted: that call places it (the upgrade fold)."""
    if last := _milestone_rc(state or {}):
        return last
    folders = candidate_number(d.name for d in release_dir.iterdir() if d.is_dir()) if release_dir.is_dir() else 0  # fmt: skip
    return folders or int(state is not None and (release_dir / "SPEC.md").is_file())


def current_candidate(release_dir: Path, state: dict[str, Any]) -> Path | None:
    """The ``rc-<N>/`` the release is working: the last candidate in IMPLEMENTATION or CLOSURE,
    the one past a milestone's in DEFINITION; ``None`` for a legacy flat release, which has no folder."""
    if last := _milestone_rc(state):
        return release_dir / f"rc-{last + (state.get('phase') == DEFINITION)}"
    return candidate_dir(release_dir)


def next_candidate(release_dir: Path, state: dict[str, Any] | None) -> Path:
    """The ``rc-<N+1>/`` a candidate is born in: past the last candidate, so a drafted folder
    there is adopted."""
    return release_dir / f"rc-{_last_rc(release_dir, state) + 1}"


def _cells(line: str) -> list[str]:
    """The cells of one Markdown table line, without its optional edge pipes."""
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def current_plan_jobs(text: str) -> tuple[dict[str, tuple[int, set[str]]] | None, list[str]]:
    """The current DAG's job -> (wave, writes) authority; ``None`` marks history."""
    section = re.split(r"^## DAG.*$", text, maxsplit=1, flags=re.MULTILINE)[1:]
    if not section:
        return {}, ["PLAN.md has no '## DAG' section"]
    lines = re.split(r"^#", section[0], maxsplit=1, flags=re.MULTILINE)[0].splitlines()
    header_at = next((n for n, line in enumerate(lines) if line.lstrip().startswith("|")), None)
    if header_at is None:
        return {}, ["PLAN.md DAG has no table"]
    headers = [cell.strip().strip("`").lower() for cell in _cells(lines[header_at])]
    required = ("job", "waits on")
    if any(name not in headers for name in required):
        return {}, ["PLAN.md DAG table must carry job and waits on columns"]
    current = "wave" in headers or "w:" in headers
    if current and not {"wave", "w:"}.issubset(headers):
        return {}, ["PLAN.md DAG table must carry wave and exact `W:` columns together"]
    if not current:  # historical plans carry their overlap metadata in `### Hot files`.
        history_errors = (
            []
            if re.search(r"^### Hot files\s*$", text, re.MULTILINE)
            else ["PLAN.md DAG table has no wave and exact `W:` columns"]
        )
        return None, history_errors
    separator = _cells(lines[header_at + 1]) if header_at + 1 < len(lines) else []
    if len(separator) != len(headers) or not all(re.fullmatch(r":?-{3,}:?", c) for c in separator):
        return {}, ["PLAN.md DAG table has no canonical separator row"]
    return _plan_jobs([r for r in lines[header_at + 2 :] if r.lstrip().startswith("|")], headers)


def _plan_jobs(
    rows: list[str], headers: list[str]
) -> tuple[dict[str, tuple[int, set[str]]], list[str]]:
    """The DAG's job -> (wave, writes) from its data *rows*, and why a row is refused."""
    job_at, wave_at, writes_at = (headers.index(name) for name in ("job", "wave", "w:"))
    jobs: dict[str, tuple[int, set[str]]] = {}
    errors: list[str] = []
    for line in rows:
        cells = _cells(line)
        if len(cells) != len(headers) or not cells[job_at]:
            errors.append("PLAN.md DAG has an empty or malformed job row")
            continue
        job = cells[job_at]
        row_paths = re.findall(r"`([^`]+)`", cells[writes_at])
        if not cells[wave_at].isdigit():
            errors.append(f"PLAN.md DAG job {job} has no numeric wave")
        elif job in jobs:
            errors.append(f"PLAN.md DAG repeats {job}")
        else:
            jobs[job] = (int(cells[wave_at]), set(row_paths))
    if not jobs:
        errors.append("PLAN.md DAG has no jobs")
    return jobs, errors


def plan_errors(text: str) -> list[str]:
    """Why a PLAN's DAG table cannot enter implementation: jobs sharing a wave run in
    parallel, so each owes an exact `W:` set and no two write one path."""
    jobs, errors = current_plan_jobs(text)
    if jobs is None or errors:
        return errors
    by_wave: dict[int, list[tuple[str, set[str]]]] = {}
    for job, (wave, paths) in jobs.items():
        by_wave.setdefault(wave, []).append((job, paths))
    for wave, parallel in by_wave.items():
        if len(parallel) < 2:
            continue
        errors += [f"PLAN.md DAG {job} runs in parallel with no exact `W:` set"
                   for job, paths in parallel if not paths]  # fmt: skip
        written = [path for _, paths in parallel for path in paths]
        errors += [
            f"PLAN.md DAG wave {wave}: two jobs write {path} — `W:` sets overlap"
            for path in sorted({path for path in written if written.count(path) > 1})
        ]
    return errors
