---
slug: harness-claude-code
title: harness-claude-code
tldr: Entry harness with native sub-agent dispatch; reads the root AGENTS.md map natively and reaches skills and personas through per-entry symlinks into .agents/.
summary: How Claude Code loads the workspace law, reaches the five dd- personas and the skills, binds a session, and which hook events carry the workspace's behaviours.
tags: [harness, claude-code, projection, hooks]
sources:
  - dadaia_workspace/core/harness_registry.py
  - dadaia_workspace/infrastructure/runtime_config.py
  - dadaia_workspace/infrastructure/agent_transcodes.py
  - dadaia_workspace/infrastructure/runtime_transforms/hook_wrappers.py
---

## Load path

- Claude Code is the harness with native sub-agent dispatch (the Agent tool): the main thread runs there and dispatches the five `dd-` personas as sub-agents ([[agent-orchestration]]).
- It reads the root `AGENTS.md` map natively at session start when no `CLAUDE.md` sits on or above the cwd; a scoped `AGENTS.md` attaches when a file in its directory is read ([[agentic-entities]]).
- The workspace ships no `CLAUDE.md` and `dadaia init` prints no settings advice — the root `AGENTS.md` is read natively; sessions launch at the workspace root.
- `.claude/skills/<name>` and `.claude/agents/<name>.md` are relative symlinks into `.agents/skills/` and `.agents/agents/`, with a hash-verified copy where `os.symlink` fails; `dadaia public doctor` judges every entry ([[public-asset-distribution]]).
- Least privilege is rendered into each persona at install from its `read_only` field: `permissionMode` `default` and the file-edit tools in `disallowedTools` for a read-only persona, `permissionMode` `acceptEdits` for any other.

## Hooks and binding

- `dadaia harness add claude` writes `.claude/settings.json` and the symlink set; its `env` carries the absolute tool caches under `.dadaia/tmp/<tool>-cache` and `PLAYWRIGHT_MCP_OUTPUT_DIR=<ws>/.dadaia/mcps/playwright`; every other key the operator set there is kept; `.claude/settings.local.json`, which outranks that registration, is PROTECTED beside it (`HookDialect.overrides`, [[sdd-gate-v3]]).
- The hook behaviours ([[agentic-entities]]) are registered there: `PreToolUse` `dadaia_workspace.hooks.pre_gate` (matcher `Edit|Write|MultiEdit|NotebookEdit|Bash`, the rows of `hook_wrappers.HOOK_DIALECTS`), a match-all `PostToolUse` `dadaia_workspace.hooks.sdd_post_gate` (the session heartbeat), `UserPromptSubmit` and `SessionStart` `dadaia_workspace.hooks.ctx_inject`, and the session-start reaper; each repository's `pre-push` hook runs beside them ([[sdd-gate-v3]]).
- Claude Code's pre-tool payload names the running subagent under `agent_type`, its registry record's `subagent_key`, so on `Bash` the gate judges only the verdict-writer act: `verdict.py … --verdict` from any session but the dispatched `dd-code-reviewer` is refused ([[sdd-gate-v3]]).
- `SessionStart` matchers `startup`, `resume`, `compact` and `clear` re-emit the bootstrap after a compact or `/clear` as well as at a new session.
- A block answers `hookSpecificOutput.permissionDecision: deny` with its reason, the top-level `decision: block`/`reason` pair riding along for other consumers; an allow carries no permission verdict, so the user's permission prompts are never bypassed.
- `dadaia context bind <ctx>` records the bind in this session's own record, keyed by Claude Code's native session id (`CLAUDE_CODE_SESSION_ID`); ctx-inject then injects that context's bootstrap — its onboarding next step while one remains, `constitution.md`, tech-stack section, product photo page and open worktrees — once, and again after a re-bind ([[context-management]]).

## Dependencies

[[agentic-entities]], [[agent-orchestration]], [[sdd-gate-v3]], [[context-management]], [[public-asset-distribution]].
