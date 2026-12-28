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
- `dd-code-reviewer` reads and returns the report; the main thread writes it as `specs/audits/<YYYYMMDD>-<slug>/`, holding `AUDIT.md` and `FINDINGS.jsonl`, in any phase and with no worktree.
- The bug pillar reads current resolution facts and each fix, found by its `fix(bugs)` or `refactor(bugs)` id line (a group line lists several ids; the recorded `fix_sha` is only a hint a rewrite may orphan, and a release squash is reported as coarse evidence), reads a unit's history by the id-line query, never a stored fix-file field, derives recurrence (a later record whose `component` names a path a prior fix commit touches, registered after that fix's resolution) and diff direction from code, groups re-bugs by the paths each fix commit touches, and reports the forensic metrics `PILLAR-BUGS.md` lists, each against the previous audit's `AUDIT.md` read from git history. Audit coverage lives in the audit record rather than a field copied into each bug.
- The spec pillar combines the doctor's findings at HEAD with commit shapes, release milestones, the one exit of each picked backlog entry, a slop readout and the job checks: parallel jobs with overlapping write sets, every path a parallel job changed inside its write set, AC test levels and post-approval immutability.
- The memory pillar runs each canonical principle's measurement and compares product atoms with their source window.

## Findings

- Every finding is one `finding-record-v1` line with immutable id, pillar, severity, refs, claim and reproducible evidence, appended by hand; `audit.py check` validates the live findings and the archive, printing each finding with its `fix:` line.
- Evidence is a command plus a redacted one-line result. Scratch may accompany it but is never the sole citation.
- A finding is born `open` and moves to `resolved`, `superseded` or `rejected`. Resolved and superseded name the release that closed it; rejected names the reason.
- `audit.py disposition` rewrites only the governance triple (`disposition`, `release`, `reason`), refusing an unknown audit or finding and a verdict without the evidence it requires; a later disposition replaces an earlier one, a field it does not name keeping its value.
- A CRITICAL or HIGH finding of data loss or security is fixed, or carried by name, before the next publication.

## Close

- `audit.py close <audit> --sha <window-end>` refuses while any finding remains open or the findings name more than one release.
- Close appends one audit-history record with the window sha, pillar counts and disposition counts, then deletes the live audit directory; the record lands first, so the directory is never gone without it.
- A closed audit whose findings name a release is `resolved`; one that names none is `rejected`.

## Decision records

- `specs/ADRs/decisions.jsonl` holds one `decision-record-v1` line per decision, written when the operator asks or when the grill opens one for a vendor or outside service, hosting, a data store, authentication and privacy posture, or spend.
- Any agent may append a `proposed` record; only the operator accepts, and an `accepted` record carries his `ruling` (date and words). `measured_by` names the check that proves the decision when one exists, and may be null.
- An accepted decision changes only through a new record that carries a ruling and names it in `supersedes` or `amends`; the superseded one keeps its line and id. [[workspace-doctor]] validates the records and their numbering; no check reads who cites them.

## Dependencies

[[bug-ledger]], [[release-lifecycle]], [[workspace-doctor]], [[ARCHITECTURE]], [[QUALITY]].
