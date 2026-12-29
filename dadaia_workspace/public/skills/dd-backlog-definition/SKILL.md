---
name: dd-backlog-definition
description: >
  Use when adding or exiting a specs/backlog/BACKLOG.json entry: backlog.py new|exit|check and the terminal disposition vocabulary. Picking entries into a candidate is dd-release-definition's.
---

# dd-backlog-definition

> `dd-product-engineer` runs this continuously.

## The document

1. Open `specs/backlog/AGENTS.md` (the area's scoped law) and follow it.
2. Before `backlog.py new` for an operator demand, read the main thread's `dd-grill-me` backlog-stage handoff (`dd-grill-me`'s `references/backlog.md`).
3. Write inside the `wt-backlog-<slug>` lane the main thread opened (`worktrees/AGENTS.md` §1). Append via `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py new <slug> --title "…" --description "…" --provenance "<operator words or the review that named it + date>" --specs <specs-dir>`.
4. Write the research that supports the idea in `specs/backlog/research/<slug>.md`.

## Pick and dispositions

- Pick and exit: `specs/backlog/AGENTS.md` §4. The exit command: `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py exit <slug> --disposition
  <disposition> [--release <id>] [--reason <text>] --specs <specs-dir>` — one histo
  record, refused on a second exit (`dd-release-implementation` RC-FLOW step 4).
- An operator-designed requirement is cut only after the operator sees his own words (`provenance`) and answers.

## Done when

- `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py check --specs <specs-dir>` exits 0.
- Each `new` and `exit` is committed in its tree under commit shape 2 (`dd-gitflow-default` §3a), with no separate order; an uncommitted entry is not recorded.
- Every entry added this session names the operator's words or the review that named it in `provenance`.

## References

- `dd-release-definition` — the picked-set consumer.
- Script: `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py` — `new`, `exit` and `check`.
