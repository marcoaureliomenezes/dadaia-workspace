---
slug: harness-codex
title: harness-codex
tldr: "Entry harness on the Codex CLI: native AGENTS.md chain and .agents/skills; .codex/ carries config, hooks, the command policy and persona TOML."
summary: Codex reads the root map, the root->cwd AGENTS.md chain and .agents/skills natively; .codex/ holds config.toml, hooks.json, the command-policy rules and the five dd- persona TOMLs transcoded from .agents/agents/.
tags: [harness, codex, projection, hooks]
sources:
  - dadaia_workspace/core/harness_registry.py
  - dadaia_workspace/infrastructure/codex_doctor.py
  - dadaia_workspace/infrastructure/agent_transcodes.py
  - dadaia_workspace/infrastructure/runtime_config.py
  - dadaia_workspace/infrastructure/runtime_transforms/codex_assets.py
  - dadaia_workspace/infrastructure/runtime_transforms/hook_wrappers.py
---

## Surface

- Codex is an entry harness — the `codex` TUI and headless `codex exec` — reading the root `AGENTS.md` map, the root->cwd `AGENTS.md` chain and `.agents/skills/` natively; scoped law outside that chain reaches it by skill procedure ([[agentic-entities]]).
- `dadaia harness add codex` projects `.codex/config.toml` (the persona list, and the mypy and ruff caches under `.dadaia/tmp/`), `.codex/hooks.json`, `.codex/rules/dadaia-command-policy.rules` and one `.codex/agents/dd-*.toml` per persona of `.agents/agents/`. `dadaia public install` overwrites a hand edit in any of them.
- Every persona runs in Codex's `workspace-write` sandbox, a read-only one included: there read-only is discipline, not a sandbox ([[agent-orchestration]]).
- The command policy makes Codex prompt on `public install --force`, `context dead` and destructive or host commands (`rm`, `mv`, `cp`, `chmod`, `chown`, `sudo`, `docker`, `systemctl`), and allows `ls` and `cat`.
- Every other command, an ordinary `public install` or a push included, follows the operator's own Codex policy; a push still meets the repository's `pre-push` hook ([[sdd-gate-v3]]).

## Hooks

- `.codex/hooks.json` registers the hook behaviours ([[agentic-entities]]): the gate before a file edit (`apply_patch`, `Edit`, `Write`), the session heartbeat after every tool, context injection on each prompt and when a session starts or resumes, and the reaper when it starts or resumes.
- Codex reads the gate's `decision: block` and `reason` as they are; the injected context is shaped into Codex's own JSON ([[context-management]]).
- A Codex session needs no export to bind: its hooks take the session id from their payload, the id every command of the session and of its subagents sees in `CODEX_SESSION_ID`, or in `CODEX_THREAD_ID` on a Codex that sets only that ([[context-management]]).
- Codex runs a project hook only in a trusted project, and only once the operator trusted that hook's current content; the library sets no Codex trust itself.
- A session launched outside the workspace root, or in a project Codex does not trust, leaves no session record, so `context bind` and every write verb of `verdict.py` and `worktree.py` refuse it ([[context-management]]).
- The gate sees no shell call, so inside a governed session an ad-hoc subagent can still write a review verdict ([[sdd-gate-v3]]).
- No check proves that the hooks fire in a real Codex session: `dadaia certify`'s `codex-live-probe` only has a `codex exec` echo a marker ([[agent-evals]], [[consumer-agent-support]]).

## Models and doctor

- Each persona file names a Codex model id and a `model_reasoning_effort`, both from the persona's tier alias and effort in the applied template ([[agent-orchestration]]): `xhigh` and `max` become `high`, no effort becomes `medium`, and an alias with no Codex model fails the install.
- Beside drift, `dadaia public doctor` reports a persona file that cites a `dd-` skill or persona that does not exist (`D-CX-7`) and a Markdown file in `.codex/rules/`, which Codex does not read as a rule (`D-CX-8`).

## Dependencies

[[agentic-entities]], [[agent-orchestration]], [[sdd-gate-v3]], [[public-asset-distribution]].
