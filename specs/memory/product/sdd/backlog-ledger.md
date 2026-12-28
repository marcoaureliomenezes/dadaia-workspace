---
slug: backlog-ledger
title: backlog-ledger
tldr: "The stack the operator picks from: BACKLOG.json active[] plus one histo record per exit; backlog.py writes and checks it."
summary: The backlog ledger — specs/backlog/BACKLOG.json holding every live entry in active[], and _archive/backlog_histo.jsonl holding one terminal record per exited slug; backlog.py adds, exits and checks entries, and the doctor's ledgers section runs its check.
tags: [sdd, backlog, ledger, governance]
sources:
  - dadaia_workspace/public/skills/dd-backlog-definition/**
  - dadaia_workspace/public/scaffold/backlog/AGENTS.md
---

## The document

- An entry is the operator's demand or the one line a review or an implementation names, and none is scope until he picks it; `dd-product-engineer` curates the document ([[agent-orchestration]]).
- `specs/backlog/` holds `BACKLOG.json` (`backlog-v1`, `{schema, active: [...]}`), `AGENTS.md` and `_archive/backlog_histo.jsonl`; no per-entry file exists; the research that supports an idea lives in `research/<slug>.md`.
- An entry is a slug, a `status`, a title, a description of at most three lines (a limit no check counts), the date it was `opened` and its source (`provenance`); `intents` and `relates` are accepted and read by nothing.
- A slug is lowercase letters and digits starting with a letter, with single hyphens between groups; the worktree names use the same grammar ([[worktrees]]).
- `status` is a lowercase live token, never a backlog terminal word: `new` writes `idea`, and a later one is a hand edit that `check` validates.
- An entry is written in a `<v>/wt-backlog-<slug>` lane, where a bug registration and the `to-bug` exit it receives may share one tree; what a candidate picked exits in its `wt-rc`, at closure ([[worktrees]], [[bug-ledger]]).
- A release picks an entry by naming its slug in the `backlog:` clause of a candidate SPEC's first `**Origin:**` line. The entry stays in `active[]` and exits once, at the candidate's closure ([[release-lifecycle]]); a postponed entry stays in `active[]`.

## The writer — `backlog.py`

- `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py <verb> [--specs <path>]` adds, exits and checks entries. A write that `check` would refuse changes nothing, and so does an entry or exit record carrying a private term the push refuses, unless the published document already carries it ([[bug-ledger]]).
- `new <slug> [--title] [--description] [--provenance]` appends one entry born at `idea`; it refuses an invalid slug, a live one and one that already exited.
- `exit <slug> --disposition delivered|superseded|rejected|to-bug [--release <id>] [--reason <text>] [--summary <text>]` removes the entry from `active[]` and appends one history record that keeps the whole entry with its date, disposition, release, reason and summary.
- `exit` refuses, before it writes, a slug that is not live and a disposition outside the four.
- `delivered` and `superseded` need a `--release` that is a folder directly under `releases/` with a candidate SPEC that picks the slug; `rejected` needs a `--reason`; `to-bug` needs the id of a `BUGS.jsonl` record as its `--reason`.
- `check [--json]` validates `BACKLOG.json` and `backlog_histo.jsonl`, a slug both live and exited included, and prints each finding with its `fix:` line. A file that is not UTF-8 is one finding that names the line to re-encode.

## Validation

- `dadaia doctor`'s `ledgers` section runs `backlog.py check` (`LEDGER-BACKLOG-SCHEMA`), the one entry validator ([[workspace-doctor]]).
- One vocabulary serves the backlog, audit and release histories, `delivered resolved superseded rejected to-bug`, and each ledger accepts its own subset; a backlog entry never exits `resolved`.
- `release.py check` lists each picked slug with whether its exit points back to the release, and reports a `to-bug` exit whose bug is rejected or unknown ([[release-lifecycle]]).

## Dependencies

[[release-lifecycle]], [[workspace-doctor]], [[agent-orchestration]], [[worktrees]], [[bug-ledger]].
