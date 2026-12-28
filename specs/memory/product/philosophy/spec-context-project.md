---
slug: spec-context-project
title: spec-context-project
tldr: One canonical specs tree owned by one main repository, optionally spanning associated repos, bound per session and safe for visible concurrent work.
summary: The central unit of dadaia-workspace — one main repository is the sole source of specs, bind, memory, releases and backlog, and associated repositories extend it without a second specs tree.
tags: [spec-context, sdd, lifecycle, concurrency]
sources:
  - dadaia_workspace/features/spec_context/**
  - dadaia_workspace/core/invocation.py
  - dadaia_workspace/core/models/spec_context.py
  - dadaia_workspace/cli/commands/context.py
---

## The unit

- A Spec Context Project is one canonical `specs/` tree owned by one main repository — the unit for memory, backlog, bugs, releases, reports and handoffs.
- A product spanning several repositories is still one project. `dadaia context repo add` and `repo remove` change only the registry, and a removed repository's checkout stays on disk; `context alive` clones the whole set, and `context dead` refuses a dirty checkout, else pushes the commits and holds each checkout in `.dadaia/reaped/`.
- Specs, bind, memory, releases and backlog resolve only from the main repository, never from an associated repository's own `specs/`.
- The main repository holds production source and `specs/`; an associated one holds production source only. That is law, not a check: nothing refuses a `specs/` tree in an associated repository.
- `dadaia context create --main-repo <url>` makes a project ALIVE: its repositories cloned, the pre-push hook installed in each, no session bound ([[context-management]]).
- `dadaia specs init --context <ctx>` gives the main repository its canonical `specs/`; with no local work branch it cuts one and commits only the scaffold on it ([[specs-migration]]).
- The first pass fills the project's memory in the `wt-backlog-first-pass` lane, and `dadaia context baseline <ctx>` publishes the main repository, append-only.
- The project declares its gitflow — principal, integration and work-branch prefix — in the `gitflow:` block of its `specs/constitution.md`. The worktree verbs read the main repository's block for every repository of the context; the pre-push gate reads committed data, and an associated repository that commits no constitution follows its main one ([[sdd-gate-v3]], [[worktrees]]).
- A dadaia specs tree is a `specs/` whose `constitution.md` carries `specs_pattern_version` 6 or above; any other is foreign. `specs init` replaces a foreign tree only with `--replace-foreign`, after moving it to `specs-bkp/` in the main repository, or to `specs-bkp/<UTC timestamp>/` when a backup exists.
- `dadaia context bind <ctx>` is the only binder: it writes only the caller's own session record, and it refuses a DEAD context. A session without a harness-native id exports `DADAIA_SESSION_ID` before it binds, or carries the binding in `DADAIA_CONTEXT`.
- A bind's scope is the context's main and associated repositories. A file-tool write into another context's repository is refused with the bind that would allow it, or with that bind's own fix when it would be refused; a session bound by `DADAIA_CONTEXT` alone is told to relaunch, and an unbound session with an id owns no repository ([[context-management]]).
- A write inside a worktree git linked from a repository of this workspace is in scope whatever the bind ([[sdd-gate-v3]]).
- A session receives its context's memory once, and again after a later bind or a compaction ([[context-management]]).
- A context carries no phase and no mode, and the write gate reads none; concurrent sessions never block each other, and overlap surfaces through git.

## Runtime state

`.dadaia/states/spec_contexts.json`, `.dadaia/sessions/<session-id>.json`, `repos/<slug>/specs/`; runtime state stays at the workspace root, and a repo-local `.dadaia/` is always invalid.

## Dependencies

[[context-management]], [[sdd-gate-v3]], [[worktrees]], [[ARCHITECTURE]].
