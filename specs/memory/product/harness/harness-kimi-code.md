---
slug: harness-kimi-code
title: harness-kimi-code
tldr: "Entry harness with an empty projection: reads root AGENTS.md, .agents/skills and .agents/agents natively; user-level hook shims; binds by an exported variable."
summary: Kimi Code consumes the universal surface directly and projects nothing into the workspace; its hooks are a managed block and shims in the user-level Kimi home, and its session binds through an exported DADAIA_SESSION_ID and context bind, or through DADAIA_CONTEXT when no session id is set.
tags: [harness, kimi-code, hooks, binding]
sources:
  - dadaia_workspace/core/harness_registry.py
  - dadaia_workspace/infrastructure/runtime_config.py
  - dadaia_workspace/infrastructure/runtime_transforms/hook_wrappers.py
---

## Load path

- Kimi Code is an entry harness and an operator-installed external CLI (`kimi`), never a Python dependency.
- It reads the root `AGENTS.md` map, the root->cwd `AGENTS.md` chain, `.agents/skills/` and `.agents/agents/` (Claude-style Markdown) natively, so its workspace projection is empty; scoped law outside the chain reaches it by skill procedure ([[agentic-entities]]).

## Hooks

- Kimi Code has no project-level hook config, so its hooks are a marker-delimited block in the user-level `$KIMI_CODE_HOME/config.toml` (default `~/.kimi-code/config.toml`); content outside the markers is never touched.
- `dadaia public install` overwrites a hand edit inside the markers. `dadaia harness remove kimi-code` leaves that home as it is, since every workspace of the user shares it, and names it in one line ([[workspace-init]]).
- The block runs five shims under `$KIMI_CODE_HOME/hooks/`, `dadaia-kimi-*.sh`, or `dadaia-kimi-*.cmd` on Windows, for the hook behaviours ([[agentic-entities]]): the gate before an `Edit` or a `Write`, the session heartbeat after every tool, context injection on each prompt and after a compaction, and the reaper at session start.
- Each shim serves the nearest workspace at or above the hook's cwd, so one block serves every workspace; outside one, or in one without its venv, it lets the call through. A block reaches Kimi as exit 2 with the reason on stderr ([[sdd-gate-v3]]).
- The shims and the block are the only dadaia assets installed outside the workspace tree; `dadaia public doctor` reports their drift.
- `dadaia certify`'s `kimi-code-live-probe` checks that `kimi` answers `--version`, reporting SKIP `UNVERIFIED` when it is absent.

## Binding

- The library reads no session id from Kimi Code, so a session binds through its launching environment: `DADAIA_SESSION_ID` exported before it opens, then `dadaia context bind`; or `DADAIA_CONTEXT`, which counts only when no session id is set ([[context-management]]).

## Dependencies

[[agentic-entities]], [[context-management]], [[sdd-gate-v3]], [[public-asset-distribution]], [[workspace-init]].
