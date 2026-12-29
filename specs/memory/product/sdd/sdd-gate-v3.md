---
slug: sdd-gate-v3
title: sdd-gate-v3
tldr: No-lock enforcement — root-entry hygiene and SDD write policy before tools; branch and privacy checks at push.
summary: The gate before a tool call and the gate before a push — what each judges, what it refuses and with which fix, and where it lets a call through.
tags: [gate, hooks, scope, privacy, git]
sources:
  - dadaia_workspace/hooks/pre_gate.py
  - dadaia_workspace/hooks/root_whitelist.py
  - dadaia_workspace/hooks/sdd_gate.py
  - dadaia_workspace/hooks/translate.py
  - dadaia_workspace/hooks/_common.py
  - dadaia_workspace/features/spec_context/gate_policy.py
  - dadaia_workspace/core/invocation.py
  - dadaia_workspace/core/linked_tree.py
  - dadaia_workspace/infrastructure/runtime_transforms/hook_wrappers.py
  - dadaia_workspace/cli/commands/ci.py
  - dadaia_workspace/features/chokepoints/**
  - dadaia_workspace/public/scripts/pre-push-ci-gate.sh
  - dadaia_workspace/public/skills/dd-bug-resolution/scripts/privacy_baseline.json
  - dadaia_workspace/infrastructure/git_objects.py
  - dadaia_workspace/core/models/git_scan.py
---

## Pre-tool gate

- The gate judges file-tool writes and one shell act; a file written by a shell command is not judged. Claude Code runs it on its file-editing tools and `Bash`, Codex and Kimi Code on their file-editing tools, Cursor, Devin and Copilot on every tool.
- A patch is judged on every file it names, a move's destination included; the first refusal blocks the whole call.
- A write that would create an entry the workspace layout does not admit is refused: at the root, in `.dadaia/`, in a closed `.dadaia/` zone, or a folder of `repos/` that no context owns or of `worktrees/` that no ALIVE one does. A `.dadaiaignore` pattern admits an entry, an existing path is never refused here, and `NotebookEdit` is not checked for this.
- PROTECTED paths always refuse: projected files, hook wiring, the root `AGENTS.md`, the CLI's own state and session files, `.dadaiaignore`, the privacy denylist and the operator's `[protected]` globs. Anything else in the `.dadaia/` output and scratch zones is accepted.
- `repos/<slug>/` accepts only `specs/audits/`; every other change is written in a worktree.
- A bound session writes only to its context's main and associated repos; one with a session id and no bind owns none ([[context-management]]).
- A session with neither a session id nor a `DADAIA_CONTEXT` bind is not held to a scope; every other check still applies to it.
- A write inside a worktree git linked from a repo of this workspace is in scope for any session: opening the tree is the authorization. Any other folder under `worktrees/<slug>/` follows that repo's scope.
- The gate reads no SDD artifact, so no release phase blocks a write, and it takes no lock: two sessions may write the same file.
- The gate fails open: a missing workspace venv (with a warning), a run past 10 seconds or an unreadable payload lets the call through, and a check that errors is skipped.
- The one shell act is writing a review verdict: a command that names `verdict.py` or `-m verdict` together with `--verdict` is refused for every session but the dispatched `dd-code-reviewer`. Only Claude Code enforces it; the other harnesses do not show the gate the shell call or do not say which agent makes it.
- That check reads text: a command that only mentions the two is refused too, and a name spelled through a glob, a brace or a variable is not caught.

## Fix contract

- Every refusal carries one fix line, with real values: `fix: <command>`, `fix: Agent action: <one act>` for an act no single command does, or `fix: Operator action: <one act>` for what only the operator can do, such as making git runnable. A command the host shell cannot spell becomes an `Agent action:` ([[cross-platform-portability]]).
- The fix leads to the allowed way to do the work: a scratch directory for a stray file or a draft of an operator's file, `public install` for a projected file, `context bind` for another context's repo, `worktree list` for a write under `repos/`.

## Push chokepoint

- Each repo's pre-push hook runs `dadaia ci push-gate-check` from the first workspace venv found above the repo, never from the repo's own `.venv`; with none it refuses the push. It is the only git hook installed: a commit, merge or branch move made with raw git meets no gate until the push or `worktree merge`.
- Pushable branches are the principal, the integration, a work branch and the `wt-rc`, `wt-main` and backlog-lane branches ([[worktrees]]), each from the local branch of the same name. Another local name is refused with its `git branch -m` fix, any other branch with the `Agent action:` to land the work by `worktree merge`.
- Tags skip the branch check but are scanned. Nothing on the client refuses a branch deletion or a force-push, not even of the principal or integration branch: that rule is law, and branch protection on the host is the project's own.
- Without a usable `gitflow:` block in the committed `specs/constitution.md`, the gate warns with the fix and judges by the default: `main`, `develop`, `feature/<M.m.p>`.
- With several local work branches the gate warns with the act that leaves one, and goes on. A work branch it cannot read, malformed push input, git that cannot run or an unreadable range refuses the push.
- The privacy scan reads what the push publishes for the first time: file text, commit messages and tag messages. It looks for the packaged secret and address patterns and for the operator's denylist terms, from the file `$DADAIA_PRIVACY_DENYLIST` names, else from the workspace that holds the repo. A term that the repo's own name equals or contains is not searched ([[bug-ledger]]).
- A denylist file that is not one JSON object refuses the push; it is never read as no terms.
- File paths are checked against the packaged patterns only: a denylist term in a path is masked in the output, not refused.
- Not scanned: the text of a binary file and what a file holds past its first 5 MB, both reported as a warning; and IPv4 addresses in generated lock files, whose version numbers look like them.
- A value already published in the same file is not refused again, except in a file over 5 MB or in one whose exact content the push holds at two paths; the same value in another file is refused.
- A refusal lists up to 10 files, each with the line of its first match, the value masked. Its fix is to remove the term from the unpublished commits by hand; the gate never offers to rewrite published history.
- `push-gate-check --onto <base>` runs the same scan over `<base>..HEAD` for a merge ([[worktrees]]), on a branch of any name and with no branch check.

## Dependencies

[[context-management]], [[workspace-doctor]], [[worktrees]], [[agentic-entities]], [[public-asset-distribution]], [[ARCHITECTURE]].
