---
slug: audits-canon
title: audits-canon
tldr: On the operator's request, an audit runs bug-history, spec-compliance and memory-drift pillars over one measured window and ends in a report and its findings.
summary: The three-pillar audit on request, reproducible finding evidence, the terminal disposition vocabulary, the all-or-nothing close naming at most one release, and the decision records of specs/ADRs.
tags: [audit, findings, bugs, specs, memory]
sources:
  - dadaia_workspace/public/schemas/ADRs/**
  - dadaia_workspace/public/skills/dd-audit-project/**
  - dadaia_workspace/features/specs/doctor_adr.py
---

## Three pillars

- An audit runs when the operator asks, never on a schedule or as a step of a release. It always runs bug history, spec compliance and memory drift together, over the window from the newest archived audit's sha to `HEAD` (the whole history when none is archived).
- The bug pillar finds each fix by its `fix(bugs)` or `refactor(bugs)` id line in git, a recorded `fix_sha` being only a hint, and reads from that commit whether the fix added or removed production lines and which paths it touched. A fix visible only inside a release squash is reported as coarse evidence.
- A bug is a recurrence when its `component` names a path an earlier fix touched and it was registered after that fix's resolution.
- The bug pillar reports the forensic metrics `PILLAR-BUGS.md` lists, each against the previous audit's report, read from git history. What an audit covered is in the audit record, never in a bug record.
- The spec pillar reads the doctor's findings at `HEAD`, commit shapes, release milestones, the one exit of each picked backlog entry and a slop readout. Over the jobs it looks for parallel jobs whose write sets overlap, a path changed outside a parallel job's set, an acceptance criterion with no test level, and an edit to an approved SPEC or PLAN.
- The memory pillar runs each canonical principle's measurement and compares product atoms with their source window.
- The same skill's first pass, which fills a new project's memory, is not an audit and opens no window.

## Findings

- Every finding is one `finding-record-v1` line with immutable id, pillar, severity, refs, claim and reproducible evidence, appended by hand; `audit.py check` validates the live findings and the archive, printing each finding with its `fix:` line.
- Evidence is a command plus a redacted one-line result. Scratch may accompany it but is never the sole citation.
- A finding is born `open` and moves to `resolved`, `superseded` or `rejected`. Resolved and superseded name the release that closed it; rejected names the reason.
- `audit.py disposition` rewrites `disposition`, `release` and `reason` together: a field the call does not carry is emptied, and a later disposition replaces an earlier one. It refuses an unknown audit or finding and a verdict without the evidence it requires.
- A SPEC takes a finding as work by naming it in its Origin line, `findings:<audit-id>-F<nnn>`; `release.py check` then traces the finding to the release ([[release-lifecycle]]).

## Close

- `audit.py close <audit> --sha <window-end>` refuses while any finding remains open or the findings name more than one release.
- Close appends one audit-history record with the window sha, pillar counts and disposition counts, then deletes the live audit directory; the record lands first, so the directory is never gone without it.
- A closed audit whose findings name a release is `resolved`; one that names none is `rejected`.

## Decision records

- An accepted decision in `specs/ADRs/decisions.jsonl` changes only through a new record that carries the operator's ruling and names the earlier id in `supersedes` or `amends`; the superseded one keeps its line and id.
- [[workspace-doctor]] reports a record that breaks its schema, a gap in the numbering, and a record that supersedes or amends an accepted one without a ruling. No check looks for text that still cites a superseded decision.

## Dependencies

[[bug-ledger]], [[release-lifecycle]], [[workspace-doctor]], [[ARCHITECTURE]], [[QUALITY]].
