---
name: dd-code-review
description: >
  Use when reviewing a worktree (`wt-main`, `wt-rc`, a lane), PR, branch or commit range, or when an audit
  verdict needs the Bug-surface axis. Three axes reported side by side —
  Standards (repo conventions, twelve Fowler smells, SLOP.md S1-S14), Spec (the diff does
  what the approved SPEC and job files say, nothing more), Bug-surface (ledger evidence
  that the touched feature's bug surface shrank, held or grew) — plus six lenses, ending
  in an APPROVED/REJECTED verdict. Returns findings; the implementer writes the fix.
compatibility: Standalone Agent Skill; the full lifecycle lives in a dadaia-workspace.
---

# dd-code-review

Three axes, run as three sequential passes. Findings from different
axes are reported side by side with equal weight, so no axis hides another's finding.

## 1. When

1. Inside a dadaia workspace, open `specs/memory/AGENTS.md` (the area's scoped law) and follow it — the diff is
   judged against current product truth.
2. Reviewing a PR, branch or commit range before its merge.
3. An architecture or audit verdict needs Axis 3 — Bug-surface.

## 2. Axis 1 — Standards

- The repo's own documented conventions come FIRST and always override the baseline.
- Skip anything tooling already enforces (lint, typecheck and import-rule findings are not review findings).
- Baseline: the twelve Fowler smells, each reported as a labelled judgement call:
  Mysterious Name · Duplicated Code · Feature Envy · Data Clumps · Primitive Obsession ·
  Repeated Switches · Shotgun Surgery · Divergent Change · Speculative Generality ·
  Message Chains · Middle Man · Refused Bequest.
- Judge size by responsibility: a long method, a class with many methods or a file doing several jobs — one reason to change per class and per method.
- Slop signals S1-S14, each with its diff check: [`SLOP.md`](SLOP.md) — reported inside this axis.

## 3. Axis 2 — Spec

- Read the candidate's SPEC (`**Status:** Approved`) and the unit's job file (`dd-release-definition` §The job file — tasks).
- A `wt-change` tree has no SPEC: its bar, and the rejection of a range outside it, are `worktrees/AGENTS.md` §2's.
- Does the diff do what they say — nothing more, nothing less?
- In a candidate, no merge checks that tests and source sit in separate commits, the RED `test(` commit first: read the range for it; a commit mixing both, or code ahead of its test, is a finding.
- Scope growth beyond the task's declared write set is a finding, even when the code is good.
- A shape-11 `docs(law)` commit (`dd-gitflow-default` §Commit shapes — each write in its own shape) outside the job's `W:` is accepted only when its body cites the finding and names the file.
- Acceptance criteria without corresponding evidence (test/assertion) is a finding.
- Read the PLAN's As-is review beside the SPEC and job files: a DELETE or REBUILD unit the range leaves unchanged is HIGH.
- A KEEP unit the range grew is a finding.
- A SPEC, PLAN or job file breaking the root map §The flow gate-cost clause is a finding.
- A worktree's (`worktrees/AGENTS.md`) commits follow the commit-shape rows of `dd-gitflow-default` §Commit shapes — each write in its own shape.

## 4. Axis 3 — Bug-surface

- Read each touched file's bug history per `dd-bug-resolution/LINEAGE.md` §The filter.
- Answer WITH EVIDENCE: did this diff reduce, keep, or increase the feature's bug surface?
- The operator's rule applied as a review axis: a diff that GROWS the feature is a stop —
  a branch, flag, special case, second code path or cross-feature reach-in added by a fix
  is a layer; name it and recommend the replace-don't-layer shape instead.
- A fix whose `Caused-by:` line or `caused_by` field names a commit, bug or task: inspect it (LINEAGE §Read persisted facts).

## 4a. The root-cause and approval bars

- Read the `Symptom:` and `Cause:` a fix's commit body states; an absent or wrong cause is a finding.
- A fix qualifies only when it reproduces the failure on the executed path, tests for the real reason, fixes the cause and proves it green — a workaround or symptom patch is a finding.
- `REJECTED` takes a HIGH or CRITICAL finding of one of four classes: behaviour; security or privacy; test strength; SPEC divergence, an acceptance line that fails when exercised. A finding about ritual, a field, a label or wording never rejects.
- The verdict is the enum `APPROVED`/`REJECTED`: on a worktree per `worktrees/AGENTS.md` §Merges, gates, review; on a PR per `dd-gitflow-default` §3b.
- The first review of a fix sweeps the fixed pattern across the context's repos and states the grep with its hit count; a net-positive fix states its reason, else it is a finding.
- A green internal gate that diverges from real consumer behavior is itself a bug.
- A reviewer probe runs in scratch only: a copy of the context, with the live workspace root listed in `DADAIA_FENCED_ROOTS`; an explicit `--specs` path bypasses that fence, so every explicit path must point into the copy; never `doctor --fix`. A probe that reaches the live workspace is a finding.
- A wording error in a ledger record that changes no fact, classification, `expected`, `caused_by` or label is at most LOW.

## 4b. What a job review reads and uses

- A product-code job: read the commit range since the last reviewed sha of that tree (`<base>...HEAD` when none; after a `REJECTED` one, also check its findings), in a scratch copy.
- A candidate's last job review also uses what the candidate delivered, once per candidate: only for acceptance lines that name a use; by a command or a local browser step you can run; in the scratch copy, never production; costing at most one run of the repo's `verify:`. A step only the operator can perform is listed as waiting for him and does not hold the merge.

## 5. Done when — the report carries

- Findings carry: axis, severity (CRITICAL/HIGH/MEDIUM/LOW/INFO), `file:line`, what the code does, and a fix direction (never code) on every finding but INFO.
- A verdict records the CRITICAL, HIGH and MEDIUM findings, a MEDIUM as one line; LOW and INFO are not recorded. Its reason opens with the range read.
- For a finding below HIGH worth keeping, the hand-back names at most one line for the backlog (root `AGENTS.md`, heading "The flow").
- The three axes appear side by side in the report; the verdict (`APPROVED`/`REJECTED` — the handoff schema's enum) follows the caller persona's rules.
- Every verdict states the Bug-surface answer with ledger evidence, because a green suite says nothing about whether the feature grew.

## 6. The six lenses

One reviewer, six checklists applied on every verdict; the engineer anticipates them.

- **Architecture** — root cause named; the diff shrinks or keeps the feature; per the PLAN's Authorities row, every `deleted` gone and every `consults` calls the authority (S4/S5/S10); a duplicated decider is flagged on the first pass; no component imports another's internals or forms a cycle, it reaches the other by running its entry point.
- **Security** — OWASP top 10, secrets, dependency CVEs (the ecosystem's dependency audit), CWE id per finding.
- **QA** — every acceptance scenario has evidence; the pyramid holds; tests keep the root map §The flow basics; a deleted or skipped test, or a removed or skipped assert, is HIGH, REJECTED, unless the operator ordered it (root map §The flow); a loosened assert in a fix is HIGH, REJECTED; a move or narrowing outside a fix is HIGH unless root map §The flow's ruling line admits it; each line of `git diff --output-indicator-old='<' -U0 <base>...HEAD -- <the repo's test globs> | grep -E '^<.*<assertion keywords>'` is a candidate, cleared as a tightening only by an added assert with the same call and arguments that tightens its expectation, else judged by the classes above; a fix whose test stays green with the fix reverted is HIGH, REJECTED; the `SLOP.md` S3 signals are QA-lens items.
- **QA, platform and claims** — the diff holds on Windows, platform facts read from one module; each negative claim in a verdict carries its grep and hit count; a new assert holds no platform literal and a child process copies the parent's env; the verdict names its platform proof.
- **QA, visual and format** — a visual change is judged by the implementer's screenshot, framed on the reported symptom and taken after a server restart and a cache clear, which the reviewer checks against each layer that renders there; a changed grammar, format, stamp, fix line or public name is grepped across every repo of the context, and each consumer it breaks is HIGH.
- **Product** — the diff matches SPEC scope; memory atoms still tell the truth (`.agents/skills/dd-release-implementation/MEMORY-UPDATE.md`).
- **Audit** — `dd-audit-project` pillars over the window, its Slop readout (`PILLAR-SPECS.md`); findings, never fixes.
- **AI surface** — every agent, skill, rule or hook change satisfies the fifteen rules of `.agents/skills/dd-ai-eng-knowhow/AUTHORING.md`.

## 7. References

- [`SLOP.md`](SLOP.md) — slop signals S1-S14 and their diff checks.
