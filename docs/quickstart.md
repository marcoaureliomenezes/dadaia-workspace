# Quickstart

A bare machine to a workspace whose first project is cloned and ALIVE (a session binds
it with `context bind`), its `specs/` on the canon, compliance checked, one backlog entry filed and one release
live. Terms are defined in [concepts](concepts.md); the long walkthrough is
[getting started](getting-started.md).

## 1. The three levels in one block

Set `REPO_URL` to your repository's clone URL; everything else runs as printed (needs
uv and network access):

```bash
REPO_URL=https://github.com/<you>/<your-repo>.git
SLUG=$(basename "$REPO_URL" .git)
uvx dadaia-workspace init demo --harness claude --repo "$REPO_URL"
cd demo
.dadaia/.venv/bin/dadaia specs init --context "$SLUG"
.dadaia/.venv/bin/dadaia doctor --context "$SLUG"
```

After the 3b first pass (below), publish and file the first entry in a backlog lane,
the worktree `<v>/wt-backlog-<slug>` — besides `specs/audits/`, only `specs init`, `specs upgrade` and `doctor --fix` write
`specs/` directly (ADR 0154); `context create` (the `--repo` clone) clones and installs the hook. `V` is the work branch's version, read from the repo:

```bash
V=$(git -C "repos/$SLUG" branch --list 'feature/*' --format='%(refname:short)' | sed 's|^feature/||')
.dadaia/.venv/bin/dadaia context baseline "$SLUG"
B=$(.dadaia/.venv/bin/dadaia worktree new "$SLUG" "$V/wt-backlog-my-first-idea" | sed 's/^\[ok\] //')
python3 .agents/skills/dd-backlog-definition/scripts/backlog.py new my-first-idea \
  --specs "$B/specs" --title "What I want" --description "Why I want it"
git -C "$B" commit -qam "chore(backlog): new my-first-idea"
```

`.dadaia/.venv/bin/dadaia worktree merge "$B"` lands it
on the work branch. The release is born in its `<M.m.p>/rc-<N>/wt-rc` worktree, where its
jobs run in sequence (only a job the PLAN marks parallel opens a `job-<n>/wt-main` that merges into it); the block keeps the
default origin, because `--origin backlog:my-first-idea` names an entry that is not on the work
branch until that merge lands:

```bash
V=$(git -C "repos/$SLUG" branch --list 'feature/*' --format='%(refname:short)' | sed 's|^feature/||')
R=$(.dadaia/.venv/bin/dadaia worktree new "$SLUG" "$V/rc-1/wt-rc" | sed 's/^\[ok\] //')
python3 .agents/skills/dd-release-implementation/scripts/release.py new "$V" --specs "$R/specs"
```

- **Level 1 — workspace.** `uvx dadaia-workspace init` provisions `demo/` with its own
  virtualenv; every later command runs through the workspace's CLI,
  `.dadaia/.venv/bin/dadaia`, which `init` prints by its absolute path.
- **Level 2 — project.** `--repo` clones the repo into `repos/<slug>/`, installs the
  pre-push hook and makes the context (named after the slug) ALIVE.
- **Level 3 — specs.** 3a `specs init` brings the repo's `specs/` to the canon and, on a
  repo with no work branch, cuts the local one and commits only the scaffold on it; a foreign
  `specs/` is refused until `--replace-foreign` moves it to `specs-bkp/` (to
  `specs-bkp/<UTC>/` when a backup already exists); then `context bind` binds a session
  (*The bind*, below).
  3b the `dd-audit-project` first pass fills memory in the `wt-backlog-first-pass` lane — done when it holds real content,
  never by a stamp. 3c `context baseline <slug>` publishes the specs. `doctor` prints the
  next pending step with its `fix:` line at every point.

**Upgrade:** re-run the same `uvx dadaia-workspace init demo --harness claude` line
from the parent directory; it prints `upgraded A -> B`, `repaired -> B` when the venv's
build could not be read, or `already at A` when current. A venv whose python cannot start
is refused with a fix that deletes `.dadaia/.venv` and reruns the init line.
Then `.dadaia/.venv/bin/dadaia specs init --context <ctx>` refreshes the project's specs law.
To carry a workspace to another machine, `.dadaia/.venv/bin/dadaia export` writes the artifact
and `uvx dadaia-workspace init --from <artifact> <dir>` restores it (contexts come back DEAD;
`context alive` clones them).

## 2. What the init line provisioned

`--harness` names one registered harness: `claude` | `codex` | `kimi-code` | `cursor` |
`devin` | `copilot`. The directory is required and a directory holding a foreign tree
is refused with one `fix:` line.

- `.dadaia/.venv`, the `.dadaia/` zones init and install create, `.agents/skills`, and
  the named harness's projection.
- the seeded state documents, the harness roster and an absent root `.dadaiaignore`
  and `prompt.md` (the operator's files), never overwriting existing data.
- the staged and installed public assets, the one writer of every hook wiring;
  `--skip-assets` leaves the workspace ungated until
  `.dadaia/.venv/bin/dadaia public install` runs, and the output says so.
- with `--repo <url>` (and any repeatable `--associated-repo <url>`), the project
  cloned and ALIVE, and the pre-push hook installed — never bound.

Without `--repo`, a later project is one step:
`.dadaia/.venv/bin/dadaia context create --main-repo <url> [--associated-repo <url>]`
clones every repo, installs the hook and makes the context ALIVE; `context bind` binds.

## 3. The bind

```bash
.dadaia/.venv/bin/dadaia context bind <your-repo>
.dadaia/.venv/bin/dadaia context show <your-repo> --json
```

`bind` writes one record, `.dadaia/sessions/<session-id>.json` (context, runtime, pid,
`bound_at`, `bind_id`, `last_seen_at`), and acquires nothing; the CLI verbs read the session id from the environment, and the hooks also take the
hook payload's id where the harness's registry row names a session variable. The bind names the session's scope — the
context's main repo plus its associated repos — and the bound context's memory is
injected once into the session. The bind is read from the session's own record when it has an
id, else `DADAIA_CONTEXT`, never the cwd: sitting inside a repository is not a binding.

## 4. Compliance

`doctor` is the one instance validator; three sections run in fixed order —
`workspace`, `specs`, `ledgers`. Every finding prints as one `<CODE> <verdict>
<message>` line, every error-class finding
but an invalid `.dadaiaignore` line carries one fix line (its forms are the root `AGENTS.md` map's
*What is enforced* section), and any error-class finding exits 1. There is no score: the findings and the exit code are the
run. `--fix` moves slop to `.dadaia/reaped/`; a TTL expiry acts by zone class, an OUTPUT
entry held, an EPHEMERAL one deleted.

## 5. The first backlog entry

`backlog.py new` appends one entry, born `idea`, to `specs/backlog/BACKLOG.json`'s
`active[]` — the stack the operator picks from; from the workspace root `--specs` names the
context's specs tree, since no `specs/` sits at or above the cwd. The script adds and exits
entries and validates the bytes of each write; a later status of a live entry is a hand edit
that `backlog.py check` validates. An entry is the operator's demand, or the one line a review or an implementation names, and
the document is written in a `<v>/wt-backlog-<slug>` lane.

## 6. The first release

`release.py new` is one birth act, all or nothing: a `SPEC.md` stub in
`specs/releases/<id>/rc-1/` plus `_RELEASE.json` in `DEFINITION` at the release root, refusing a second live
release or a non-SemVer id with a `fix:` line. From there, author
`SPEC.md` and, when the candidate needs more than one job, `PLAN.md` in that `rc-<N>/`,
`PLAN.md` carrying the `## DAG` table of jobs and one result list per job;
`release.py phase IMPLEMENTATION --specs <specs-dir>` opens implementation once the SPEC,
and the PLAN when there is one, carry `**Status:** Approved`.

Next: [positioning](positioning.md) for why this shape, [the bug loop](bug-loop.md)
for the path a defect takes.
