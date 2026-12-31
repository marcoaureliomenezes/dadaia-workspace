---
slug: specs-migration
title: specs-migration
tldr: specs init establishes canon and gitflow in one commit; specs upgrade reaches pattern 14; migrate brings a schema 1 context registry to the store's schema 3.
summary: "The verbs that bring an older or foreign persisted state up to what this installation reads: specs init scaffolds or upgrades a dadaia tree and preserves a foreign one in specs-bkp; specs upgrade folds what an older tree still holds, stamps pattern 14 and applies the doctor's repair set; migrate rewrites the context registry."
tags: [migration, upgrade, specs, registry, onboarding]
sources:
  - dadaia_workspace/features/migrate/**
  - dadaia_workspace/cli/commands/migrate.py
  - dadaia_workspace/cli/commands/specs.py
  - dadaia_workspace/core/specs_version.py
  - dadaia_workspace/core/gitflow.py
---

## `dadaia specs init`

- `dadaia specs init` brings the `specs/` of `--context <ctx>`'s main repo (default: the bound context), or of `--specs-dir <path>`, to the canon. With no context resolvable it exits 1 with an `Agent action:` to choose a registered one.
- An absent `specs/` gets the canon scaffold ([[public-asset-distribution]]); a dadaia tree (stamped 6 or above) runs `specs upgrade`, then gains only its missing canon files; any other tree is foreign.
- Refused, exit 1, nothing written, each with one fix line: a constitution that is not UTF-8, whose frontmatter does not parse or whose `gitflow:` block is invalid; a specs path that is not a directory; a symlinked `--specs-dir`.
- A foreign tree is replaced only with `--replace-foreign`; without it the run exits 1, writes nothing and prints `fix: <cli> specs init --context <ctx> --replace-foreign`.
- With `--replace-foreign`, `specs/` is renamed to `specs-bkp/` in the same repo, tracked files through `git mv` and every byte kept, then scaffolded; when `specs-bkp/` exists the backup lands in `specs-bkp/<UTC timestamp>/`.
- The project's gitflow is the `gitflow: {principal: <name>, integration: <name>, work: <prefix>}` block of the `specs/constitution.md` frontmatter ([[sdd-gate-v3]]). `--principal`, `--integration` and `--work-prefix` win over the tree's own valid block, which wins over detection, so an operator's names are never reset.
- Detection takes the principal from `origin/HEAD` unless that is unset or `develop`, else `master` when origin has it, else `main`; the integration branch is `develop` and the work prefix `feature/`.
- The three must be valid branch names, principal and integration must differ, and the work prefix may not nest under either; an invalid result exits 1 before any write.
- Writing the gitflow or the pattern stamp replaces that key in the constitution's frontmatter and leaves every other key and the body as they are.
- It installs the main repo's `AGENTS.md` where absent, naming the project by `--name`, else by the repo directory; an existing or symlinked one is never written.
- In a git repo it enters the work branch before any write or move: already checked out, it stays; present, it is switched to; absent, it is cut from the first of `origin/<work>`, the integration branch (local, then `origin`) and HEAD that holds `specs/`, else the first of those that exists, else HEAD. A linked worktree keeps its checked-out branch.
- It then commits what of `specs/`, `specs-bkp/` and the repo's `AGENTS.md` differs from HEAD, uncommitted changes there included (a `specs-bkp/` deleted whole is left out), and prints `[committed] <branch>`; an error the repair left exits 1 after the commit.
- Refused before the switch, exit 1, nothing changed, one fix line: git resolves no identity; the work branch is checked out in another worktree, or holds no `specs/` while HEAD does; the destination's tree is malformed, unconsented foreign or not a directory; git refuses the switch. A commit a repo hook refuses leaves the files written on the work branch; a re-run commits them.
- It never pushes: `context baseline` publishes ([[context-management]]).
- [[workspace-doctor]]'s `GITFLOW-1` means the gates use the default gitflow. Its `Agent action:`, to run `<cli> specs init --specs-dir <specs>`, which commits the constitution, clears an absent block; `specs init` refuses a malformed one until its frontmatter is repaired.

## `dadaia specs upgrade`

- `dadaia specs upgrade [--specs-dir <path>] [--dry-run]` (default: the bound context) brings a tree stamped `specs_pattern_version` 6 or above to version 14, the only stamp it writes.
- An absent, malformed or foreign tree is refused, exit 1, with no write and the state's one fix. So is an `ARCHITECTURE.md` still split under `## Part 1 — Principles`, its `Agent action:` to rewrite the headings and re-run.
- Every run moves the body of `memory/TECHSTACK.md` to the end of `ARCHITECTURE.md`'s `## Tech Stack` section, or under that heading added at the end when there is none. When `TECHSTACK.md` cannot be deleted, `ARCHITECTURE.md` is restored.
- Every run moves candidate documents still flat at a release root into its next `rc-<N>/`, and rewrites in English a Portuguese status token in each release's highest-numbered `rc-<N>/`; an earlier one is never rewritten.
- Every run removes `memory/product/catalog.json`, and `releases/_ideas/` when it holds nothing but its scaffolded `AGENTS.md`.
- The specs doctor's repair set runs last; an error it leaves is printed as `[refused]` with its fix, and the run exits 1. An existing `memory/product/index.md` is left as written, and the record ledgers are never touched.
- Each change prints its action; the no-op line prints only for a current tree with nothing refused.
- `--dry-run` writes nothing, plans the same set and prints the refusals of the tree as it stands, exit 1. It leaves out those of a path a step would move, rewrite or remove: only the real run judges them, so a clean plan can still end in a refusal.
- A symlinked `constitution.md`, `ARCHITECTURE.md` or candidate document the run must rewrite stops it, exit 1, with the one line that replaces the link by a copy of its target.
- A link below `specs/` that leads to no file (a linked directory, a dangling link, a loop) refuses `specs upgrade`, its `--dry-run` and `specs init`, exit 1, before the tree is written; `specs init` has by then entered the work branch. It is the doctor's `TREE-9`, with the same fix ([[workspace-doctor]]).

## `dadaia migrate`

- `dadaia migrate [--dry-run] [--yes]` rewrites a schema 1 `.dadaia/states/spec_contexts.json` as schema 3: states `ativo`/`inativo` become `alive`/`dead`, `activated_at` becomes `alive_since`, `is_primary` is dropped and `dead_since` added. It also deletes `states/primary_context.json` and creates `.dadaia/sessions/`.
- It prints the plan and asks for confirmation unless `--yes`. `dadaia reconcile` runs the same migration as one of its steps.
- A registry at schema 2 or 3 is nothing to do. A non-numeric version is refused with an `Operator action:` to set it to 3, one newer than 3 with an `Agent action:` to upgrade dadaia-workspace.

## Dependencies

[[context-management]], [[workspace-doctor]], [[spec-context-project]], [[public-asset-distribution]], [[sdd-gate-v3]].
