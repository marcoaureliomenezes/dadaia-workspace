---
slug: workspace-init
title: workspace-init
tldr: Level 1 — uvx dadaia-workspace init [DIR] provisions venv, zones, law, harnesses; re-init upgrades; --repo adds level 2; --from replicates an export.
summary: dadaia init fills one plan from flags or prompts, provisions the venv and the workspace tree, seeds its state and installs the public assets; re-running it is the upgrade; one ordered list of onboarding steps, judged from real state, names the next act.
tags: [workspace, init, setup, upgrade, onboarding]
sources:
  - dadaia_workspace/cli/commands/init.py
  - dadaia_workspace/cli/commands/harness.py
  - dadaia_workspace/features/workspace/**
  - dadaia_workspace/infrastructure/python_env.py
  - dadaia_workspace/infrastructure/json_harness_profile_store.py
  - dadaia_workspace/core/models/harness_profile.py
  - dadaia_workspace/core/workspace_resolver.py
---

## Bootstrap

- `uvx dadaia-workspace init [DIR] [--harness <name>] [--repo <url> [--associated-repo <url>]... | --from <artifact>] [--template <id>] [--skip-assets]` creates the workspace; every later command runs through the workspace's own `.dadaia/.venv/bin/dadaia`.
- On a terminal, a missing DIR or harness is asked (a bare name becomes `./<name>`), then the main-repo URL (blank = none) and associated URLs until a blank line. An invocation that names both is never prompted.
- With no terminal, a missing DIR or harness exits 1 with the completed init line as its fix (the first registered harness when none is named); with no DIR that fix is an `Agent action:` to run the line with the directory. A missing `--repo` is never an error.
- `--harness` names one registered harness (`claude`, `codex`, `kimi-code`, `cursor`, `devin`, `copilot`); an existing workspace answers it from its own roster. An unknown name is a usage error, exit 2, with no `fix:` line.
- DIR is created if absent; a relative one resolves against the current directory. A path that is not a directory is refused, its fix the init line on a sibling `<dir>-workspace`. A non-empty directory without `.dadaia/` is refused with its entries named and an `Operator action:` to empty it or name another folder. Both exit 1 before any write.
- The `fix:` line of a refused directory, a missing harness, a newer venv or a failed bootstrap repeats the invocation's `--harness`, `--from`, `--repo` and every `--associated-repo`; it does not repeat `--template` or `--skip-assets`.
- It provisions `.dadaia/.venv`, every `.dadaia/` zone whose creator is init or install, and `.agents/skills`; each harness's own directory comes from its projection. An absent zone is [[workspace-doctor]]'s `WS-<zone>-missing`.
- The venv mirrors the running distribution: editable from a source checkout, else a wheel re-packed from the installed one. `DADAIA_BOOTSTRAP_PACKAGE=<wheel>` installs that local wheel instead.
- The venv's dependencies come from PyPI, so init needs the network; a failed install says so and quotes the installer's last lines. A venv that cannot be created names its likely cause: a base Python without `ensurepip`, or a target mounted `noexec`.
- The tree it lays down and the tables of the projected law files render from one record, so they never disagree ([[public-asset-distribution]]).
- It seeds the context and server registries as empty documents ([[server-registry]]) and, at the root, an empty `prompt.md` and a `.dadaiaignore`, from the legacy `states/instance_exceptions.txt` when there is one, else a comment-only template. An entry already present, a dangling link included, is never rewritten: the root files are the operator's, and the doctor re-creates a missing one at session start ([[workspace-doctor]]).
- A legacy list-form `states/privacy_denylist.json` is converted once to the one object form, the original held in `.dadaia/reaped/`; any other content stays for its reader to refuse ([[sdd-gate-v3]]).
- `states/harness_profile.json` is the harness roster; a re-init with another harness adds it and never removes one.
- Unless `--skip-assets`, init runs the public install, which writes the root `AGENTS.md` and every hook wiring; with `--skip-assets` the output warns that the workspace is ungated until `dadaia public install` runs.
- `--template <id>` saves the agent-model template that install projects ([[agent-orchestration]]). It is ignored with `--skip-assets`, and an unknown id is refused only after the venv, zones and seeds are written.
- A run without `--from` prints at most twelve lines: the workspace and its harnesses, the asset count, the CLI's absolute path, the root-launch note, then the next step. With `--from` it prints a line per context and no next step.
- Outside the workspace init writes only the Kimi Code user config ([[harness-kimi-code]]) and a temporary wheel, deleted after the install. Its public install also deletes an untouched file the library stopped projecting ([[public-asset-distribution]]).
- `dadaia harness add <name>` installs that harness's projection and adds it to the roster; `dadaia harness list` prints the roster.
- `dadaia harness remove <name>` takes the name off the roster, then runs the whole install, which deletes the untouched files recorded for that harness alone ([[public-asset-distribution]]). The harness's folder goes once no file or link is left in it; else one line names what stays.
- Removing the last harness is refused, exit 1, with an `Agent action:` to add the one that stays, then rerun. A name not on the roster exits 0 and changes no roster, so a rerun finishes a removal cut short; an unknown name is a usage error, exit 2.

## From an export

- `init DIR --from <artifact>` checks the artifact before any write, then installs every harness it names, or the one `--harness` names, and registers its contexts DEAD; `--from` with `--repo` is refused. What it restores and prints: [[context-portability]].

## Upgrade

- Re-running `init` on an existing workspace is the upgrade. It compares the venv with the running distribution by version, by installed bytes (a damaged file is another build) and by the python its `dadaia` entrypoint names (a venv copied from another workspace names the original's).
- An older or different venv is reinstalled from the running distribution and reconciled, printing `upgraded A -> B`; one whose build cannot be read gets the same and prints `repaired -> B`. A failed install keeps the old build; a failed reconcile exits 1 with `fix: <cli> reconcile --expect-version B`.
- A venv whose python cannot start is refused, exit 1, with an `Agent action:` to delete the venv and run `uvx dadaia-workspace init <ws>`.
- The same build, bound to its own venv, prints `already at A` and reinstalls nothing in the venv; the run still re-creates a missing zone or seed and re-projects the assets.
- A newer venv is refused before any write, exit 1, with `fix: <cli> init <ws> --harness <h>`, the workspace's own newer CLI. Versions compare by PEP 440, so a pre-release sorts above the release before it.
- An upgrade or a repair writes into a project repo only its hooks: in every ALIVE repo the `pre-push` hook is installed when absent and refreshed when it is an earlier version the library shipped, and a shipped `reference-transaction` hook is set aside as `.disabled`. An operator's own hook is kept ([[context-management]]).
- `dadaia doctor` then lists each ALIVE project the upgrade left behind (`SPECS-BEHIND`, [[workspace-doctor]]); its fix, `<cli> specs init --context <ctx>` unless that verb would refuse the tree, brings the project's `specs/` current and commits it ([[specs-migration]]).

## First project

- `--repo <url>` with repeatable `--associated-repo <url>` runs `context create`: the project is cloned, hooked and ALIVE, never bound ([[context-management]]).
- A re-run naming a context that already holds that main-repo URL reuses it through `context alive`. Any failure exits 1 with the fix line `context create` prints.

## Onboarding status

- Nothing records the onboarding level reached: every read judges real state (files, git, the session registry), with no stamp and no network. A new project in an existing workspace starts at level 2.
- The steps, in order, each with one fix line:
  - `context` (level 2): no ALIVE context. An `Agent action:` to run `<cli> context create` with a name and the main repo's clone URL.
  - `constitution`: `specs/constitution.md` is not UTF-8, or its frontmatter or `gitflow:` block does not parse. An `Agent action:` to re-encode the named line or repair the YAML.
  - `specs` (3a): the main repo's `specs/` is not at the canonical pattern version. `<cli> specs init --context <name>`, with `--replace-foreign` only for a foreign tree ([[specs-migration]]).
  - `bind`: the caller has a session id and that session is unbound. `<cli> context bind <name>`, or, when that bind would be refused, the refusal's own reason and fix ([[context-management]]). It is never shown without a session identity.
  - `first-pass` (3b): `ARCHITECTURE.md`, `QUALITY.md` or `product/index.md` is missing or still the shipped scaffold, `product/index.md` is the old generated catalogue, or `product/` holds no atom. An `Agent action:` to open the lane `<v>/wt-backlog-first-pass` and run the `dd-audit-project` first pass in it, naming the pending files ([[audits-canon]], [[worktrees]]).
  - The generated catalogue is known by its table header, its empty render or the scaffold's placeholder row, never by its title. When it is the only pending file, the reason says so and the act is to rewrite that page in the same lane, in the shape of the scaffold's.
  - `publish` (3c): `origin/<integration>` is absent or `specs/constitution.md` is on no `origin` ref. `<cli> context baseline <name>`.
- One context is judged: the one just created, doctored or bound, else the only ALIVE one. The next step is its first pending step; with several ALIVE contexts and none in focus, no step is named.
- A step whose check or fix is refused (several local work branches, a repo git cannot read, an unreadable path) shows that refusal's reason and fix.
- The text is `Next (<kind> step <id>): <reason>` plus its `fix:` line; the kind is `agent` for an `Agent action:`, `operator` for an `Operator action:`, else `command`. A command holding a word the host shell cannot spell becomes an `Agent action:` naming it ([[cross-platform-portability]]).
- `init`, `context create`, `context list` with no context, [[workspace-doctor]]'s `ONBOARDING` finding (its `--json` adds `step` and `kind`) and the session-start injection print the same step.
- An agent takes a new workspace to a published project by repeating one loop: run `doctor`, execute the `fix:` line.

## Workspace not found

- A CLI that owns a workspace (its venv sits in it) acts on that one from any directory.
- Any other command that needs a workspace and finds none fails with one error: the searched directory, any partial `.dadaia/` it skipped, and an `Agent action:` to run the verb again with `--workspace <root>` when the searched path sits inside a workspace, else to run `uvx dadaia-workspace init` with the workspace's directory.

## Dependencies

[[public-asset-distribution]], [[cross-platform-portability]], [[workspace-doctor]], [[context-management]], [[context-portability]], [[specs-migration]], [[audits-canon]], [[worktrees]], [[sdd-gate-v3]], [[harness-kimi-code]], [[server-registry]], [[agent-orchestration]].
