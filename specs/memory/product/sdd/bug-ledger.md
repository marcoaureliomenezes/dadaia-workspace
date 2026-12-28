---
slug: bug-ledger
title: bug-ledger
tldr: BUGS.jsonl holds one record per recorded bug until it is archived; a resolved bug's fix is the commit carrying its fix(bugs) or refactor(bugs) id line.
summary: The bug record grammar, the privacy boundary, how a record's fix commit is found, the writer verbs and terminal transitions, the earlier-bug and REBUILD-due readout, and archival.
tags: [bugs, ledger, lineage, resolution]
sources:
  - dadaia_workspace/public/scaffold/bugs/AGENTS.md
  - dadaia_workspace/public/skills/dd-bug-resolution/**
---

## Record

- `specs/bugs/BUGS.jsonl` holds one `bug-record-v1` object per id, and an id holds at most one record across the live ledger and the archive.
- Registration facts are immutable; `solution`, `fix_sha` and `superseded_by` are write-once; unknown fields are rejected. The transitions own `status`, `closed_at` and `superseded_by`; `update` sets the other governance fields (`cause`, `caused_by`, `correlates`).
- Status is `open | resolved | superseded | rejected`. Terminal records carry `closed_at`. A reopen is a new record under a new id, linked to the prior one by `caused_by` when it is resolved.
- A resolved record persists `cause`, `solution` and `caused_by` as given to `resolve`, and `fix_sha`, derived from its fix commit.
- `caused_by` names a live or archived bug, a task id or `none`; a dangling link and a cycle are refused. A task id is known only when it heads a checklist item or table cell of a `TASKS.md` or `tasks/*.md` under `releases/`, archive included, bare or as `<M.m.p>-rc<N>/<id>`; a PLAN's job number never is one.
- The ledger stores no derived count, quality score or candidate placement.

## The fix commit

- A record's fix is the newest commit whose message holds a line `fix(bugs): <id> — …`, or `refactor(bugs): <id> — …` for a REBUILD; a group lists its ids, separated by commas or blanks.
- It is searched from HEAD of the main repo, then of the repos its context associates, never in another context's checkout. Outside a workspace, or without the workspace CLI, only the main repo is read; a CLI that fails refuses the verb with its own fix.
- A reverted fix does not count, and a reapplied one counts again; a revert whose own message holds the id line is the fix.
- The fix is found by its message: `fix_sha` is a hint that a history rewrite may orphan, and is never judged. The files a fix touched are read from that commit, never stored.
- `check` reports each live resolved record with a `fix_sha` whose id line no commit reaches; the fix is one `bugs.py archive` of them all. In a shallow clone they are one finding, fixed by `git fetch --unshallow`.

## Writer and transitions

- `bugs.py` is the one writer and validator. Reads are `status`, `stats` and `check`; writes are `append`, `update`, `resolve`, `supersede`, `reject` and `archive`.
- `stats` counts the live records by status and severity, then prints `rebuild-due:<path>` with the bug ids behind it. `--closed-after <ts>` and `--closed-until <ts>` add the `closed`, `fix-induced` (caused by an earlier bug or task) and `rebuild-due` counts of the records closed in that window.
- A path is REBUILD-due when a fix on it, later than the path's last `refactor(bugs):` commit, closed a bug whose `caused_by` names an earlier fix of the same path. `stats` and `append` share this one decision.
- `check` prints each finding with its `fix:` line beneath it, or all of them as JSON with `--json`, and exits 1 on any; a ledger that is not UTF-8 is one finding.
- `append` refuses an id already held by a live or archived record, and a `--component` text that names no tracked path. It takes no surface.
- `append` prints each earlier live or archived bug whose fix touched a path the component names and, when such a path is REBUILD-due, `REBUILD due: <ordinal> bug on <path>`.
- `--correlates` is required: ids of the ledger or its archive, repeated or comma-separated, or `none`; an unknown id is refused. `update --set correlates=<a>,<b>` rewrites the list under the same refusal, so a correlate found later is recordable.
- `resolve` requires `--cause`, `--caused-by` and `--solution`, takes no sha, and refuses when no fix commit is found. A bare task id that several candidates carry is refused, the fix naming its candidate-qualified forms.
- `supersede --by` names the replacement; `reject --reason` stores the reason in the record's `cause`.
- `archive` moves the named terminal records into `specs/bugs/_archive/bugs_histo.jsonl` and refuses an open one. Older `event` lines of that file are read as history, never as records.
- The earlier-bug lookup, REBUILD-due and the window counts read the live ledger plus the archive; `verdict.py stats` takes its bug numbers from `bugs.py stats`.
- Every write is validated by the record rules of `check` before the file is replaced, so a refusal leaves the live and archived bytes unchanged.
- Every write refuses a record carrying a term or secret the pre-push privacy scan would refuse ([[sdd-gate-v3]]).
- Every timestamp comes from the scripts' one UTC clock; no write takes one.
- Ship refuses an open record unless the operator authorizes that exact id ([[release-lifecycle]]).
- The other ledger scripts and the package load their shared code from this skill's `scripts/` folder ([[public-asset-distribution]]).

## Dependencies

[[release-lifecycle]], [[worktrees]], [[audits-canon]], [[sdd-gate-v3]], [[QUALITY]], [[cross-platform-portability]], [[public-asset-distribution]].
