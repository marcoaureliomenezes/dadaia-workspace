---
slug: context-management
title: context-management
tldr: ALIVE/DEAD registry of a main repo plus associated repos; create clones, hooks and ALIVEs; only context bind binds, by env session id, naming the scope.
summary: Spec Context Projects and their repos through one registry and the context verbs — create, alive, dead, the append-only publish of the main repo (baseline), delete, the repo set; one resolution of root, session, context and scope; the bind and the memory a bound session receives; redacted output.
tags: [context, lifecycle, session, privacy]
sources:
  - dadaia_workspace/hooks/ctx_inject.py
  - dadaia_workspace/hooks/_common.py
  - dadaia_workspace/hooks/sdd_post_gate.py
  - dadaia_workspace/core/invocation.py
  - dadaia_workspace/core/context_registry.py
  - dadaia_workspace/core/session_store.py
  - dadaia_workspace/features/spec_context/injection_policy.py
  - dadaia_workspace/features/spec_context/service.py
  - dadaia_workspace/infrastructure/git_subprocess.py
  - dadaia_workspace/infrastructure/json_context_store.py
  - dadaia_workspace/cli/commands/context.py
  - dadaia_workspace/cli/redact.py
---

## Registry

- `.dadaia/states/spec_contexts.json` holds per context its name, state, main repo slug and URL, ordered associated repos (slug and URL) and lifecycle timestamps, never a branch. One store is its only writer.
- A schema 2 or 3 registry reads alike and every write stamps 3. A schema 1 file is refused with `dadaia migrate --yes` ([[specs-migration]]), a newer one with an upgrade of dadaia-workspace, and a row missing `name`, `state`, `repo_slug`, `repo_url` or `created_at` with an `Operator action:` to add the key.
- `ALIVE` and `alive` read alike everywhere.
- An absent registry, an unparseable one or any shape but one `{"contexts": [...]}` object is unreadable, never empty: `context list`, `show` and `create` print the refusal and its fix, SessionStart and `doctor` the `REG-SCHEMA` finding, none proposes to create a context, and the layout check admits every repo name ([[workspace-doctor]]).
- The main repo is where `specs/` lives and the only specs, bind, memory, release and backlog target; associated repos are working checkouts.
- A repo slug belongs to one context: `create`, `repo add` and `init --from` refuse a slug another context owns; `INV-6` reports one already on disk ([[workspace-doctor]]).
- One slug rule serves the context name and every repo slug: a URL's last path segment minus `.git`, every character outside `[A-Za-z0-9_-]` replaced by `-` (`my.repo.git` -> `my-repo`); the name defaults to the main repo's slug.
- Every context refusal is one error with its own `fix:` line, printed once; a git failure prints git's own text, with a fix line only where git's output or the verb names one.
- Moving the context set between workspaces is [[context-portability]].

## Create

- `dadaia context create [<name>] --main-repo <url> [--associated-repo <url>]...` is onboarding level 2 in one step: clone every repo into `repos/<slug>/`, install the git hook in each, register the context ALIVE and print the next step; it binds no session ([[workspace-init]]).
- The record is validated before any clone: a name or slug outside `[A-Za-z0-9_-]`, and an `--associated-repo` given twice or naming the main repo, are refused.
- A `repos/<slug>` already holding a checkout whose `origin` is that URL is adopted without cloning, any other occupant exits 1 and registers nothing.
- Any failure removes every directory the call created and writes no record, so the corrected command re-runs with the same slug.
- `create` writes nothing inside a repo but the hook: the working tree stays clean and HEAD equals the remote's.
- After a failed clone or a taken name the fix repeats the whole invocation, every `--associated-repo` kept, and names what to replace; a slug another context owns names that owner.
- A clone succeeds past Windows' path limit.

## Git hooks

- `create`, `alive`, a re-init upgrade ([[workspace-init]]) and `dadaia ci install-hook [--repo <path>] [--force]` install the `pre-push` hook ([[sdd-gate-v3]]) where git runs the repo's hooks: written when absent, refreshed when it is an earlier version the library shipped.
- An operator's own `pre-push` is left alone and `HOOKS-DRIFT-1` names it ([[workspace-doctor]]). `--force` sets it aside as `pre-push.disabled`, or as `pre-push.unreadable` when it cannot be read, replacing an earlier copy, then installs the shipped hook.
- A `reference-transaction` hook the library shipped is set aside as `reference-transaction.disabled`, which git never runs; an operator's own is never touched.

## Alive and dead

- `dadaia context alive <name>` clones every missing repo of the set and installs the hook in each; a failed clone names `git ls-remote <url>` as its fix. It writes no specs, commits nothing and is idempotent on an ALIVE context.
- A DEAD context becomes ALIVE once the main repo checks out the highest work branch origin holds ([[worktrees]]), else the integration branch of its gitflow; a failed checkout leaves it DEAD with one `Agent action:` to run the checkout, resolve what it prints and rerun `context alive`.
- `dadaia context dead <name>` never commits. It checks every repo of the set first, and one refusal leaves all of them untouched.
- `dead` refuses a dirty checkout (a changed, staged or untracked path) with an `Agent action:` to move each named path into a worktree, and unpushed commits on a HEAD off the work branch with the `git switch` to it (`checkout -b` when there is no local one).
- `dead` refuses a repo holding an open `wt/*` worktree, whose fix is that tree's `merge` or `clean` ([[worktrees]]); a paused tree does not hold it. Another linked worktree is refused with `git worktree remove`, or, when another repo's tree sits inside the folder, an `Agent action:` to move it.
- `dead` refuses a local branch whose commits neither origin nor HEAD holds, with the push that archives it as tag `archive/<branch>/<sha7>`, and a stash entry, with an `Operator action:` to pop or drop it.
- `dead` then pushes each repo's commits through its pre-push hook and, once every repo is pushed, holds each in `.dadaia/reaped/`. A refused push removes nothing and prints git's full output; a refused hold exits 1 with an `Agent action:` to free the path and rerun, and the context stays ALIVE.
- `alive` and `dead` fill an empty repo URL from its checkout's `origin`. `dead` refuses a repo still without one, or whose commits have no remote, since nothing could clone it back; `alive` refuses a missing repo without one, and adopts a checkout placed at `repos/<slug>`.
- `dadaia context delete <name>` removes a DEAD context; an ALIVE one is refused with `context dead <name>`, one whose repos hold a pause bundle with that tree's `worktree resume` line, so paused work is never orphaned, and one whose worktree rows cannot be read with their owner's fix.

## Baseline

- `dadaia context baseline <name> [--message <text>]` is onboarding level 3c, the project publication ([[workspace-init]]): invoking it is consent, and it publishes the main repo only; an associated repo publishes by plain `git push` under the pre-push gate.
- Before any write it refuses, one fix line each: no checkout (`context alive <name>`), no git identity, no committable `specs/constitution.md` (`specs init --context <name>`), a secret in an untracked onboarding file (the publish again, once removed).
- It is append-only. It commits the onboarding paths (`specs/`, `specs-bkp/`, root `AGENTS.md`) apart from every existing branch, brings that commit to the work branch of the committed gitflow, merges what origin already holds and pushes once, atomically. Unrelated histories merge only when every root holds onboarding paths alone.
- The same push creates each integration or principal branch origin lacks, at the onboarding commit on an empty origin, else at origin's principal. A local branch of that name moves there, even when another worktree has it checked out.
- Nothing is ever force-checked-out, reset, rebased, force-pushed or deleted, and origin's own integration and principal branches are never advanced.
- Work outside the onboarding paths is never committed, and git refuses a switch or merge it collides with.
- An origin with no principal branch is refused with `specs init --context <name> --principal <head>` when it holds one candidate, else an `Agent action:` to choose one. That refusal, like a merge or push failure, names the onboarding commit HEAD holds.
- It prints the work branch it published, or `already published — nothing to do` (exit 0, nothing pushed) when origin holds the integration and principal branches and every commit of HEAD.

## The repo set

- `dadaia context repo add <ctx> <slug> [--url <url>]` and `dadaia context repo remove <ctx> <slug>` write the registry only, cloning and deleting nothing; `dadaia context show <ctx> --json` prints the repo set.
- Re-adding the same slug and URL, or the context's own main repo, is a no-op. The same slug with another URL is refused with the `repo remove` to run first, and a slug with neither a URL nor a `repos/<slug>` checkout is refused.
- `context show` of an unknown name exits 1 with `fix: <cli> context list`; `context list` with no context prints `No contexts found.` and the next step ([[workspace-init]]).

## Resolution

- One resolution answers workspace root, session, context, repo, specs tree and bind for the CLI and the hooks; the ALIVE contexts' specs trees cost one registry read, however many there are.
- The context is, in order, the one the caller names (`--context`, or the owner of the write target), the session's bind, the owner of the repo containing the cwd. With none, a verb that needs a specs tree refuses instead of guessing; it also refuses a `--specs-dir` that is a symlink.
- The workspace root is that of an explicit target path, else the workspace owning the running CLI's venv, so a fix line runs from any cwd, else the nearest one above the cwd.
- A root listed in `DADAIA_FENCED_ROOTS` is never one a process acts on, though the gate still protects it ([[sdd-gate-v3]]); a ledger script may still read the registry of the workspace holding its repo's main checkout ([[bug-ledger]]).
- A path under `repos/<r>/` or `worktrees/<r>/` belongs to repo `<r>`, in zone `worktree` for `worktrees/<r>/**`, `audit` for `repos/<r>/specs/audits/**`, else `repo`; any other path, or a slug outside the name grammar, is `root`.
- A path's owner is the context whose main or associated repo it is in; through it the pre-push gate reads the main repo's gitflow for an associated repo that commits none ([[sdd-gate-v3]]).
- A context's specs tree is `repos/<main-slug>/specs` whether or not it exists; a context without one has its `specs` onboarding step pending, never redirected to another tree.

## Session

- The session id is `DADAIA_SESSION_ID`, else the harness's own variable (`CLAUDE_CODE_SESSION_ID`, `CODEX_SESSION_ID`, `CODEX_THREAD_ID`), else, in a hook of a harness that has such a variable, the payload's `session_id`; so a Codex hook, whose environment carries none, records the session its commands resolve. A CLI verb, `bind` included, reads the environment alone.
- A session with an id is bound only by its own live record, one without by `DADAIA_CONTEXT`; never by the cwd. The bind is the named context and its scope every repo it owns, main and associated; an unbound session owns no repo.
- A session record is live for one day after its bind or last hook event; ctx-inject and the post-tool hook renew it and create a missing one, so a session a hook governs has a live record.
- The reaper deletes a stale record; an unreadable one is left untouched, reported by [[workspace-doctor]] as slop and held by `--fix`.
- A call whose environment carries a Claude Code or Codex session id with no live record under the root comes from a session no workspace hook governs: `context bind` and every write verb of `verdict.py` and `worktree.py` refuse it, and `dadaia context session-check` exits 1.
- That refusal's fix is `<cli> doctor --fix` when the session's record does not read, else `Operator action: relaunch the session at the workspace root`; the onboarding `bind` step and the gate's out-of-scope refusal give that session the same fix ([[workspace-init]], [[sdd-gate-v3]]).
- A caller controls its own environment and files, so a call without such an id, like an operator terminal carrying only `DADAIA_SESSION_ID`, is not judged.

## Binding and injection

- `dadaia context bind <name>` writes one record, `.dadaia/sessions/<session-id>.json`, acquires nothing and mints no session id; a shell with no session id exits 1 with `fix: Operator action: export DADAIA_SESSION_ID set to a stable id of your choice before opening the session`.
- `bind` refuses a DEAD context with `fix: <cli> context alive <name>`.
- A bound session receives its context header, the onboarding next step while one remains, `specs/constitution.md`, `ARCHITECTURE.md`'s `## Tech Stack` section, the photo page `memory/product/index.md` and its open worktrees.
- An unbound session receives `[no bound context]`, the next step while at most one context is ALIVE or for the context whose bind it lost ([[workspace-init]]), a warning naming a `DADAIA_CONTEXT` export it ignores, and the ALIVE contexts. With the registry unreadable, any session receives the `REG-SCHEMA` line and its fix instead.
- Both also receive the CLI help digest, `.dadaia/agentic/help-digest.md`, which the hook reads and never builds.
- The same hook serves every harness: it answers Codex, Cursor and Copilot in the vendor's own JSON envelope, the others in plain text, and the missing-venv warning travels the same way ([[agentic-entities]]).
- Injection fires once per session, at its start, and again after a later bind, one to the same context included, or a compaction or clear the harness reports to the hook; a resumed session continues, and repeat prompts are silent. On Cursor and Copilot, which run the hook only at session start, a later bind shows at the next start.
- A file-tool write into a repo outside the bind's scope is refused, for a bound session and for an unbound one with an id, and the fix binds the owner; a session with no id, bound by `DADAIA_CONTEXT`, is told to relaunch with the owner's name in it. Nothing rebinds by itself.
- A write inside a worktree git linked from a repo of this workspace is in scope whatever the bind: scope follows the tree a write lands in ([[sdd-gate-v3]]).

## Redaction

- `dadaia context list`, `dadaia context show` and `dadaia doctor` accept `--redact`, masking every foreign context name and repo slug as a placeholder stable within one run, and every term the pre-push scan refuses; the caller's own context stays visible.

## Runtime state

`.dadaia/states/spec_contexts.json`; `.dadaia/sessions/`; the injection markers in `.dadaia/tmp/hooks/`, expired by age; `repos/<slug>/`.

## Dependencies

[[spec-context-project]], [[sdd-gate-v3]], [[workspace-doctor]], [[workspace-init]], [[context-portability]], [[worktrees]], [[agentic-entities]], [[specs-migration]], [[bug-ledger]], [[QUALITY]].
