---
slug: context-portability
title: context-portability
tldr: dadaia export writes one artifact of contexts and harnesses, --hard adding unpushed lane work; init --from registers them DEAD and clones nothing.
summary: Moving a workspace to another directory or machine — export reads the registry and writes one artifact, the hard one adding a secret-scanned bundle of each unpushed lane and wt-rc tree and each paused one; init --from checks the artifact before any write, installs its harnesses, registers its contexts DEAD, lists what it cannot replicate or reach and places the bundles where worktree resume finds them.
tags: [context, export, init, portability, worktrees]
sources:
  - dadaia_workspace/features/export/**
  - dadaia_workspace/cli/commands/export.py
  - dadaia_workspace/cli/commands/init.py
  - dadaia_workspace/public/schemas/export-v1.schema.json
---

## The artifact

- Export and `init --from` are the two halves of one user act, carrying a workspace to another directory or machine, and share one artifact format.
- The JSON of both artifacts follows the one `export-v1` schema: the harness roster and, per context, its name, state, main repo slug and URL, and associated repos (slug and URL). A repo with no remote is recorded with url `null`.
- It carries no branch and no timestamp. The format version is the only one checked; `dadaia_version` is recorded and never compared.
- Beyond that JSON and the hard artifact's bundles nothing travels: pushed work comes back by cloning; reports, handoffs, sessions and the rest of `.dadaia/` stay behind.

## Export

- `dadaia export [--workspace <root>]` reads the registry and changes nothing in it; it writes `.dadaia/dist/spec-contexts.json`, overwritten each run, and prints the path and the context count.
- `dadaia export --hard` writes `.dadaia/dist/workspace-export.tar.gz` instead, moved into place whole: the same JSON plus one `<repo>/<name>.bundle` per carried tree.
- It carries each paused tree's bundle as it sits and, for each open backlog, hotfix, change or `wt-rc` tree ([[worktrees]]), a bundle of the commits origin lacks; a tree origin already holds whole carries nothing. A dirty one refuses the export with a commit-first fix line and stays as it is.
- It never carries a job or task tree, a `wt/*` branch with no tree, or the unpushed commits of a repo's own checkout under `repos/<slug>/`.
- Every bundle is scanned with the pre-push denylist and baseline ([[sdd-gate-v3]]) before the archive is written, a repo's own name allowed in its own bundle; any hit refuses with the masked findings and writes no archive. The scan writes nothing into the repo.
- A git failure in the scan refuses with git's own reason and one fix line for its cause. A damaged pause bundle is an `Operator action:` to rule whether it is restored from a copy or discarded; an agent never deletes paused work.
- A symlinked bundle refuses, and so does a bundle whose repo is not checked out, with `context alive <ctx>`: it cannot be scanned against its repo.
- `.dadaia/dist/` admits only `spec-contexts.json`, `workspace-export.tar.gz` and a folder per registered repo slug, so [[workspace-doctor]]'s `--fix` never moves an artifact or a pause bundle.

## `init DIR --from <artifact>`

- `init DIR --from <artifact>` ([[workspace-init]]) reads the artifact, soft or hard, before writing anything: a missing or unreadable file, anything the `export-v1` schema refuses or an unknown harness name refuses with one fix line.
- A hard artifact's members are checked before any extraction: a repeated or oversized one, a link, an absolute path or a `..` step, and a bundle of a repo no context of the artifact owns each refuse.
- A bundle whose path in `.dadaia/dist/` is already taken refuses with nothing written, since that file may be the only copy.
- `--from` excludes `--repo`, and with it only DIR is required: the harnesses installed are the artifact's, or the one `--harness` names. An artifact naming none, with no `--harness`, refuses with the `init` line that adds one.
- Each context is registered DEAD under the same refusals as `dadaia context create` ([[context-management]]) and printed as `registered (dead)`; a known name, an invalid name or a slug another context owns prints `skipped` with the reason.
- A context holding a repo with no URL and no `repos/<slug>` checkout to adopt prints `not replicated: no remote`; one fix line then says to add a remote to each such repo and export again.
- Each URL of a registered context is probed with `git ls-remote`, under a timeout, with no prompt and on the user's own ssh command in batch mode; an unreachable one is listed, never fatal.
- A hard artifact's bundles are extracted to `.dadaia/dist/<repo>/<name>.bundle`, never overwriting, where `worktree resume` finds them. The run ends with the `context alive <name>` line of each registered context that was ALIVE in the artifact.
- `init --from` serves a fresh and an existing workspace alike, and clones nothing: `context alive` clones, then `worktree resume` brings each bundled tree back.

## Runtime state

`.dadaia/dist/` (the two artifacts and the bundles); `.dadaia/states/harness_profile.json` (read by export, written by `init --from`); `.dadaia/states/spec_contexts.json` (read by export, new DEAD records by `init --from`).

## Dependencies

[[context-management]], [[workspace-init]], [[worktrees]], [[sdd-gate-v3]], [[workspace-doctor]].
