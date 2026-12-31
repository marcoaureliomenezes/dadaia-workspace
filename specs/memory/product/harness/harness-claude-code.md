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

- Claude Code dispatches sub-agents natively (the Agent tool): the main thread dispatches the five `dd-` personas as sub-agents ([[agent-orchestration]]).
- It reads the root `AGENTS.md` map natively at session start when no `CLAUDE.md` sits on or above the cwd, and the workspace ships none; a scoped `AGENTS.md` attaches when a file in its directory is read ([[agentic-entities]]).
- `.claude/skills/<name>` and `.claude/agents/<name>.md` are relative symlinks into `.agents/skills/` and `.agents/agents/`, with a hash-verified copy where the platform refuses a symlink; `dadaia public doctor` judges every entry ([[public-asset-distribution]]).
- A read-only persona cannot use the file-edit tools; any other runs with file edits accepted ([[agent-orchestration]]).

## Hooks and binding

- `dadaia harness add claude` writes `.claude/settings.json` and the symlinks. In that file the library owns its own hook commands and `env` keys, one by one: every other key and hook stays, an operator's command inside a library matcher group included.
- `dadaia harness remove claude` takes only those commands and keys out, and deletes the file when nothing else is in it. A `settings.json` that is a link or not readable JSON is kept whole, with a `[warn]` line ([[workspace-init]]).
- `dadaia public doctor` warns on each hook command in `.claude/settings.json` that is not dadaia's; it never counts one as drift.
- The settings' `env` points the mypy and ruff caches into `.dadaia/tmp/` and the Playwright MCP output into `.dadaia/mcps/playwright`.
- `.claude/settings.json` is PROTECTED, and so is `.claude/settings.local.json`, which outranks it ([[sdd-gate-v3]]).
- The hook behaviours ([[agentic-entities]]) are registered there: the gate before a file edit or a `Bash` call, the session heartbeat after every tool, context injection on each prompt and at session start, and the reaper at session start; each repository's `pre-push` hook runs beside them ([[sdd-gate-v3]]).
- On `Bash` the gate judges one act, writing a review verdict: `verdict.py … --verdict` is refused to every agent but the dispatched `dd-code-reviewer`, since Claude Code names the running subagent ([[sdd-gate-v3]]).
- A compaction or a `/clear` injects the bootstrap again, as a new session does.
- A block denies the call and gives its reason; an allow carries no permission verdict, so the user's own permission prompts are never bypassed.
- `dadaia context bind <ctx>` needs no export: it records the bind under Claude Code's own session id (`CLAUDE_CODE_SESSION_ID`). That context's bootstrap — its onboarding next step while one remains, `constitution.md`, tech-stack section, product photo page, open worktrees and CLI help digest — is then injected once, and again after a re-bind ([[context-management]]).

## Dependencies

[[agentic-entities]], [[agent-orchestration]], [[sdd-gate-v3]], [[context-management]], [[public-asset-distribution]], [[workspace-init]].
