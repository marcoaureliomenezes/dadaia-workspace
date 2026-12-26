---
name: dd-backlog-definition
description: >
  Use when adding, deduplicating or exiting a specs/backlog/BACKLOG.json entry, or compiling the operator intake report: backlog.py new|exit|check, staleness/dedup sanitizing and the terminal disposition vocabulary. Picking entries into a candidate is dd-release-definition's.
---

# dd-backlog-definition

> `dd-product-engineer` runs this continuously.

## The document

1. Open `specs/backlog/AGENTS.md` (the area's scoped law) and follow it.
2. Before `backlog.py new`, read the main thread's `dd-grill-me` backlog-stage handoff (`dd-grill-me`'s `references/backlog.md`).
3. Write inside the `wt-backlog-<slug>` lane the main thread opened (`worktrees/AGENTS.md` §1). Append via `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py new <slug> --title "…" --description "…" --provenance "<operator words or intake item + date>" --relates <slugs>|none --specs <specs-dir>`; validate via `.dadaia/.venv/bin/dadaia doctor` (`ledgers`
   section).

## Continuous curation

- Re-read the whole document on every new entry.
- Dedup: compare a new entry's title+description against every ACTIVE item for the
  same subject — by domain concept, not by the request's
  wording; exit a near-duplicate as `rejected`, its `--reason` `absorbed by <existing slug>`.
- Before any staleness or cut judgement, read the entry's `provenance` and the operator's verbatim words; an operator-designed requirement is cut only after the operator sees and answers.
- Staleness: an ACTIVE item untouched since the last closure is a
  sanitize candidate; a confirmed-invalid item exits as `rejected` with a one-line
  `reason`; a merely-postponed one stays `active[]`.

## The intake gate — the only path to a new entry

- Intake: `specs/backlog/AGENTS.md`.
- The main thread compiles every actionable defect (review findings, closure returns, audit
  observations) into that report at each release close and review round; the operator's ruling on that report is what creates an entry.
- A record-only observation (INFO-grade, awareness-only) terminates in the
  reviewer's own findings.

## Pick and dispositions

- Pick and exit: `specs/backlog/AGENTS.md` §5. The exit command: `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py exit <slug> --disposition
  <disposition> [--release <id>] [--reason <text>] --specs <specs-dir>` — one histo
  record, refused on a second exit (`dd-release-implementation` RC-FLOW step 4).

## Done when

- `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py check --specs <specs-dir>` exits 0 and `.dadaia/.venv/bin/dadaia doctor` prints no `BL-` finding.
- Each `new` and `exit` is committed in its tree under commit shape 2 (`dd-gitflow-default` §3a), with no separate order; an uncommitted entry is not recorded.
- Every entry added this session names its intake item or operator words in `provenance`.
- Every pair of active entries was compared by domain subject: no semantic
  duplicate remains active, and each absorbed duplicate has a `rejected` history record naming the retained slug.
- Every staleness candidate is classified: a postponed item remains active;
  an invalid item has a `rejected` history record with its one-line reason.

## References

- `dd-release-definition` — the picked-set consumer.
- Script: `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py` — `new`, `exit` and `check`.
- A `subject.ref` naming a code/doc anchor is judged by `.dadaia/.venv/bin/dadaia doctor` — `BL-SCHEMA` names the ref it cannot resolve.
