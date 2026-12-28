---
slug: sdd-gate-v3
title: sdd-gate-v3
tldr: No-lock enforcement — root-entry hygiene and SDD write policy before tools; branch and privacy checks at push.
summary: The two-policy pre-tool gate, path classes and bind scope, fail-open boundaries, one-fix refusal shape, range-scoped git publication chokepoint, and the verdict-writer act.
tags: [gate, hooks, scope, privacy, git]
sources:
  - dadaia_workspace/hooks/pre_gate.py
  - dadaia_workspace/hooks/root_whitelist.py
  - dadaia_workspace/hooks/sdd_gate.py
  - dadaia_workspace/hooks/translate.py
  - dadaia_workspace/cli/commands/ci.py
  - dadaia_workspace/features/chokepoints/**
  - dadaia_workspace/public/skills/dd-bug-resolution/scripts/privacy_baseline.json
  - dadaia_workspace/infrastructure/git_objects.py
  - dadaia_workspace/core/models/git_scan.py
---

## Pre-tool gate

- One entrypoint reads a payload once and evaluates root-whitelist then SDD gate; first block wins. An `apply_patch` payload is judged on every file its headers name, a move's destination included. A policy exception or unreadable payload fails open.
- Root-whitelist blocks only a file-tool write that creates a new path the workspace layout classifies as slop. Editing an existing path is not a root-entry creation.
- The SDD gate classifies writes as ADDITIVE, PROTECTED or MUTATING. ADDITIVE zones accept their declared outputs; PROTECTED paths refuse; MUTATING repository writes are scope-checked and repository checkouts accept only the audit exception.
- A bind's scope is its context's main and associated repositories. The gate finds the session by the one session-id rule, the hook payload's id included ([[context-management]]); an identified but unbound session owns none. A write inside a worktree git linked from a repo of this workspace is in scope for any session, since opening the tree is the authorization; a folder under `worktrees/` holding no such tree inherits the owning repository's scope.
- The gate reads no release phase or SDD artifact and acquires no lock. A permitted write records advisory presence only where the harness has a post-tool lane.
- The gate judges file-tool writes and one shell act. Its matchers are `hook_wrappers.HOOK_DIALECTS`' rows: Claude Code registers it on its file-editing tools and `Bash`, Codex and Kimi Code on their file-editing tools only. It does not police which Python or CLI executable a shell command invokes. Missing workspace venv wrappers warn and allow.
- The one shell act, judged where the gate's matcher holds the shell tool and the harness's registry row names a subagent key (Claude Code; Codex names one, but its matcher holds no shell tool): a command whose text, quotes and backslashes removed, holds `verdict.py` or `-m verdict` and `--verdict` is refused for every session but the dispatched `dd-code-reviewer`, with the `Agent action:` to dispatch the reviewer. A read-only mention is refused too; a glob, brace or parameter expansion of the name is not caught; a harness with no subagent key judges nothing.

## Fix contract

- Every BLOCK contains exactly one fix line, in one of three forms: `fix: <command>`, `fix: Agent action: <one act>` for an act an agent performs that no single command does, or `fix: Operator action: <one act>` only for an act the law reserves to the operator (an ADR acceptance, a secret, a `.dadaiaignore` or PROTECTED edit, a named ruling, an act outside agent reach).
- CLI fixes are rendered by the shared command-line builder through the kernel's one spelling, with real values and no placeholder or command chain; a word the host shell cannot spell turns the line into an `Agent action:` naming that word ([[cross-platform-portability]]).
- Root slop points to the agent's dated scratch directory; law and projection paths point to `public install`; the operator's files (`.dadaiaignore`, the privacy denylist) and `[protected]` globs to the command creating the draft directory `.dadaia/tmp`; a session record to the `context bind` of the bound context, or `context list` when unbound; other state files to the `Agent action:` to use their owning verb or script; an out-of-scope repository points to the owning context bind, or to the refused bind's fix when that bind would be refused ([[context-management]]); merge-only repository writes point to the canonical worktree list.

## Push chokepoint

- The installed pre-push hook invokes `dadaia ci push-gate-check` through the first workspace venv `dadaia` found walking up from the repo root's parent, never the repo's own `.venv`, refusing with the reinstall act when none is found, and reads git's ref lines before network I/O. It is the one git hook the library installs: a local commit, merge or branch move made with raw git meets no gate, and its work is judged at the push or at `worktree merge`.
- First refusal wins: malformed input; branch policy; privacy scan over newly published objects.
- Pushable branches are the principal and integration branches, the live work branch and the `wt-rc`, `wt-main` and backlog-lane branches ([[worktrees]]), each from its same-named local head: a refspec naming another local branch is refused with the `git branch -m` fix, and a non-head ref or a branch outside the gitflow with the outside-the-gitflow refusal, whose `Agent action:` lands the work by `worktree merge` on its tree. Nothing client-side refuses a push or force-push of the principal or integration branch; the rule against rewriting their history is law, and a host's branch protection is the project's own. With several local work branches the gate warns with that refusal's message and its fix as a hint, and judges the higher, kept one as the work branch; any other failure to read the work branch — a refusal, git that cannot read the repo, an unreadable path — blocks with `[pre-push] BLOCKED: <its message>` and its own fix. Git that cannot run is refused before that, at the repo-root read, with the owner's `git could not run in <repo>: …` and `fix: Operator action: make git runnable here`.
- The privacy scan combines the operator denylist of the scanned repository's workspace (never the cwd's), less every term the scanned repo's own name equals or contains ([[bug-ledger]]), with the packaged structural baseline, checks paths and text after control-character normalization, scans tags, and never prints an unmasked secret. A baseline pattern may name file paths whose content it skips, never their path: the IPv4 pattern skips generated lock files, whose four-part versions read as addresses.
- Already-published bytes can be amnestied only at the same path with a resolvable base. An unreadable range or git-object failure refuses rather than claiming coverage.
- A denylist refusal's fix is one `Agent action:` to remove the listed term or path from the named unpublished commits, rewording or splitting them by hand; a tag or detached HEAD gets the `Agent action:` to push a branch, and a branch not checked out its `git switch` first. The gate offers no history rewrite; origin's history is never rewritten.
- `push-gate-check --onto <base>` is the merge gate's form ([[worktrees]]): the same content half — the privacy scan over `<base>..HEAD` — with no branch policy, on a branch of any name, its refusal tagged `[merge]`.
- Security review is the reviewer's security lens on the head each merge into the integration or principal branch lands, through a PR when the host has one ([[release-lifecycle]]); consumer repositories receive no library CI workflow.

## Dependencies

[[context-management]], [[workspace-doctor]], [[worktrees]], [[agentic-entities]], [[public-asset-distribution]], [[ARCHITECTURE]].
