# Getting started

From a bare machine to a first candidate. Every step names what it creates on disk;
the terms are defined in [concepts](concepts.md) and in the glossary [`CONTEXT.md`](../CONTEXT.md), which defines terms only.

## Install

```bash
uvx dadaia-workspace init <dir> --harness claude --repo <url>
```

Onboarding has three levels — workspace, project, specs — and the first two are this
one line (needs uv; `pip install dadaia-workspace` into any venv gives the same `init`,
under two console-script names, `dadaia` and `dadaia-workspace`). The wheel ships
`dadaia_workspace/` with the full public asset tree; `init` resolves the workspace
venv's dependencies from PyPI, so it needs network access. From then on every command
runs through the workspace's own CLI, `.dadaia/.venv/bin/dadaia`, which `init` prints
by its absolute path.

**Upgrade:** re-run the same `uvx dadaia-workspace init <dir> --harness <name>` line;
it prints `upgraded A -> B`, `repaired -> B` when the venv's build could not be read, or
`already at A` when the workspace is current. A venv whose python cannot start is refused
with a fix that deletes `.dadaia/.venv` and reruns the init line. The upgrade
writes only the git hooks of an ALIVE project repo, never a tracked file:
`.dadaia/.venv/bin/dadaia specs init --context <ctx>` then refreshes each project's specs law.

## Level 1 — the workspace

`uvx dadaia-workspace init <dir> --harness claude|codex|kimi-code|cursor|devin|copilot
[--repo <url>] [--associated-repo <url>]… [--skip-assets]` creates the workspace.
`<dir>` is created if absent, a relative one under the current directory, and refused with
one `fix:` line if it holds a foreign tree; the `fix:` line of a refused directory,
harness or venv bootstrap repeats the invocation's `--repo` and `--associated-repo` flags.
It lays down:

- `.dadaia/.venv`, every `.dadaia/` zone whose creator is init or install, and
  `.agents/skills`; the harness's own directory comes from its projection. The tree is
  a view of `dadaia_workspace/core/workspace_layout.py`.
- `.dadaia/states/spec_contexts.json` and `.dadaia/states/server_registry.json` as
  empty documents, never overwriting existing data, and
  `.dadaia/states/harness_profile.json`, the harness roster; a re-init with another
  harness merges into it, never narrowing it.
- An absent root `.dadaiaignore`, seeded from the legacy
  `states/instance_exceptions.txt` or a comment-only template, and an absent `prompt.md`,
  empty; each is the operator's file from then on.
- Unless `--skip-assets`, the staged and installed public assets — the one writer of
  every hook wiring. With `--skip-assets` the output warns that the workspace is
  ungated until `.dadaia/.venv/bin/dadaia public install` runs.

A re-run of `init` removes no harness, but deletes an untouched file the library stopped
projecting (an edited one stays, with a warning). `.dadaia/.venv/bin/dadaia harness add <name>`
adds a harness later and `.dadaia/.venv/bin/dadaia harness list` reads the roster.
`.dadaia/.venv/bin/dadaia harness remove <name>` takes one out: it deletes the untouched files
recorded for that harness, keeps edited files, your own files and your own keys in
`.claude/settings.json`, leaves the Kimi home alone and refuses the last harness.

To move a workspace, `.dadaia/.venv/bin/dadaia export` writes
`.dadaia/dist/spec-contexts.json` (every context, its repo urls and the harness roster),
and `export --hard` writes `.dadaia/dist/workspace-export.tar.gz`, that JSON plus a
secret-scanned bundle of each open lane and `wt-rc` tree and each paused one; export only
reads the registry. `uvx dadaia-workspace init <dir> --from <artifact>` (never with
`--repo`) installs every harness the artifact names, or the one `--harness` names instead, registers its contexts DEAD, lists a
context with no remote as not replicated, places the bundles in `.dadaia/dist/` and prints
`context alive <ctx>` for each context that was ALIVE; then `worktree resume` restores each
bundled tree.

## Level 2 — the project

A context — a Spec Context Project — is the unit of work: one canonical `specs/` tree
owned by one main repository, optionally spanning associated repositories that live and
die with it. Specs, bind, memory, releases and backlog resolve only from the main repo.
`init --repo <url>` creates the first one; every later one is one step:

```bash
.dadaia/.venv/bin/dadaia context create --main-repo <url> [--associated-repo <url>]
.dadaia/.venv/bin/dadaia context show <ctx> --json   # the repo set
```

`context create` clones (or adopts) every repo, installs the pre-push hook and makes
the context ALIVE — it never binds; on failure nothing is left behind. The name
defaults to the main repo's slug. `bind` writes exactly one record,
`.dadaia/sessions/<session-id>.json` (context, runtime, pid, `bound_at`, `bind_id`, `last_seen_at`), and acquires
nothing; the CLI verbs read the session id from the environment, and the hooks also take the hook payload's id where the harness's registry row names a session variable, and a session without a
harness-native id exports `DADAIA_SESSION_ID` before it binds. The bind's scope
is the context's main repo plus its associated repos; a MUTATING file-tool write into a
repo outside it is refused with the bind that would allow it, unless the write lands in a
worktree git linked from a repo of this workspace, and agents write a repo only inside its
worktrees. After a bind, the ctx-inject hook injects the context header,
`constitution.md`, `ARCHITECTURE.md`'s `## Tech Stack` section, the product photo page
and the open worktrees once.

## Level 3 — the specs

```bash
.dadaia/.venv/bin/dadaia specs init --context <ctx> [--replace-foreign]
```

`specs init` (3a) brings the main repo's `specs/` to the canon: an
absent tree is scaffolded, a dadaia tree is upgraded and its missing files filled, and a
foreign `specs/` is refused until `--replace-foreign`, the consent, moves it to `specs-bkp/`
(`git mv`). In a git repo it first enters the work branch (cut, when absent, from the branch or
commit that holds `specs/`; a linked worktree keeps its own) and, after writing, commits `specs/`,
`specs-bkp/` and the repo's `AGENTS.md` there, your uncommitted changes to them included; it never
pushes. The
`dd-audit-project` first pass (3b) fills memory in the `wt-backlog-first-pass` lane and is done when memory holds real content (`.dadaia/.venv/bin/dadaia doctor --context <ctx>` exit 0), never by a
stamp. `context baseline <ctx>` (3c) publishes the principal, integration and work
branches; a re-run is a no-op.

## Check compliance — `doctor`

```bash
.dadaia/.venv/bin/dadaia doctor --context <ctx> [--json] [--fix] [--redact]
```

`doctor` is the one instance validator, and three sections run in fixed order:
`workspace` (the root, the projections, the `.dadaia/` zones, every ALIVE repo tree —
only the scoped context's when the run is scoped — the installed git hook), `specs` (the rules over one `specs/` tree) and `ledgers` (the
ADR ledger and the own `check` of the bug, backlog, release and audit scripts).

The `specs` and `ledgers` tree resolves from `--context`, `--specs-dir` or the bound
context; with none, those sections are empty and `workspace` still runs. With no
instance around — CI over a checkout — `.dadaia/.venv/bin/dadaia doctor --specs-dir specs`
runs the two tree sections; any other run outside a workspace exits 1 with the one
workspace-not-found error.

Every printed finding is one `<CODE> <verdict> <message>` line, every error-class
finding but an invalid `.dadaiaignore` line, the operator's to edit, carries one fix line (its forms are the root `AGENTS.md` map's *What is enforced*
section), and any error-class finding exits 1. There
is no score: the findings and the exit code are the run. `--json` mirrors it,
`--redact` masks every foreign context name and repo slug, and `--fix` is the reaper —
it moves slop to `.dadaia/reaped/<YYYYMMDD>/` under a 7-day hold; a TTL expiry acts by
zone class, an OUTPUT entry held, an EPHEMERAL one deleted.

## Run the first candidate

A candidate is one closed-scope cycle inside the live release. Nothing drives it: the
documents are the state, the ledger scripts move the records, and the task commits are
the trace.

After `context baseline`, each step writes inside a worktree that then merges into its
parent, all under `worktrees/<repo>/<M.m.p>/`: a `wt-backlog-<slug>` lane for step 1;
the candidate's `rc-<N>/wt-rc`, its integration branch, for steps 2, 3, 4 and 6; a job's
`rc-<N>/job-<n>/wt-main` for a parallel job in step 5. `.dadaia/.venv/bin/dadaia worktree <verb>`
runs every worktree verb: `new`, `merge`, `sync`, `clean`, `hash`, `list`, `pause`, `resume`.

1. **Demand enters the backlog.** An entry is the operator's demand, or the one line a review or an implementation names;
   `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py new <slug> --specs <specs-dir>`
   appends one `active[]` entry born `idea`: a title, three lines, a date and a source, its research in `specs/backlog/research/<slug>.md`.
2. **Birth the release.**
   `python3 .agents/skills/dd-release-implementation/scripts/release.py new <M.m.p> --specs <specs-dir>`
   writes a `SPEC.md` stub in `specs/releases/<M.m.p>/rc-<N>/` and `_RELEASE.json` in
   `DEFINITION` at the release root, all or nothing, refusing a second live release.
3. **Define the candidate.** The picked set; the mandatory grill; then `SPEC.md` (its
   `Replaces` naming the behaviour that leaves) and, when the candidate needs more than one
   job, `PLAN.md` (the `## DAG` graph table and one result list per job) in that `rc-<N>/`,
   as the first commits of the `wt-rc`, cut from the work branch (`<work>M.m.p`; the names
   are the `gitflow:` block of `specs/constitution.md`).
4. **Open implementation.** `release.py phase IMPLEMENTATION --specs <specs-dir>` requires
   `SPEC.md`, and `PLAN.md` when there is one, `**Status:** Approved`, and a PLAN's `## DAG`
   table to be well formed, with a disjoint exact `W:` set on each job that shares a wave;
   it then stamps `defined`.
5. **Run the jobs.** Jobs run in sequence in the `wt-rc`, one fresh agent each; a job the
   PLAN marks parallel, with a disjoint write set, opens its `wt-main` by
   `.dadaia/.venv/bin/dadaia worktree new`. A task is a commit, and a behavior's RED test
   is committed before its code. Each job gets one review; a `wt-main` merge into `wt-rc`
   runs the tracked `verify:` once and requires the reviewer's `APPROVED`, bound to the
   exact diff. When a lane lands meanwhile,
   `.dadaia/.venv/bin/dadaia worktree sync <wt-rc path>` rebases the rc and its trees,
   parents first.
6. **Close the candidate.** The Reconciliation, as the last commits of the `wt-rc`:
   `release.py phase CLOSURE --specs <specs-dir>` (no `wt/*` tree or branch open but the `wt-rc`), the
   closure `log` entries, the disposition sweep (`backlog.py exit`, `audit.py
   disposition`/`close`, `bugs.py archive`), and artifact GC;
   after CLOSURE only the fixes the bug law admits land on the `wt-rc`, and anything else is one line in
   the backlog. When the candidate concludes the release, or the operator orders it, the memory pass comes
   last: once per release, atoms, photo page and derived docs. Then the `wt-rc` merges into the work branch through the job gate plus
   the ledger checks; the work → integration merge is publication's (`dd-gitflow-default` step 8).
7. **Continue, then promote.** A candidate's merge asks nothing: `release.py new` with the
   same id stacks the next candidate, reopening `DEFINITION`. Publication is the operator's word: its question
   lists each open bug record by its id, and the reviewer makes one security read of the whole release
   diff first. Promote, at publication: merge the integration branch into the
   principal, through a PR when the host has one; when the project's own release pipeline then opens a PR into the
   principal, that PR's merge is the deploy, else this merge is. The old work tip is tagged
   `archive/<work-branch>` and the work branch is renamed to the next release id
   (`git branch -m`, then `git push -u`), never cut anew; `release.py ship`,
   in a backlog lane on that branch, then records the promote and moves the release
   folder to `_archive/`.

A defect is fixed in the tree that found it: a `test(` commit that fails for the cause, then the fix, its body
stating `Symptom:` and `Cause:`. A bug record exists only for a defect that stays open.

A fix or a change that needs no SPEC, fitting one implementer dispatch and one review, with no new verb, flag,
format or schema, takes a `wt-change-<slug>` lane: tests and code in separate commits,
one review, one `verify:`.

Ship refuses a recorded bug while
open unless the operator authorizes that exact id and the authorization is recorded.
