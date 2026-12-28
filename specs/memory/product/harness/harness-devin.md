---
slug: harness-devin
title: harness-devin
tldr: Entry harness on the Devin CLI — native AGENTS.md, .agents/skills and .agents/agents; its one file, .devin/hooks.v1.json, wires gate, injection and reaper.
summary: Devin reads the universal surface, the personas included, natively, so its own directory holds one file, .devin/hooks.v1.json, and it reads the gate's answer without translation.
tags: [harness, devin, projection, hooks]
sources:
  - dadaia_workspace/core/harness_registry.py
  - dadaia_workspace/infrastructure/agent_transcodes.py
  - dadaia_workspace/infrastructure/runtime_transforms/hook_wrappers.py
---

## Surface

- Devin CLI is an entry harness reading the root `AGENTS.md` map, nested `AGENTS.md` files lazily on file access, `.agents/skills/` and `.agents/agents/` natively, so no persona copy is projected ([[agentic-entities]]).
- `dadaia harness add devin` writes one file in Devin's own directory, `.devin/hooks.v1.json`, beside the shared `.agents/` set and the hook wrappers under `.dadaia/hooks/` ([[public-asset-distribution]]).

## Hooks

- `.devin/hooks.v1.json` runs the hook behaviours ([[agentic-entities]]): the gate before every tool, context injection on each prompt and at session start, and the reaper at session start.
- Devin reads the gate's `decision: block` and `reason` as they are, so the wrapper translates nothing ([[sdd-gate-v3]]).
- The library reads no session id from Devin: a session binds by exporting `DADAIA_SESSION_ID` (then `context bind`), or `DADAIA_CONTEXT` alone, into its launching environment.
- `dadaia certify`'s `devin-live-probe` checks that the `devin` binary answers `--version`, reporting SKIP `UNVERIFIED` when it is absent; no version floor.

## Dependencies

[[agentic-entities]], [[public-asset-distribution]], [[sdd-gate-v3]], [[context-management]], [[workspace-init]].
