---
slug: workspace-doctor
title: workspace-doctor
tldr: dadaia doctor checks the workspace, one specs tree and its ledgers, prints each finding with its fix and exits 1 on an error; --fix repairs.
summary: dadaia doctor runs three sections (workspace, specs, ledgers), prints one line per finding with its fix and exits 1 on any error-class finding; --fix re-creates missing core files, takes expired entries, holds slop for 7 days and repairs what it safely can in the specs tree.
tags: [workspace, doctor, health, repair, zones, specs, ledgers, compliance, privacy]
sources:
  - dadaia_workspace/cli/commands/doctor.py
  - dadaia_workspace/core/doctor_rules.py
  - dadaia_workspace/core/workspace_layout.py
  - dadaia_workspace/features/specs/**
  - dadaia_workspace/public/data/fixed/**
  - dadaia_workspace/public/schemas/memory/**
  - dadaia_workspace/features/spec_context/doctor.py
  - dadaia_workspace/features/spec_context/sweep.py
  - dadaia_workspace/infrastructure/ledger_scripts.py
  - dadaia_workspace/features/reconcile/**
  - dadaia_workspace/cli/commands/reconcile.py
---

## The command

- `dadaia doctor` is the one instance validator; `dadaia public doctor` compares only the library with its projections ([[public-asset-distribution]]).
- Three sections run in fixed order: `workspace` (the root, the `.dadaia/` zones, the projections, the ALIVE repos, their git hooks and worktrees), `specs` (the rules over one `specs/` tree), `ledgers` (ADRs, bugs, backlog, releases, audit findings).
- A finding prints as one line, `<CODE> <verdict> <message>`. An entry of the walk is `slop`, `expired`, `missing` or `reaped`, a stale projection is `drift`, anything else is `error`, `warning` or `info`; canonical entries and those `.dadaiaignore` names are not printed.
- Any error-class finding in any section exits 1 (`slop`, `expired`, `missing`, `drift` and `error`).
- An error-class finding prints its fix under it, with real values: a command, an `Agent action:` or an `Operator action:`. The one exception is an invalid `.dadaiaignore` line, which only says that the operator edits it.
- A file the doctor judges that is not UTF-8 is one `SPEC-DOC-002` error per path, or, in a ledger a script checks, that script's `LEDGER-<NAME>-SCHEMA`; the fix re-encodes the named line in place, or reinstalls when the file is a shipped one. A constitution that is not UTF-8 makes its tree malformed: the tree is not judged and `ONBOARDING` carries the re-encode fix.
- `--json` emits `{"specs_dir", "sections", "fixed"}`; `--quiet` prints only what `--fix` did and exits 0 whatever it finds, unless its target does not resolve; `--redact` masks every foreign context name and repo slug, and prints workspace paths relative to the root ([[context-management]]).

## The tree it reads

- The `specs` and `ledgers` tree comes from `--context <name>` or `--specs-dir <path>`, never both, else from the bound context, else from the context whose repo holds the current directory. With none, those two sections are empty and `workspace` still runs.
- That context also limits the nested-`.dadaia/`, hook and worktree checks to its repos, `--fix` included; a `--specs-dir` run covers every ALIVE context's. The `INV-*` and `CTX-URL-1` checks, and the hold of a DEAD context's repo, always cover every context.
- An unregistered `--context` exits 1 with `context list` as its fix; a bind to an unregistered context counts as no bind.
- A tree that is not at the canonical version, named by context or by `--specs-dir`, gets empty `specs` and `ledgers` sections, `--fix` writes nothing in it, and `ONBOARDING` names its step, in place of the context's for a `--specs-dir` one, with or without a workspace; it never changes the exit code.
- A `--specs-dir` that holds no tree is one `SPECS-ABSENT` error: the fix is `specs init` for an absent path, and moving it aside for a file. A symlinked one is refused, exit 1.
- With no workspace around (CI over a checkout), `--specs-dir` still runs the two tree sections; any other run there exits 1 ([[workspace-init]]).
- `--public-dir` names the library tree whose scoped law files and fixed sections the `specs` rules compare with; the default is `dadaia_workspace/public/` beside the `specs/` tree, else the installed package's.

## The `workspace` section

- The walk covers the root, the first level of `.dadaia/`, `repos/` and `worktrees/`, the zones with a closed canon or a TTL, and every ALIVE repo, main and associated. It never enters `mcps/`, `references/` or `.venv/`, never expires `reports/`, and never follows a symlink.
- An entry of the walk has the code `WS-<zone>-<verdict>`. At each judged level a name outside the canon is `slop` unless `.dadaiaignore` names it; the write gate gives the same answer ([[sdd-gate-v3]]). `repos/` admits the repos of every registered context, `worktrees/` those of the ALIVE ones, and `dist/` the two export files and one folder per registered repo ([[context-portability]]).
- An unreadable context registry (absent, unparseable or not one `{"contexts": [...]}` object) is `REG-SCHEMA`, an error whose fix is the operator's. No name under `repos/` or `worktrees/` is then judged, and `ONBOARDING` is withheld ([[context-management]]).
- In a repo tree only a `.dadaia/` folder, at any depth, is a finding (`WS-repos-slop`); `.git`, `.venv` and `node_modules` are not entered, and source is never judged.
- `.dadaiaignore`, at the root, is the operator's list of legitimate paths, which the gate protects: one root-relative pattern per line, `*` within one segment, a trailing `/` for a directory. A line with `!`, `**`, an absolute path or `..` is reported as slop and never fixed.
- The lines after a `[protected]` header are repo-relative globs: the gate refuses a file-tool write to a match in a repo or in a worktree git linked from it, and a planted `.git` file does not move where the globs start; with no such worktree above the path, they match at every depth ([[sdd-gate-v3]]).
- A missing `.dadaiaignore`, `prompt.md`, provisioned zone or harness profile is one `missing` finding. `--fix` re-creates it and never rewrites a present one, a dangling link included: `.dadaiaignore` from the legacy `states/instance_exceptions.txt` when there is one, the profile from the projection directories present ([[workspace-init]]).
- A root `.env` or `.git` is slop that `--fix` never moves; its fix is the operator's act to move it out of the workspace.
- An unreadable `.dadaia/sessions/` record is `WS-sessions-slop`, held by `--fix` like any slop ([[context-management]]).
- `INV-4`: an ALIVE context's repo is not on disk. `INV-5`: a DEAD context's repo still is. `CTX-URL-1`: an ALIVE context has no repo URL. `INV-6`: two contexts own one repo slug. All four are errors, and `--fix` repairs only `INV-5`.
- `VENV-1`: the workspace venv or its `dadaia` entry point is missing or not executable; an error `--fix` never repairs.
- `HOOKS-DRIFT-1`: an ALIVE repo's `pre-push` hook, where git runs hooks, is absent, unreadable or not the shipped one, or a shipped `reference-transaction` hook is still installed. A folder that is not a git checkout is never a finding.
- The fix of `HOOKS-DRIFT-1` is `ci install-hook --force`, which first sets the operator's own `pre-push` aside as `pre-push.disabled` (one copy, the newest), then installs the shipped one ([[context-management]]).
- `PROJECTION`: the instance differs from the shipped set, by `public doctor`'s own verdict; one error naming every blocking line.
- `ONBOARDING` (`info`): the next onboarding step of the scoped context, else of the only ALIVE one, with its fix; with no context it is the step that creates one. It never changes the exit code, and an onboarded context prints none ([[workspace-init]]).
- `SPECS-BEHIND` (`warning`): one line per ALIVE context whose `specs/` is not current, whichever context is named or bound. The tree is absent, foreign, malformed, a file or at an older stamp, or it is at the canonical stamp with a repair or migration step pending; a law file the project edited does not count.
- Its fix is `<cli> specs init --context <ctx>`, with `--replace-foreign` for a foreign tree; a malformed tree, a file, a tree that cannot be read or one `specs upgrade` refuses (a link it would write through, the two-tier `ARCHITECTURE.md`) carries its own act instead ([[specs-migration]]). It never changes the exit code, `--expired-only` leaves it out, and a context whose repo is not on disk is `INV-4`'s alone.
- `WORKTREE`: one line per worktree of the context's repos with its state, age, commits ahead and dirtiness. It is a `warning` past a day, for an `orphan`, `foreign` or `unregistered` tree, or when the list cannot be read, else `info`; never an error, never touched by `--fix`. A `ready` one carries its merge command. The bound session's start shows the same lines ([[worktrees]]).
- `SKILL-MD-LENGTH` (`warning`): a projected `SKILL.md` over the soft limit of 333 lines; it is split at its library source, never in the workspace.

## The `specs` section

| Code | Verdict | Finding | `--fix` |
|---|---|---|---|
| `TREE-3` | error | `ARCHITECTURE.md`, `QUALITY.md` or `product/index.md` is missing | seeds it |
| `TREE-4` | warning | a required area folder is missing | creates it with its `AGENTS.md` |
| `TREE-5` | warning | a law file (`AGENTS.md`) is missing or not the shipped one | writes or refreshes it, never an edited one |
| `TREE-8` | error | a path outside the specs canon | never |
| `TREE-9` | error | a link below `specs/` that leads to no file: a linked directory, a dangling link, a loop | no |
| `SPEC-DOC-002` | error | a memory file has no heading or does not parse | no |
| `SPEC-DOC-004` | error | the live candidate's `SPEC.md` or `PLAN.md` has no canonical `**Status:**`; a `warning` when it is not `Approved` past `DEFINITION` | no |
| `SPEC-DOC-026` | error | two release folders, archive included, share an id | no |
| `SPEC-DOC-030` | warning | an audit folder is not named `<YYYYMMDD>-<slug>` | no |
| `SPEC-DOC-034` | warning | `backlog/` or `bugs/` has no `_archive/` | creates it |
| `SPEC-DOC-046` | warning | a release folder holds `RELEASE.json` and no `_RELEASE.json` | renames it |
| `MEM-PLACEHOLDER-1` | error | an atom's frontmatter still holds a template token | no |
| `LINT-1` | error | an atom breaks the memory format | no |
| `MEM-DRIFT-2` | warning | an atom cites a command or path that does not exist and git does not ignore | no |
| `FIXED-1`, `FIXED-2` | error | a fixed section is missing or differs from the library's, or `ARCHITECTURE.md` holds an `adr-list` block | restores the section, drops the block |
| `GITFLOW-1` | warning | in a git repo, the committed constitution's `gitflow:` block is absent or malformed | no |

- `TREE-5` recognises every version the library shipped and refreshes it without loss; an edited law file is only reported, with a `git diff` against the shipped one as its fix. A symlinked one is never written.
- While `TREE-9` stands, `--fix` repairs nothing in that tree and the ledger scripts write nothing in it ([[bug-ledger]]). Its fix puts a copy of the target in the link's place, or only removes the link when no copy can be made: a dangling link, a loop, a target that holds the link.
- `LINT-1` checks the frontmatter schema, that each `sources` glob matches a file, forbidden and duplicate headings, wikilinks, and history lines (a date, a release, candidate, task or FR id, a history phrase); a version is a release id only when a release folder carries it.
- `MEM-DRIFT-2` judges a backticked `dadaia` verb, and a path under a folder at the repo's root; a path with a placeholder is not judged, and a test id is judged by its file. A path git ignores (build output, say) is not judged, clean checkout or built.
- `LINT-1` and `MEM-DRIFT-2` read what the author wrote; the text of a fixed section is judged by `FIXED-1` and `FIXED-2` alone. The three fixed sections are `slop-law` (constitution), `slop-code` (`ARCHITECTURE.md`) and `slop-tests` (`QUALITY.md`).
- Whether a candidate has its SPEC, the SPEC's origin and the PLAN's jobs table are `release.py check`'s findings, printed in `ledgers` ([[release-lifecycle]]).

## The `ledgers` section

- `LEDGER-ADR-SCHEMA`: an ADR record breaks its schema, the ids are not 0001 to N in file order, or a record without a ruling supersedes or amends an accepted one. The schema asks an accepted record for the operator's ruling, and every record from 0247 on for two or more options.
- The fix of an ADR finding is to revert the commit that wrote the line, or to delete a line not yet committed, then redo it as an ADR commit.
- The bug, backlog, release and audit ledgers are each checked by their own script (`bugs.py`, `backlog.py`, `release.py`, `audit.py`); its errors and warnings print as `LEDGER-<NAME>-SCHEMA` with the script's fix, and its `info` rows do not print. A script that cannot run is itself an error.
- The doctor repairs no ledger ([[audits-canon]], [[bug-ledger]]).

## The reaper

- `--fix` works in this order: re-create missing core files, take what expired, hold slop, hold a DEAD context's leftover repo, repair the specs tree. It then checks again and reports what remains.
- Slop is moved, never deleted, to `.dadaia/reaped/<YYYYMMDD>/<workspace-relative-path>`, where it stays 7 days from the move; a second entry with the same path gets its own `-N` name.
- Deletion happens only at an expiry: an entry of `tmp/` or a session record silent for a day, and a hold after its 7 days. An expired `handoff/` entry, a day old, is held instead, since it may be unseen work.
- An expired entry goes whole: a file, `tmp/<agent>/<YYYYMMDD>`, `handoff/<context>/<file>` or a day's hold. A folder above goes with them only when everything in it expired and no linked git worktree sits below it. A live entry is not reported, except a hold, which shows its days left.
- `--expired-only` narrows both sides: only expired entries are reported, and `--fix` only re-creates missing core files and takes what expired, with no slop move, no repo walk and no specs repair. A session start runs `dadaia doctor --fix --expired-only --quiet`; no tool call runs the reaper.
- With an unreadable registry the full `--fix` leaves the workspace alone and repairs only the specs tree; the `--expired-only` lane still runs.
- A linked git worktree, anything inside it and any folder holding one is never moved or deleted; an expired one shows as a `foreign` `WORKTREE` line.
- A step that cannot be done is one `skipped` line with its reason, and the run goes on; a path outside the workspace is always skipped. A read-only entry is made writable and taken; one another account owns is skipped, naming that owner and the operator's act to remove it.
- Never touched: the operator zones, `.venv/`, repo source, the contents of `agentic/` and `hooks/` (`PROJECTION` judges them), a zone's `AGENTS.md`, what `.dadaiaignore` names, and anything below the first level of `repos/` and `worktrees/` but a nested `.dadaia/` in a repo.
- `--fix` never writes an approval, a completion, evidence or a disposition.

## `dadaia reconcile`

- `dadaia reconcile --expect-version <version>` brings the workspace to an installed package version. It refuses, exit 1, before any projection when `.dadaia/` or `.dadaia/agentic/` is not owned by or writable for the current user, naming the path and its repair; Windows skips this check.
- It migrates the context registry and reinstalls the projections, then requires a clean `public doctor` and no broken context invariant; a failure restores the registry.
- Each failure carries one fix: install the exact version on a version mismatch, resolve the error and rerun before the projections started, or reinstall the earlier version and run `public install` after.

## Dependencies

[[context-management]], [[context-portability]], [[sdd-gate-v3]], [[workspace-init]], [[public-asset-distribution]], [[release-lifecycle]], [[audits-canon]], [[bug-ledger]], [[worktrees]], [[specs-migration]].
