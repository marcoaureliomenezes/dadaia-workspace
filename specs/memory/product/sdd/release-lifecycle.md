---
slug: release-lifecycle
title: release-lifecycle
tldr: One live release grows through closed-scope candidates; _RELEASE.json holds current phase, milestones and a lean append-only narrative.
summary: Candidate birth, approval, job structure, phase transitions, the release's one memory pass, closure records, open-bug ship authorization and archival.
tags: [release, candidate, sdd, state, closure]
sources:
  - dadaia_workspace/public/skills/dd-release-definition/**
  - dadaia_workspace/public/skills/dd-release-implementation/**
  - dadaia_workspace/features/specs/doctor_release.py
---

## State and candidate shape

- Exactly one bare-SemVer release directory is live. `_RELEASE.json` contains `phase`, `defined`, `implemented`, `shipped` and an append-only `log`; a milestone stores its timestamp, and a `sha` key in one is valid and unread.
- From the live candidate's birth on, the log takes only `note`, `milestone`, `summary` and `memory` entries; other kinds stay readable before it.
- `phase`, `drift`, `memory` and `ship` refuse a state document that `check` refuses, with the same first finding and fix line.
- Each candidate lives in `rc-<N>/` with one approval of the operator: a small one is its `SPEC.md` alone, a larger one adds a `PLAN.md`.
- The live candidate is the one the last milestone names, or the next one while the phase is `DEFINITION`; before any milestone it is the highest `rc-<N>` folder. A later candidate drafted early is not live.
- PLAN carries the job graph table under `## DAG` (`job`, `waits on`, `wave`, `W:`). Jobs sharing a wave run in parallel, each with an exact `W:` set disjoint from the others'; a job alone in its wave needs none. A candidate that holds `tasks/job<n>.md` files works by them until it closes; no verb judges them.

## Lifecycle

- `release.py new` writes the next candidate's SPEC stub and `_RELEASE.json` in one act, or nothing. It creates a release when none is live, and stacks a candidate only on the live release in phase `CLOSURE`.
- The next candidate's number is the last milestone's candidate plus one, else the highest `rc-<N>` folder plus one, for `new` and for `specs upgrade` alike. A `SPEC.md` already drafted at that number is adopted, never overwritten.
- `release.py origin <spec>` prints the ids a SPEC's first `**Origin:**` line carries, one `<kind> <id>` per line; the backlog exit reads a pick through it.
- `phase IMPLEMENTATION` requires an approved SPEC and, when there is one, an approved PLAN whose job table `check` accepts, then stamps the defined milestone.
- `phase CLOSURE` refuses while `worktree list` shows any row of the repo (paused, foreign and stray rows and orphan `wt/*` branches included) except a `wt-rc` and the tree it runs from, and prints the act that clears the first one. In a workspace it also refuses specs outside a git checkout. Otherwise it stamps the implemented milestone.
- `phase` and `memory` print the subject their commit must carry: `chore(release): rc-<N> phase <PHASE>` and `chore(release): rc-<N> memory pass recorded`. Git history is searched by that subject, on commits touching `specs/releases/`, so a pass or phase committed under other words is not found.
- `release.py drift` lists every memory file: names that left the code (`DELETE`), changed sources (`UPDATE`), product items over 500 characters (`THIN`), else `READ`; then code units no atom covers (`ADD`). It exits 0 on `READ` alone. Its window opens at the newest memory pass of any release, the live candidate's own excepted, else at the release's first IMPLEMENTATION commit, else at the root commit. The `memory` entry, not an empty list, proves the pass.
- `release.py memory` records one `memory` entry per pass, with the window it covered; the latest governs, and a rerun at the same HEAD records nothing.
- The closure summary is the last `summary` entry at or after the defined timestamp, one line written by hand: `delivered: …; carried: …; backlog exits: …`, each field non-empty, `none` standing for an empty one. The candidate's metric table is `verdict.py stats <M.m.p>-rc<N>` ([[agent-comms]]).

## Checks and shipping

- `release.py check` validates the shape of `releases/`, each state document, the live candidate's SPEC past `DEFINITION`, its PLAN's job table and the ship ledger, and prints each finding with its `fix:` line. In `DEFINITION` it refuses a `summary` logged after the candidate's birth. A file that is not UTF-8 is one finding that names the line to re-encode.
- `check` asks for no memory entry; only `ship` does, and it refuses a release with none at or after the implemented timestamp.
- `check` traces each id of the live SPEC's Origin line to a record that points back to the release, or to the closure summary that names it. An untraced id is information until the summary is logged and an error after it; an id no ledger knows is always an error.
- `release.py memory`, in any phase, requires every memory file's slug in `--reviewed` or `--changed` and refuses while a code unit is covered by no atom. It accepts no other name, and refuses `--changed` for a file that did not move in the window.
- Ship requires `CLOSURE` and a clean release check. Every open bug needs one `--allow-open <id>`, a `note` whose text starts `Operator authorization verbatim:` and names the id, and the id in the carried field of the closure summary; otherwise ship refuses. It also refuses a repeated flag and an id that is not open.
- Ship records the promote merge: `shipped` with its timestamp and, when the host has one, the promote PR's number (`--pr`), appends the delivered history record and moves the full release directory to the archive.
- A release ships once: `ship` refuses an id the archive already holds.

## Dependencies

[[worktrees]], [[bug-ledger]], [[backlog-ledger]], [[audits-canon]], [[workspace-doctor]], [[agent-orchestration]], [[agent-comms]].
