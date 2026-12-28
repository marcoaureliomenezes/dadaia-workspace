# The bug loop

RED → fix → review, in the tree that found the defect; a record only for a defect that stays open. The rules are
the bug law's, `dadaia_workspace/public/scaffold/bugs/AGENTS.md`.

## 1. Record a defect that stays open

A bug is a merged change that reproducibly breaks a documented contract; a failure inside
an unmerged worktree is rework. A record exists when the operator asks, when the change that
found the defect merges without fixing it, or when it reproduces on the published version.

```bash
python3 .agents/skills/dd-bug-resolution/scripts/bugs.py append \
  --bug-id doctor-exits-zero-with-errors --reported-by dd-sw-engineer-sr \
  --title "doctor exits 0 while reporting error findings" \
  --severity HIGH --component "cli/commands/doctor.py#run" \
  --context demo --symptom "…" --repro "…" --expected "…" --correlates none --specs <specs-dir>
```

The ledger holds one record per bug, keyed by id. `append` prints each earlier bug whose
id-line fix commit touched a path the `component` names, with the REBUILD due on that
path when a child bug (its `caused_by` names an earlier fix of the path) landed after the path's last REBUILD, opens the record, refuses a duplicate id or a `component` naming no tracked path, and
requires `--correlates` as ledger or archive ids (repeated or comma-separated), or `none`;
`update --set correlates=<a>,<b>` records a correlate found later. `component` is precise free text; its tracked paths
are the bug's files. Every supplied value passes the same privacy check used by the push gate.

Not a bug: an agent mistake, wrong usage, an environment limit, designed validation, law
ambiguity or a missing feature.

## 2. Lineage, then RED

Read the history of each file the fix touches, by the query
`dd-bug-resolution/LINEAGE.md` names. Inspect each prior fix and blame the production
lines the new fix replaces.

Then add the lowest-level case that fails for the real cause before production code
moves, in its own `test(` commit; an existing contract test that already goes red on the bug is that case. Existing assertions remain contract evidence.

## 3. Fix at the owning seam

Replace the faulty path and let the RED case turn GREEN. Prefer deletion and locality over
a wrapper around the old behavior. The fix commit's body carries `Symptom:`, `Cause:` and, when the introducing commit is known, `Caused-by:`; the reviewer reads the stated cause.

## 4. Resolve a recorded bug

Its fix commit holds a `fix(bugs): <id> — …` line, from which `resolve` derives `fix_sha`.

```bash
python3 .agents/skills/dd-bug-resolution/scripts/bugs.py resolve <bug-id> --specs <specs-dir> \
  --cause "…" --caused-by none --solution "…"
```

- `resolve` requires `cause`, `caused_by` and `solution`, derives `fix_sha`, then stamps
  `status: resolved` and `closed_at`.
- `caused_by` names a live or archived bug, a known release task, or `none`; `resolve`
  refuses a bare task id several candidates carry, naming its `<M.m.p>-rc<N>/<id>` forms, and
  `check` refuses a dangling link or loop.
- `supersede --by` and `reject --reason` are the other terminal transitions.
- `update <id> --set field=value` uses the schema's mutability classes and cannot replace
  transition-owned state.
- Every write validates the candidate bytes before atomic replacement, so refusal leaves
  both ledger files unchanged.

`bugs.py archive <ids…> --specs <specs-dir>` moves exactly the named terminal records into
`specs/bugs/_archive/bugs_histo.jsonl`. The archive retains historical record shapes as
readable history; new writes use the lean schema.
