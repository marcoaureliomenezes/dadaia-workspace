---
slug: agent-comms
title: agent-comms
tldr: Agents hand work over as validated handoff-v1 JSON that expires after one day; the reviewer's verdict is one more such record, kept, and read by the merge gate.
summary: The JSON handoff between agents, its optional HTML report, the reviewer's verdict and the candidate readout computed from verdicts, and the one validator of all of them.
tags: [agent-comms, handoff, schema]
sources:
  - dadaia_workspace/core/handoff_index.py
  - dadaia_workspace/cli/commands/reports.py
  - dadaia_workspace/public/schemas/handoff-v1.schema.json
  - dadaia_workspace/public/skills/dd-handoff-emitter/**
---

## Handoffs

- `handoff-v1` is the JSON record an agent emits for the agent or main thread that acts next, written to `.dadaia/handoff/<context>/<UTC>-<agent>-<slug>.handoff.json`.
- An optional HTML report at `.dadaia/reports/<context>/<UTC>-<agent>-<slug>.html`, never reaped or committed, is referenced by `artifact.path` plus `artifact.content_hash`.
- `schema_version` accepts `handoff-v1.2` alone; `self_pull.refs`, the `specs/` files the session read, is required and never empty.
- Every finding carries `fix_recommendation` except one of severity INFO.
- `.dadaia/agentic/schemas/handoff-v1.schema.json` defines every field: agents assemble a handoff against it and the CLI validates against it. No harness directory gets a copy.
- Every handoff expires one day after its mtime, with or without an artifact: the session-start reaper moves it to `.dadaia/reaped/` ([[workspace-doctor]]).
- The main thread deletes a coordination handoff sooner, once the agent it names has acted on it.

## Verdicts

- `dd-code-reviewer` records `APPROVED` or `REJECTED` through the emitter's `verdict.py`, its one write, into `.dadaia/states/verdicts/<context>/`, which file tools cannot write and no reaper empties.
- A verdict is bound to the commit judged (`reviewed_sha`) and to the hash of that range's diff and commit messages (`diff_sha256`).
- `verdict.py` validates the file it wrote before it prints the path, so a printed path is a valid verdict; an invalid file is deleted and the refusal names the failing field, with one fix line. A `--context` or `--slug` outside its name grammar and a workspace CLI that cannot start are refused too.
- `dadaia worktree merge` lands a tree only when the newest verdict naming its HEAD, or an earlier commit of its branch with the same `diff_sha256`, is a valid `APPROVED`; a task tree and a ledger-only backlog diff need none ([[worktrees]]).

## Candidate readout

- `verdict.py stats <M.m.p>-rc<N> [--specs <dir>]` prints one candidate's table, each metric with its value and target, from the ledgers, the verdicts and git, never a remote: fix-induced bugs, first-pass approval, closure duration, commits after closure and memory drift.
- The fix-induced share counts the bugs closed from the previous candidate's CLOSURE to this one's, or to now while it is open, so each bug counts in one candidate ([[bug-ledger]]).
- First-pass approval is the share of trees, lanes included, whose first verdict between the candidate's birth and its CLOSURE is `APPROVED`; only verdicts of the context that owns the repo count.
- Closure duration runs from CLOSURE to the first merge on the integration branch that holds the closure commit. Commits after closure leave out ledger, memory, release-state and audit commits and `block:` fixes. Memory drift is read for the newest candidate only.
- A value the local data cannot give reads `n/a`, as does every value of a candidate the release log never names; the last row dates the oldest verdict read. A release state `release.py check` refuses, or a failing `context list`, stops the command with its fix line ([[release-lifecycle]]).

## Validation

- `dadaia reports validate` is the `reports` group's only verb and the one handoff validator; the verdict writer and the merge call it. It exits 0 when all files are valid and 1 on any refusal: an invalid file, a path not found, a bare call, no workspace.
- `--all` scans `.dadaia/handoff/`; `--release` keeps the files of one `release_id`, and every invalid one; `--json` emits machine output; `--workspace` pins the workspace root.
- Each `self_pull` ref must name an existing file, looked up in the `--reviewed-root` tree when given, then in the context's main repo, then at the workspace root; a ref that leaves its root is refused.
- A declared `artifact.path` must stay inside the workspace, with no `..` or symlink escape, and its SHA-256 is recomputed: any `hash_status` but `match` (`mismatch`, `missing_artifact`, `missing_hash`) fails the file.

## Dependencies

[[public-asset-distribution]] — the schema reaches `.dadaia/agentic/schemas/` through staging; [[workspace-doctor]] — the TTL reaper; [[worktrees]] — the merge's verdict gate.
