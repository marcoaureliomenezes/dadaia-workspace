# worktrees/AGENTS.md — Worktree Rules

Scope: this file governs only `worktrees/**`.

- `WT` below is `.dadaia/.venv/bin/dadaia worktree` — the one interface that opens, lists, merges, cleans and syncs a worktree (its verbs: `WT --help`); only the main thread opens and merges. A subagent works only inside the path it was given.
- Only `WT`-opened trees carry SDD work; a harness-native worktree (`.claude/worktrees/**`, a scratchpad) stays outside.

## 1. The tree

- A tree's name is its path under `worktrees/<repo>/`, its branch `wt/` plus that name; `<v>` is the version of an existing local work branch `<work><v>`.
- Leaves: the rc, job and lane shapes of `dd-gitflow-default` (The branch contract) and the change lane `wt-change-<slug>` (`<slug>` as in `wt-backlog-<slug>`) (the rc's `wt-rc` is its integration branch: its define is the first commits, its reconcile the last). Any other name is refused; there is no free-named tree.
- Cut points: `dd-gitflow-default` (The branch contract). A `wt-main` opens only while `_RELEASE.json` on its `wt-rc` reads `IMPLEMENTATION`. A `wt-change-<slug>` opens with no rc, no bug record and no SPEC. `WT new` refuses a `wt-hotfix-<bug-id>` or `wt-task-<kkk>` name; a hotfix tree already open still merges, cleans and pauses, and a task tree already open still merges, cleans and syncs.
- `WT new` writes a short `AGENTS.md` into each `<v>/`, `rc-<N>/` and `job-<n>/` folder it creates; the last merge or clean removes a folder holding only it.
- A task is a commit, and so is review rework; what shows up after approval is one line for the backlog, never a new task.
- The jobs of a candidate run in sequence in its `wt-rc`; a `wt-main` opens only for a job the PLAN marks parallel (it shares its wave) with a disjoint exact `W:` set.
- One writer per tree at a time; a second writer gets its own tree. A hand-back declares the tree clean; what a dead writer left is committed as work in progress, never cleaned away. The main thread commits in a tree only between hand-backs.
- One change lands in one job or one `wt-change` tree; a bug lands as `specs/bugs/AGENTS.md` (Resolution) says, a promote is its merge plus `release.py ship`.

## 2. Merges, gates, review

1. A task tree already open into its `wt-main`: shape 6 (a bug fix: shape 3) of `dd-gitflow-default` (Commit shapes), a RED-test subject starts `test(`; `WT merge <task path>` refuses an implementation commit that touches the repo's `tests:` globs (built-in fallback when none) or a dirty `wt-main`, then fast-forwards.
2. `wt-main` into `wt-rc`, and `wt-rc`, a `wt-hotfix` and a `wt-change-<slug>` into `<work><v>`: `dd-code-reviewer` reviews before the merge (the range it reads: `dd-code-review`, What a job review reads and uses); only the dispatched `dd-code-reviewer` writes a verdict, with `verdict.py` (`dd-handoff-emitter`), into `.dadaia/states/verdicts/<context>/`. `WT merge` lands HEAD as it is only when the tree is clean, HEAD is its branch tip, HEAD contains its base, no tree below it is open, a valid APPROVED verdict names HEAD or the equivalent reviewed patch series with a matching `diff_sha256`, and the base's tracked `verify:` passes (a repo without one refuses). A `wt-rc` of the main repo adds the instance's own `bugs.py check`, `backlog.py check` and `release.py check` (never a script the tree tracks) and `.dadaia/.venv/bin/dadaia doctor --specs-dir <tree>/specs`; a `wt-main` or `wt-hotfix` also needs no path tracked under `tests/tmp/<job>/`; a `wt-change-<slug>` also needs no path tracked under `tests/tmp/<slug>/` and refuses, on `<base>..HEAD`, a commit without a `test(` subject that touches a test path, or a `test(` commit touching source; a failed check's fix line is its command to make exit 0.
3. `wt-backlog-*` into `<work><v>`: `specs/`, any edit to the repo's `AGENTS.md` (how a missing `verify:` line lands) and the paths that merging the principal into the work branch yields (the release pipeline's commit after a promote; `git merge-tree`, the gitflow's step 2), item 2's clean-tree, branch-tip, base and ledger checks, no test and no `verify:` run, and one review unless the diff is confined to `specs/backlog/` and `specs/bugs/` with neither folder's `AGENTS.md` in it.
4. Each merge fast-forwards its base, removes the tree and deletes its branch; the work branch receives only closed rcs and lanes, audits aside. Release closure refuses while `WT list` shows any row of the repo (a paused, foreign or stray one included) but a `wt-rc` and the tree it runs from.

- The newest verdict at HEAD attests the last range read and that nothing changed after it; earlier ranges are attested by the earlier verdicts. So no job is dispatched over a `REJECTED` range, and a candidate's closure commits land after the last job's hand-back and before its review.
- A `wt-change-<slug>` tree carries a fix or a change that needs no SPEC: work that fits one implementer dispatch and one review. A second dispatch, rework aside, is a candidate; a new verb, flag, format or schema is always a candidate. A behaviour change lands its RED test in an earlier `test(` commit. The reviewer REJECTS a range outside this bar.
- Every merge refuses a denylisted term in the `<base>..HEAD` commits no `origin` ref holds (`.dadaia/.venv/bin/dadaia ci push-gate-check --onto <base>`, the pre-push content matcher); its fix is an Agent action naming the listed paths: remove the term from them in the unpublished commits, reworded or split by hand, so a verdict on the old HEAD no longer binds.
- A lane that lands during an open rc moves `<work><v>`: `WT sync <wt-rc path>` rebases `wt-rc`, each `wt-main` and each task, parents first, never pushing; it stops at the first conflict with one fix line and a re-run finishes. A ledger conflict is redone by the ledger's own writer, never hand-merged. `WT merge` re-runs after any stop short of landing; a path a verb cannot act on is refused, never reported done, with the one fix line its state names.

## 3. Environment and hygiene

- A worktree never holds its own `.venv`, `.dadaia` or tool cache; caches go where the harness env points; every tree uses `<root>/.dadaia/.venv`.
- Never `git stash` in a worktree: every worktree of a repo shares one stash stack; set work aside as a WIP commit.
- A tree leaves only by `WT merge`, `WT clean` or `WT pause`, which keep unmerged work. Ignored files go with the tree unasked when a `*.pyc` or under a path naming a cache; any other, `WT merge` and `WT clean` keep (`--keep`) or drop (`--drop`) by the operator's word, and `WT pause` takes a lane or `wt-rc` tree only, refuses a tree holding one, and `WT resume` restores it.
- Before `context dead`, merge, clean or pause every `wt/*` tree of the context (a job or task tree is never paused); dead refuses an open one.
