---
slug: specs-migration
title: specs-migration
tldr: specs init establishes canon and gitflow; specs upgrade reaches pattern 14; migrate brings a schema 1 context registry to the store's schema 3.
summary: "The persisted-state upgrade verbs: specs init scaffolds or upgrades a dadaia tree and preserves a foreign tree in specs-bkp; specs upgrade folds what an older tree still holds, stamps pattern 14 and applies the doctor's repair set; migrate updates the context registry atomically."
tags: [migration, upgrade, specs, registry, onboarding]
sources:
  - dadaia_workspace/features/migrate/**
  - dadaia_workspace/cli/commands/migrate.py
  - dadaia_workspace/cli/commands/specs.py
  - dadaia_workspace/core/specs_version.py
---

## Why one atom

- Every verb here brings an older or foreign persisted state up to what this installation reads; the version logic lives in `dadaia_workspace/features/migrate/` and `dadaia_workspace/core/specs_version.py` (pure: the pattern-version canon and the tree classifier), and every constitution read and frontmatter write in `dadaia_workspace/core/gitflow.py`.

## `dadaia specs init`

- `dadaia specs init [--context <ctx>] [--specs-dir <path>] [--name <project>] [--replace-foreign] [--principal <b>] [--integration <b>] [--work-prefix <p>]` is onboarding level 3a: it targets the context's main repo `specs/` (the bound context when `--context` is omitted); with no context resolvable it exits 1 with an `Agent action:` to choose a registered context and run `<cli> specs init --context` with it.
- An absent `specs/` gets the canon scaffold ([[public-asset-distribution]]); a dadaia tree (stamped 6 or above) runs `specs upgrade`, then gains only its missing canon files; a constitution that is not UTF-8, whose frontmatter does not parse, or whose `gitflow:` block does not validate, is malformed and refused, exit 1, nothing written (fix: re-encode the failing line as UTF-8 in place, else repair its YAML); a specs path that exists and is not a directory (a file, FIFO, socket or device) is refused the same way, its fix `Agent action: move <path> aside, it is not a directory`; a symlinked `--specs-dir` is refused, exit 1, with one fix line pointing it at the real directory; anything else is foreign.
- The project gitflow is the `gitflow: {principal: <name>, integration: <name>, work: <prefix>}` block of `specs/constitution.md` frontmatter ([[sdd-gate-v3]]); each flag wins over the tree's own valid block, which wins over detection — principal from the local `origin/HEAD` unless it is unset or the integration branch, else `master` when origin has it, else `main`; integration `develop`; work prefix `feature/`, a work branch cut from `origin/<work>` when origin has it, else the integration branch. The names must be valid branch names, principal and integration must differ, and the work prefix may not nest under a role name; an invalid result exits 1 before any write. The same flags twice is a no-op, an operator's custom names are never reset, and stdout names the gitflow written (`[gitflow] …`).
- One frontmatter merge-writer serves both `specs_pattern_version` and `gitflow`: a written key is replaced in place together with its block value, through the kernel's one key-span function, a new one appended, every other key and the body kept byte for byte.
- A foreign tree is replaced only with consent, `--replace-foreign`; without it the run exits 1, writes nothing and prints `fix: <cli> specs init --context <ctx> --replace-foreign`.
- With consent, `specs/` is renamed to `specs-bkp/` in the same repo — tracked files through `git mv`, every byte kept — then scaffolded; when `specs-bkp/` already exists the second backup lands in `specs-bkp/<UTC timestamp>/`, the one backup location the publish commits.
- It also installs the main repo's scoped law where absent, its `<repo-name>` rendered as the project (`--name`, else the main repo's directory name): the one file `AGENTS.md` at the repo root; an existing or symlinked target is never overwritten or written through.
- In a git repo with no local work branch, `specs init` first cuts that branch (the name the one work-branch rule gives to create) from `origin/<work>`, else the integration branch, local then `origin`, else HEAD, and only then judges and writes the tree; a refused foreign tree cuts nothing. Every written path is printed (`[created]`, `[moved] ... (tracked files staged)`, the upgrade's own lines); on a branch it cut it then commits only the onboarding paths that differ — `specs/`, the `specs-bkp/` move, the repo law — leaving it checked out, printing `[committed] <branch>`; with the branch present it switches, cuts and commits nothing, and a missing directory is no git root. It never pushes: the project publication, `context baseline`, commits what remains and pushes ([[context-management]]).
- [[workspace-doctor]]'s `GITFLOW-1` warns, in a git repo, when the committed constitution's block is absent or malformed — the text the gates read, which then fall back to the default — with one `Agent action:` to run `<cli> specs init --specs-dir <specs>` (no flags), then commit the constitution it writes; performing it clears the finding.

## `dadaia specs upgrade`

- `dadaia specs upgrade [--specs-dir <path>] [--dry-run]` reads the tree's `specs_pattern_version` and stamps only canonical version 14; `CANON_AT` pins the scaffold fingerprint for that stamp, and `--specs-dir` defaults to the bound context.
- An absent, malformed or foreign tree, one stamped below 6 included, is refused with exit 1 and no write, printing the state's one fix: for a foreign tree `<cli> specs init --specs-dir <specs> --replace-foreign`. An `ARCHITECTURE.md` still split into the two-tier `## Part 1 — Principles` form is refused the same way, its `Agent action:` to rewrite the headings and re-run.
- Every run folds `memory/TECHSTACK.md` into a `## Tech Stack` section at the end of `ARCHITECTURE.md`, moves a flat candidate trio into its next `rc-<N>/`, rewrites a Portuguese status token of the live candidate in English, and removes `memory/product/catalog.json` and an empty `releases/_ideas/`; an older tree then receives the current stamp. A refused delete of `TECHSTACK.md` restores `ARCHITECTURE.md`, and a closed candidate is never rewritten.
- The specs doctor's repair set runs last; an error it leaves is printed as `[refused]` with its fix, and the run exits 1. `memory/product/index.md` is left as written, and the record ledgers are never rebuilt: their own scripts validate them.
- Each change prints its action; `--dry-run` plans the same set without writing, and a canonical tree with nothing to repair reports a no-op.
- `dadaia_workspace/core/specs_version.py`'s `state` is the one reader of a tree's state — `absent` (nothing there, a dangling symlink included), `file` (any non-directory), `malformed`, `foreign`, `upgradable` or `canonical`, the path's kind decided once by `core/gitflow.specs_path_kind` — with its one fix, naming the context when the caller knows it, else the tree as `--specs-dir`; onboarding's `specs` step reports it ([[workspace-init]]).

## `dadaia migrate`

- Bare `dadaia migrate [--dry-run] [--yes]` migrates `.dadaia/states/spec_contexts.json` from schema 1 to the context store's one schema version, 3, which the store's writer stamps and `migrate` prints: states `ativo`/`inativo` become `alive`/`dead`, `activated_at` becomes `alive_since`, `is_primary` is dropped, `dead_since` added, `states/primary_context.json` deleted and `.dadaia/sessions/` created.
- It prints the plan and asks for confirmation unless `--yes`. `dadaia reconcile` runs the same migration as one of its steps.
- A registry at schema 2 or 3 is nothing to do for both `dadaia migrate` and reconcile; a non-numeric schema version is refused with an `Operator action:` to set it to 3, and one newer than 3 with an `Agent action:` to upgrade dadaia-workspace.
- The context store refuses a schema 1 registry with `dadaia migrate --yes` as the fix and reads schema 2 and 3 alike ([[context-management]]).

## Dependencies

[[context-management]], [[workspace-doctor]], [[spec-context-project]].
