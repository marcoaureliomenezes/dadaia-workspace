---
slug: backlog-ledger
title: backlog-ledger
tldr: "The stack the operator picks from: BACKLOG.json active[] plus one histo record per exit; backlog.py writes and checks it."
summary: The backlog ledger — specs/backlog/BACKLOG.json holding every live entry in active[], and _archive/backlog_histo.jsonl holding one terminal record per exited slug; backlog.py is the one writer and validator, which the doctor's ledgers section runs.
tags: [sdd, backlog, ledger, governance]
sources:
  - dadaia_workspace/public/skills/dd-backlog-definition/**
---

## The document

- An entry is the operator's demand or the one line a review or an implementation names, and none is scope until he picks it; `dd-product-engineer` curates the document ([[agent-orchestration]]).
- `specs/backlog/` holds `BACKLOG.json` (`backlog-v1`, `{schema, active: [...]}`), `AGENTS.md` and `_archive/backlog_histo.jsonl`; no per-entry file exists; the research that supports an idea lives in `research/<slug>.md`.
- An entry is a title, a description of at most three lines (the law's limit, which no check counts), a date (`opened`) and a source (`provenance`), under its slug and `status`; the schema also admits `intents` and `relates`, which nothing reads; its slug matches the schema's one `$defs.slug` grammar — lowercase letters and digits, starting with a letter, single hyphens between groups, no trailing hyphen — which the worktree names reuse ([[worktrees]]).
- `status` is a lowercase live token, never a backlog terminal word.
- The document is written in a `<v>/wt-backlog-<slug>` lane, or at closure in the candidate's `wt-rc`, whose disposition sweep exits what it picked; the lane lands only `specs/` (`BUGS.jsonl` included), the repo's `AGENTS.md` and what merging the principal into the work branch yields, so a bug registration and the `to-bug` exit it receives share one ([[worktrees]], [[bug-ledger]]).
- A release picks an entry by naming its slug in the `backlog:` clause of a candidate SPEC's first `**Origin:**` line, read by `release.py`'s one Origin parser, which `backlog.py exit` runs as `release.py origin`; the entry stays in `active[]` and exits once, at the closure disposition sweep ([[release-lifecycle]]); a deferred entry stays in `active[]`.

## The writer — `backlog.py`

- `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py <verb> [--specs <path>]` is the one writer and validator; every write validates the bytes it is about to commit, so writer and validator cannot disagree, and refuses a new entry or histo record carrying a match the push refuses that the document's published text does not already carry ([[bug-ledger]]).
- `new <slug> [--title] [--description] [--provenance]` appends one entry born at `idea`; it refuses an invalid slug, a live one and one that already exited.
- `exit <slug> --disposition delivered|superseded|rejected|to-bug [--release <id>] [--reason <text>] [--summary <text>]` removes the one `active[]` object and appends one `histo-record-v1` `{id, ts, disposition, release, reason, summary, entry}`, `entry` being the removed object.
- `exit` refuses before writing anything, each refusal with one fix line: a slug not live in `active[]` (already exited or unknown); a disposition outside the four (`Agent action: a postponed item stays in active[] and needs no exit`); `delivered`/`superseded` whose `--release` names no folder directly under `releases/`, the fix an `Agent action:` to pass the release folder whose SPEC names the slug and rerun with the same disposition; a `--release` folder none of whose `rc-<N>/SPEC.md` names the slug in its first Origin's `backlog:` clause, the fix an `Agent action:` to name it there and rerun with the same disposition (only that folder's SPECs are read); `rejected` without `--reason`; `to-bug` whose `--reason` names no `BUGS.jsonl` record, read through the bug store's one reader (an unreadable ledger is that reader's own refusal), the fix an `Agent action:` to record the slug as a bug and rerun this exit with `--reason` naming its id; a `release.py origin` run that cannot start, refused with that run as its fix.
- `check [--json]` validates `BACKLOG.json` and `backlog_histo.jsonl`, one finding per invalid entry or line, printed with its `fix:` line on the next line: an `Agent action:` to revert the commit that introduced it (or delete it while uncommitted) and redo it — an exit line through `backlog.py exit`, a live entry by curation followed by `check`. A file that is not UTF-8 is one finding carrying the `Agent action:` to re-encode the failing line as UTF-8 in place, every other line kept.

## Validation

- `dadaia doctor`'s `ledgers` section runs `backlog.py check` (`LEDGER-BACKLOG-SCHEMA`), the one entry validator ([[workspace-doctor]]).
- One histo vocabulary serves the backlog, audit and release histories: `delivered resolved superseded rejected to-bug`, each ledger's validator holding its own subset; a backlog entry exits `delivered`, `superseded`, `rejected` or `to-bug` (its `reason` the bug's id).
- `release.py check` lists each picked slug with whether its exit points back to the release, and a `to-bug` exit whose bug was later rejected ([[release-lifecycle]]).

## Runtime state

`specs/backlog/BACKLOG.json`, `specs/backlog/_archive/backlog_histo.jsonl`.

## Dependencies

[[release-lifecycle]], [[workspace-doctor]], [[agent-orchestration]], [[worktrees]], [[bug-ledger]].
