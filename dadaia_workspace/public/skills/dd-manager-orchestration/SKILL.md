---
name: dd-manager-orchestration
description: >
  Dispatch reference for the main thread (the operator's session), the only coordinator: the dispatch protocol, decision authority, escalation triggers, and main-thread discipline. Use when dispatching work or resolving a conflict. Not the order of a candidate's jobs (dd-release-implementation's RC-FLOW.md) nor worktree mechanics (worktrees/AGENTS.md).
---

# dd-manager-orchestration

## 1. Dispatch protocol

1. Resolve the target agent from the root `AGENTS.md`, heading "Who does what". Research and extraction go to `dd-researcher`, never `Explore` or `general-purpose`.
2. Only the main thread calls other agents; route a leaf's returned handoff to its `next_handoff.agent`.
3. Open every dispatch prompt with this block:

   ```
   context: <ctx>
   specs_dir: <path>
   release_id: <id>
   task_id: <Job <n> or the review target>
   worktree: <path>
   ```

   When `release.py drift` prints a `DELETE` or `UPDATE` line under an atom the dispatch would name, the dispatch names the code path that atom describes instead.
4. Reports land where the root `AGENTS.md`, heading "Where things are written", says; a report feeding another agent gets a handoff under `.dadaia/handoff/<context>/`.
5. Open, merge and clean worktrees with `.dadaia/.venv/bin/dadaia worktree` (verbs: its `--help`; rules: `worktrees/AGENTS.md`).
6. One fresh agent per job, its whole scope in its first prompt; a changed scope is a new dispatch, and an agent that stops early leaves the rest to a new dispatch against the same tree (who writes in a tree and when: `worktrees/AGENTS.md`, heading "The tree").
7. Pick the persona per job at dispatch: dd-sw-engineer-sr, unless every result of the job is fully stated by the SPEC's acceptance criteria, then dd-sw-engineer-jr; work another role owns goes to it. Where the candidate holds job files, their `who:` cells decide: a job with an `sr` task → dd-sw-engineer-sr, else `jr` → dd-sw-engineer-jr; a `pe`/`cr` task → the owning persona. Pass no model; the installed template decides.
8. The rework of a REJECTED junior job goes to dd-sw-engineer-sr.
9. A ruling carries its reproduction and a consumer sweep across every repo of the context.
10. A rework brief names the finding's contract class, requires its RED test first and a sweep of every other site of the class, and carries the bug history to read, the seams with evidence and the merge hazards with sibling jobs.
11. Check commits, files and test runs yourself; a handoff reported but not written does not count.
12. A product-code job gets one reviewer, a fresh agent, and the next job starts while it reads. At each job hand-back, before the reviewer is dispatched, run `.dadaia/.venv/bin/dadaia ci push-gate-check --onto <base>` in the tree (`<base>`: the last reviewed sha, else the branch the tree was cut from) and clear what it refuses.
13. The fix of a security or secret defect gets a second, independent read: a second `dd-code-reviewer` dispatch over the same range, not shown the first one's result; it merges only when both approve.
14. When a job's hand-back is checked, stop every agent of that job still running; a finished agent is never left running.

## 2. Conflict resolution

1. Resolve a decision by domain with the "Decision authority" table below; evidence
   means `file:line`, spec citation, command output, or handoff field.
2. On a two-agent deadlock: each agent states its position with evidence in the `findings` of its handoff or verdict; the main thread writes a synthesis naming the exact decision point.
3. Still unresolved: call `dd-grill-me` where no defensible default exists and reflect the operator's answer in SPEC, PLAN, ADR, or memory per the phase; else decide by law, ADRs and rulings (a failing old test: the root `AGENTS.md`, heading "The flow", test line) and note it.

## 3. What reaches the operator

- Seven kinds of stop reach him: the grill (one batch, only where no defensible default exists); the approval of a candidate; a costly decision of the classes that open an ADR (`specs/ADRs/AGENTS.md`, heading "Shape"); publication; an act in production; the removal of a test; the change of a gate. Any other act the law reserves to him waits with them while independent jobs continue.
- Everything else the main thread decides, noting it as it decides, a `note` in `_RELEASE.json`: `decided: <choice>, over <alternative>; undo: <how>`. It is committed in the candidate's tree between hand-backs; with no candidate tree open it is held in the status and committed when the next one opens.
- The status has three lines, given at the start of a session, at each stop that waits for him and when he asks:
  1. where we are: each open class with its number, the candidates merged since the last memory pass and the count of `DELETE`, `UPDATE`, `THIN` and `ADD` lines of `release.py drift`;
  2. what waits for him: the exact act and what it blocks;
  3. what was decided for him.
- It is read from the `note` entries of `_RELEASE.json`, the PLAN's lists, `.dadaia/.venv/bin/dadaia worktree list` and `release.py drift`.

## 4. Reference tables

### Decision authority

| Domain | Primary authority | May object with evidence | Tie-breaker |
|---|---|---|---|
| Scope, SPEC, memory, backlog | dd-product-engineer | any agent | main thread; operator for a product-contract change |
| PLAN, implementation, tests | dd-sw-engineer-sr | dd-code-reviewer | main thread |
| Every review lens (architecture, security, QA, product, audit, AI surface) | dd-code-reviewer | dd-sw-engineer-sr | main thread |

### Escalation triggers — a report line, not a wait

1. The required SPEC or a resolvable `_RELEASE.json` `phase` missing or not
   approved (the `specs/AGENTS.md` precondition, heading "Before implementing", fails).
2. A CRITICAL security issue.
3. A dispatched agent returns `[SCOPE ERROR]`.
4. Three or more unresolved conflicts open.
5. The demand cannot decompose into jobs without changing an approved SPEC.

### Main-thread discipline

| Do | Because |
|---|---|
| Chain agents only through the main thread | Every hand-off stays traceable |
| Accept a hand-back only with its validation evidence | Acceptance is checked |
| Merge only as `worktrees/AGENTS.md`, heading "Merges, gates, review", says | One gate, one home |
| Edit production files only inside the tree its job runs in; a bug fix, where `specs/bugs/AGENTS.md`, heading "Resolution", says | The edit then passes its tree's merge checks and review. |
| Land an edit inside an open job as one of its commits | Micro-dispatch: the ritual wait it adds outweighs the edit |

## 5. Done when

- Every merge meets its gate (the "Merge only as" row above); every dispatch prompt carries the block of step 3.
- Every conflict either resolved via evidence-based authority or reported.
