---
slug: harness-copilot
title: harness-copilot
tldr: Entry harness on GitHub Copilot CLI — native root AGENTS.md and .agents/skills; .github/ carries agent transcodes and two hook files, bootstrap at start.
summary: Copilot reads the universal surface natively; its projection is the five dd- personas as .github/agents/*.agent.md and two hook files, the gate's answering in permissionDecision JSON and the session start's in additionalContext JSON, and nothing else under .github/.
tags: [harness, copilot, projection, hooks]
sources:
  - dadaia_workspace/core/harness_registry.py
  - dadaia_workspace/infrastructure/agent_transcodes.py
  - dadaia_workspace/infrastructure/runtime_transforms/hook_wrappers.py
---

## Surface

- `dadaia harness add copilot` renders `.github/agents/dd-*.agent.md` from the authored personas — frontmatter reduced to `name`, `description`, `tools`, body verbatim, compared byte-wise.
- `.github/` is shared with a repository's own workflows: the projection owns only `agents/*.agent.md` and `hooks/*.json` and never touches anything else there.

## Hooks

- The hook behaviours ([[agentic-entities]]) arrive as two files in the `.github` hooks directory: `pre-tool-use.json` runs the gate before every tool, and `session-start.json` the context injection and then the reaper.
- ctx-inject answers in Copilot's `additionalContext` JSON: the bound context's bootstrap, `constitution.md` included ([[context-management]]); there is no prompt-time injection, so a bind shows at the next session start.
- The library reads no session id from Copilot: a session binds by exporting `DADAIA_SESSION_ID` (then `context bind`), or `DADAIA_CONTEXT` alone, into its launching environment.
- Copilot decides by stdout JSON, so the wrapper answers only a deny, remapped to `{"permissionDecision": "deny", "permissionDecisionReason": <reason>}`; an allow emits nothing ([[sdd-gate-v3]]).
- `dadaia certify`'s `copilot-live-probe` checks that the `copilot` binary answers `--version`, reporting SKIP `UNVERIFIED` when it is absent; no version floor.

## Dependencies

[[agentic-entities]], [[public-asset-distribution]], [[sdd-gate-v3]], [[context-management]], [[workspace-init]].
