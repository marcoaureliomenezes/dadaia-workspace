---
slug: agent-comms
title: agent-comms
tldr: The handoff-v1 JSON contract agents emit, its validator behind `dadaia reports validate`, and ack-on-consume deletion with a one-day TTL.
summary: Agent-to-agent coordination is a JSON handoff under the workspace handoff tree, validated against the packaged handoff-v1 schema, with an HTML report as optional evidence.
tags: [agent-comms, handoff, schema]
sources:
  - dadaia_workspace/core/handoff_index.py
  - dadaia_workspace/cli/commands/reports.py
  - dadaia_workspace/public/schemas/handoff-v1.schema.json
  - dadaia_workspace/public/skills/dd-handoff-emitter/**
---

## The contract

- `handoff-v1` is the JSON record an agent emits for the agent or main thread that acts next, written to `.dadaia/handoff/<context>/<UTC>-<agent>-<slug>.handoff.json`.
- An optional HTML report at `.dadaia/reports/<context>/<UTC>-<agent>-<slug>.html` — an output zone never reaped or committed — is referenced by `artifact.path` plus `artifact.content_hash`.
- `schema_version` accepts `handoff-v1.2` alone; `self_pull.refs`, the `specs/`-prefixed atoms the session read, is required and never empty.
- Every finding carries `fix_recommendation` except one of severity INFO.
- An optional `verdict` (`APPROVED`/`REJECTED`) records `dd-code-reviewer`'s verdict, written only by the emitter's `verdict.py` (the reviewer's one write) into the protected `.dadaia/states/verdicts/<context>/`, outside every reaped zone, which binds it to `reviewed_sha`, the commit judged (a SHA-1 or SHA-256 object id), and `diff_sha256`, the hash of its diff from the worktree script's `hash`, fills `artifact` (`{"type": "other"}`) and `metrics` (`{}`) when the body omits them, then validates the written file with `reports validate --reviewed-root <tree>` (a workspace CLI that is missing or cannot start is a refusal carrying the `uvx dadaia-workspace init` fix; a CLI that refuses before validating is relayed as one `[error]` line holding its message without the `Error: ` prefix, with its own fix line): a file that fails is deleted and the refusal names the failing field, so the printed path is a valid verdict. `--context` follows the kernel's context-name grammar, and every `verdict.py` refusal prints one `fix:` line; the `merge` verb of `dadaia worktree` lands a `wt-main`, `wt-rc`, backlog, hotfix or change tree only when the newest verdict naming its HEAD, or an earlier sha of its branch bound to the same diff and message series, as `reviewed_sha` is a valid `APPROVED` whose `diff_sha256` matches the diff the merge lands, a task and a ledger-only backlog diff needing none ([[worktrees]]).
- `verdict.py stats <M.m.p>-rc<N> [--specs <dir>]` prints one candidate's local readout table, each metric with its value and target, read from the ledgers, the verdict handoffs and git, never a remote or a host CLI: (1) fix-induced bugs, the share of records closed in the bug window whose `caused_by` is not `none`; (2) first-pass approval, the share of trees, lanes included, whose first verdict between the candidate's birth and its CLOSURE stamp is `APPROVED`; (4) closure duration, the CLOSURE stamp to the first merge on the integration branch's first-parent line that holds the candidate's CLOSURE subject commit, else `n/a`; (6) commits landed after that commit that are neither a closure-record shape, an audits-only commit nor a `block:` fix, `n/a (no closure commit)` for a closed candidate whose CLOSURE commit is gone; (7) the atoms `release.py drift` names, for the newest candidate only; (9) the REBUILD-due fixes among the bugs closed in the bug window. The bug window runs from the previous candidate's CLOSURE stamp (empty for the first candidate) to this one's (now while it has none), read from `_RELEASE.json`'s `log`, so a bug closed between two candidates counts in exactly one; its counts come from running `bugs.py stats --closed-after <ts> --closed-until <ts>`, never from importing the ledger's code. It first runs `release.py check` on the specs tree and refuses, with `[error]` and check's first finding and one fix line, any tree check refuses — a release state that breaks the release schema included — then reads `_RELEASE.json`; a version with no release folder, a candidate the log never names, or a malformed name reads `n/a` for every metric. Only verdicts of the context that owns the repo count, the repo named by the kernel's one main-checkout helper so a worktree reads the same table as its checkout, and the context and its integration branch read through the bug ledger's one context reader ([[bug-ledger]]), whose failing `context list --json` refuses with the CLI's own fix. A last row names the oldest verdict record read, and a value the local data cannot give reads `n/a` ([[release-lifecycle]]).
- `dadaia_workspace/public/schemas/handoff-v1.schema.json` is the single source of field semantics, staged to `.dadaia/agentic/schemas/` and never projected into a harness root; only the CLI reads it.

## Validation

- `dadaia reports validate` is the `reports` group's only verb: exit 0 all valid, 1 any refusal (an invalid file, a path not found, a bare call, no workspace); `--all` scans `.dadaia/handoff/`, `--release` filters by `release_id`, `--json` emits machine output.
- `--workspace` pins the workspace root; `--reviewed-root` resolves `self_pull.refs` against another tree (a worktree at the reviewed commit) before `<ref>` under the context's main repo, then under the workspace root.
- `dadaia_workspace/core/handoff_index.py` is the one handoff validator, which `dadaia reports validate` runs: `Handoff.validate()` checks schema shape (through `jsonschema`), version, the `self_pull` rule and the artifact hash. The skill scripts validate through that verb and list verdicts through the kernel's `_handoffs.py`.
- The schema requires non-empty `self_pull.refs`; the reader checks that each names an existing file inside its boundary root.
- With `artifact.path` present the artifact is resolved inside the workspace (no `..` or symlink escape) and its SHA-256 recomputed; its hash status, in `--json` as `hash_status`, is `match`, `mismatch`, `missing_artifact` or `missing_hash` (an absent or empty `content_hash`), and any status but `match` fails `artifact.content_hash`.

## Lifecycle

- A consumed coordination handoff is deleted by the main thread once the agent it names has acted on it, scoped to that one file, refusing a target outside `.dadaia/` and never following a symlinked directory (`dd-handoff-emitter`).
- The `handoff` zone has a one-day TTL: every handoff expires one day after its mtime and `dadaia doctor --fix --expired-only` moves it to `.dadaia/reaped/` at session start, `artifact.path` or not ([[workspace-doctor]]).

## Dependencies

[[public-asset-distribution]] — the schema reaches `.dadaia/agentic/schemas/` through staging; [[workspace-doctor]] — the TTL reaper; [[worktrees]] — the merge's verdict gate.
