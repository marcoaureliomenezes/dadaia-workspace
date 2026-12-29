---
name: dd-release-definition
description: >
  Define the live release's next closed-scope candidate from bugs, backlog items and audit findings:
  pick the set, the SPEC and, when the candidate needs one, the PLAN's job graph and result
  lists. Use when drafting a candidate in its `wt-rc` or writing its SPEC or PLAN.
  The grill is the main thread's dd-grill-me; implementing tasks is dd-release-implementation's.
---

# dd-release-definition

> `dd-product-engineer` authors the SPEC, `dd-sw-engineer-sr` the PLAN. A release has open scope; each candidate does not.

## 1. Pick the set

1. Open `specs/releases/AGENTS.md` (the area's scoped law) and follow it.
2. Inspect `specs/bugs/BUGS.jsonl` via `python3 .agents/skills/dd-bug-resolution/scripts/bugs.py status --specs <specs-dir>`/`stats --specs <specs-dir>`; read the ledger slice of `.agents/skills/dd-bug-resolution/LINEAGE.md` §The window and §The filter.
3. Read `specs/backlog/BACKLOG.json`'s `active[]`; audit each entry before scheduling it (gain, cost, trade-offs, product fit, no new gate, no layer on an existing feature) and take open doubts to the grill.
4. Name the SPEC's `**Origin:**` per `specs/releases/AGENTS.md` §Authoring rules.
5. Read `specs/backlog/research/<slug>.md` when a picked entry has one.

## 2. Read before designing

- The pick ranks its set into waves: law, skills and dev loop; shared foundation; features and bugs; promote-facing.
- Before the grill, read every unit the picked set touches and its ledger slice (its history per `dd-bug-resolution/LINEAGE.md` §The filter).
- REBUILD is mandatory on any trigger the engineer and the reviewer judge: the unit's bug history shows a fix that corrected an earlier fix of it (`dd-bug-resolution/LINEAGE.md` §The filter), the demand changes its fundamental behaviour, the change would need a layer (`dd-code-review` SLOP.md S5), or its contract contradicts the demand.
- A change that rebuilds or deletes a grammar, format, public name or fix line names its consumers; a read-only `dd-researcher` pre-mortem precedes the SPEC approval and the SPEC answers each hit.

## 3. The mandatory grill

Before the SPEC or any ADR, the main thread runs `dd-grill-me` on the picked set with its `references/release.md`; an ADR also takes `references/adr.md`. Never skipped.

## 4. Author the SPEC and the PLAN

1. Author the SPEC (Draft) after the grill: the picked set, its acceptance, every `superseded_by` link.
2. Definition runs in the rc's `wt-rc` tree, its first commits (`worktrees/AGENTS.md` §The tree); the files' place is the releases law's.
3. Commit shape 5 (`dd-gitflow-default` §Commit shapes — each write in its own shape); after the operator approves the candidate, once, `release.py phase IMPLEMENTATION --specs <specs-dir>` sets `defined` (`dd-release-implementation`'s `RELEASE-EVENTS.md`). When the SPEC's acceptance names a production, destruction or migration act, `dd-code-reviewer` reads the SPEC and PLAN before that approval; no other definition commit is reviewed on its own.
4. SPEC states the pick's wave ranking unprompted; SPEC says what; SPEC carries `Replaces` — one bullet per current behaviour the candidate deletes or rebuilds, or `none` with its reason.
5. SPEC in the repo's existing domain names; only FR and AC numbered; each AC names its test level (unit, integration, E2E, or no test with its reason); sizes per the releases law.
6. After the PLAN, only for a decision of a class that opens an ADR (`specs/ADRs/AGENTS.md`, heading "Shape"), run `dd-grill-me` with its `references/plan.md`.

## 5. The PLAN — jobs and results

- A small candidate has one document, the SPEC, and is one job. A PLAN holds two things: the graph table and one result list per job.
- The graph table draws the jobs, Job 1 first (the reconcile is the `wt-rc`'s last commits, `dd-release-implementation`'s `RC-FLOW.md` step 4), an edge where one job needs another's merge. Jobs that share a `wave` are marked parallel: each states its exact `W:` set, disjoint from the others'; a job alone in its wave writes `—`.
- A job is one sitting's list for one agent; a result is an outcome the SPEC's AC can judge; a removal precedes an addition.
- A behavior lands its RED test in a `test(` commit before the commit of its code; no commit carries both test and source.

```markdown
## DAG

| job | waits on | wave | W: |
|---|---|---|---|
| Job 1 | — | 1 | — |
| Job 2 | Job 1 | 2 | `src/x.py`, `tests/unit/test_x.py` |
| Job 3 | Job 1 | 2 | `src/y.py`, `tests/unit/test_y.py` |

## Job 1

- <result>
```

## 6. Declaring consumption

- The pick is the SPEC's `**Origin:** backlog:<ids>` line (`release.py new --origin`); its exit is closure work (`dd-release-implementation`'s `RC-FLOW.md` Step 4).

## 7. Done when

- Picked set recorded; the `dd-grill-me` session completed and emitted.
- SPEC authored from the refined set, `Replaces` present, `**Origin:**` declared.
- With a PLAN, every approved requirement maps into one job's results.
- `python3 .agents/skills/dd-release-implementation/scripts/release.py check --specs <specs-dir>` exits 0.
- Every unresolved gap rides the handoff as one line for the backlog.

## 8. References

- `specs/releases/AGENTS.md` — release-id format, `_RELEASE.json`, the promote act; every other skill is cited where it is used.
