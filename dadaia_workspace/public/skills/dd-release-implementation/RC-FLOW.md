# RC-FLOW — the candidate arc (dd-release-implementation)

Disclosed reference reached from `SKILL.md` (Steps). The release has OPEN scope; each
CANDIDATE is one closed-scope cycle below; version and branch never change between
candidates. `WT` is `.dadaia/.venv/bin/dadaia worktree` (`worktrees/AGENTS.md`).

## Gate cadence

Each gate is owned elsewhere: a job closes at its one review, never one per task, and a parallel job and the candidate at `WT merge` (`worktrees/AGENTS.md` §Merges, gates, review); promote at the merge gate, `dd-gitflow-default` §3b.

- A `REJECTED` verdict or a failed E2E sends the job back to its tree.

## The candidate arc, step by step

An rc is the DAG of jobs its PLAN draws, Job 1 first; with no PLAN it is one job. Its `wt-rc` carries the define as its first commits and the reconcile as its last.

**Step 1 — Open a job.**
- A job starts once its PLAN edges are done, in the `wt-rc`; one the PLAN marks parallel opens its `wt-main` by `WT new` (`worktrees/AGENTS.md` §The tree). Its results are listed in the PLAN (`dd-release-definition` §The PLAN — jobs and results); with no PLAN they are the SPEC's.
- One dispatch works the whole job (`dd-manager-orchestration`, heading "Dispatch protocol").
- Done when: the job's tree and its agent exist.

**Step 2 — Commits.**
- Every task is a commit under its scope id (`dd-gitflow-default` §Commit shapes — each write in its own shape), in the job's tree.
- Done when: every result of the job is committed and the agent has handed back a clean tree.

**Step 3 — Job review.**
- The reviewer's verdict names the tree's HEAD; rework is a commit. For a `wt-main`, `WT merge` then fast-forwards `wt-rc`.
- The git history records job progress; no release-state bookkeeping is written. [`RELEASE-EVENTS.md`](RELEASE-EVENTS.md) is the current state-entry contract.
- Done when: the job is approved and on its `wt-rc`.

**Step 4 — Reconcile.**
- The rc's last commits, on its `wt-rc`, taken after the last job's hand-back and before the candidate's last review, the one over the HEAD Step 5 merges, which also uses what the candidate delivered (`dd-code-review`, What a job review reads and uses). Order: `release.py phase CLOSURE --specs <specs-dir>` first (its refusals: `worktrees/AGENTS.md` §Merges, gates, review). Then complete the disposition sweep and artifact GC. Last, when this candidate concludes the release or the operator orders it, run `release.py drift` and the memory pass (`MEMORY-UPDATE.md`) with its derived docs in the same merge.
- Closure scope: after `phase CLOSURE`, only what `specs/bugs/AGENTS.md` §Resolution admits lands on this `wt-rc`.
- Persist the closure narrative only through the summary and the memory entry of a pass, described by [`RELEASE-EVENTS.md`](RELEASE-EVENTS.md). The underlying ledgers and artifacts remain the records of their own disposition and GC work. A closed SPEC and PLAN are not written.
- Disposition sweep: a picked backlog entry exits by `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py exit <slug> --disposition … --specs <specs-dir>`, once; an audit finding moves by `python3 .agents/skills/dd-audit-project/scripts/audit.py disposition <dir> <finding> --disposition … --specs <specs-dir>`, and `audit.py close <dir> --sha <window-end> --specs <specs-dir>` closes an audit with none `open`; ledger dispositions follow `.agents/skills/dd-backlog-definition/scripts/schemas/histo-record-v1.schema.json`; `python3 .agents/skills/dd-bug-resolution/scripts/bugs.py archive <ids> --specs <specs-dir>` moves the named terminal records to the history.
- Artifact GC: `.dadaia/.venv/bin/dadaia doctor` dry, then `--fix`; resolve or hold every reported artifact through the doctor's own procedure.
- Done when: the reconcile commits are on `wt-rc`; `.dadaia/.venv/bin/dadaia doctor` is clean.

**Step 5 — Merge the `wt-rc`.**
- `WT merge` of the `wt-rc` into the work branch; the work → integration merge is publication's (`dd-gitflow-default` step 8).
- Done when: the `wt-rc` is merged.

The arc ends here. Promote and what follows it: `dd-gitflow-default` Steps, steps 9-12.
