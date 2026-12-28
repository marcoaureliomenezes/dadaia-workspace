---
slug: worktrees
title: worktrees
tldr: Trees nest under worktrees/<repo>/<v>/ (rc, parallel job; backlog and change lanes); each merges into its parent after its gate; a lane or wt-rc pauses.
summary: The tree names and the branch each is cut from, the checks each kind passes to merge, and the verbs that open, sync, pause, resume, list and remove a tree.
tags: [worktrees, gitflow, isolation, merge, review]
sources:
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/worktree.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_end.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_git.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_names.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_new.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_pause.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_sync.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/levels/*.md
  - dadaia_workspace/public/data/worktrees-AGENTS.md
  - dadaia_workspace/cli/commands/worktree.py
---

## The hierarchy

- A tree is `worktrees/<repo>/<name>` on branch `wt/<name>`; its name is its path, and its leaf fixes its kind. `new` opens `<v>/rc-<N>/wt-rc` (the candidate's integration branch), `<v>/rc-<N>/job-<n>/wt-main` (a parallel job) and the lanes `<v>/wt-backlog-<slug>` and `<v>/wt-change-<slug>`; a slug follows the backlog slug grammar.
- `new` refuses two shapes the other verbs still read on a tree already open: a task, `<v>/rc-<N>/job-<n>/wt-task-<kkk>` (three digits), whose fix is a commit in the `wt-rc` or in the job's `wt-main` (the `new` of that `wt-rc` when it is absent), and `<v>/wt-hotfix-<bug-id>`, whose fix is the `new` of the change lane of the same slug.
- Any other name or version is refused as `not a worktree name`; the message lists the four shapes, with the live version when the repo has one work branch.
- A candidate's jobs run in sequence in its `wt-rc`, each task a commit; only a job the PLAN marks parallel takes a `wt-main`. One writer works a tree at a time and hands it back clean. Both are law: `new` checks neither.
- The base comes from the name alone: a task's is its `wt-main`, a `wt-main`'s its `wt-rc`, a `wt-rc`'s and a lane's the work branch `<work><v>`.
- `<v>` is the version of the repo's one local work branch. `specs init`, `context baseline`, `context dead`, the doctor and the pre-push hook follow the same rule; `context alive` alone reads origin's branches and takes the highest version ([[context-management]]).
- Several local work branches are refused with one `Agent action:` that loses no commit: switch to the highest, then delete the lowest when the highest holds it, else merge it in. The pre-push hook only warns, and goes by the highest.
- With no work branch, the refusal of `new` creates one: named for the live release, else the next patch after the highest tag, else `0.1.0`; cut from its remote branch when one exists, else from the integration branch.
- `new` cuts a tree from its parent's branch; while that branch is absent, the fix is the `new` of the parent.
- A `wt-main` opens only while the release state in its `wt-rc` tree passes `release.py check` and reads `IMPLEMENTATION`; an associated repo's job reads the main repo's `wt-rc`. A state `check` refuses shows check's own finding and fix; at `CLOSURE` the fix is the `new` of the next candidate's `wt-rc`, and in any other phase the act that reaches `IMPLEMENTATION`.
- A change lane opens with no candidate, SPEC or bug record.
- A parent tree removed by hand while its branch lives refuses the `new` or `merge` that needs it, with the one `git worktree add` line that re-attaches it, locked.
- `new` and `resume` write a short `AGENTS.md` into each level folder they create (`<v>/`, `rc-<N>/`, `job-<n>/`), never over an existing one. `merge`, `clean` and `pause` remove a level folder left empty or holding only that file.
- `wt-rc`, `wt-main` and backlog branches are pushable; task, hotfix and change branches stay local, and the pre-push hook refuses their push.

## Merges and gates

- `merge` fast-forwards the checkout of the parent branch: the `wt-rc` tree for a `wt-main`, the `wt-main` tree for a task, the repo for a `wt-rc` or a lane. It asks a clean tree before the checks of the table, and after them that no ignored file would be lost and that the parent checkout is on its branch.

| Tree | Lands on | Checks, in order |
|---|---|---|
| `wt-main` | its `wt-rc` | no open tree below, scaffold tests, ancestry, review, `verify:` |
| `wt-rc` | the work branch | no open tree below, ancestry, review, `verify:`, ledgers |
| `wt-change-<slug>` | the work branch | scaffold tests, ancestry, test separation, denylist, review, `verify:` |
| `wt-backlog-<slug>` | the work branch | allowed paths, ancestry, denylist, review unless ledger-only, ledgers |
| `wt-hotfix-<bug-id>`, already open | the work branch | scaffold tests, ancestry, denylist, review, `verify:` |
| a task, already open | its `wt-main` | ancestry, test separation, denylist, a clean `wt-main`; no review |

- No open tree below: the fix is the open tree's `merge`.
- Scaffold tests: git tracks nothing under `tests/tmp/<job-n, slug or bug id>/`; an untracked file does not count. The fix promotes each test into its contract's home; a delete needs the operator's order.
- Ancestry: a tree whose base moved past it is refused with that tree's `sync`.
- Test separation: a commit whose subject starts `test(` touches only test paths, any other only source paths. The `tests:` globs come from the branch a change lane lands on, so a lane cannot relax its own; with none declared, a test path sits under a `tests` folder or is named like a test, never inside a dot-folder such as `.github/`.
- A merge commit is judged by what it changed beyond git's automatic merge, and refused only when that holds both a test and a source path; the fix redoes the tree's commits as ordinary ones, keeping their id lines. Git older than 2.36 cannot read a two-parent merge, so that merge is refused with the same fix.
- Denylist: a tree whose commits over the base carry a denylisted term or a baseline secret is refused (`dadaia ci push-gate-check --onto <base>`, the pre-push content matcher). The fix names the paths to clean in the unpublished commits, so a fresh verdict must name the new HEAD ([[sdd-gate-v3]]).
- A `wt-main` or `wt-rc` merge runs no denylist scan; the main thread runs that command over the job's commits before it dispatches the reviewer, by law ([[agent-orchestration]]).
- Review: the newest reviewer verdict on the branch's commits is a valid `APPROVED` bound to the changed files' content and the commit messages the merge lands. A rebase that leaves both as they were keeps it; a dropped or reworded commit needs a fresh one.
- A refused review ends in one act: an invalid verdict file its `reports validate`; a `REJECTED` one the fix of its findings, then the reviewer on the new HEAD; no verdict, or one on another diff, the reviewer on HEAD.
- `verify:` is the line the base's tracked `AGENTS.md` declares, run once in the tree as an argument list, never a shell, with the workspace venv first on `PATH` and no bytecode written. Words split on whitespace, a quote groups one, and a backslash is literal, so a Windows path survives.
- A repo with no `verify:` line, or one that cannot start, is refused: land the line through a backlog lane, then `sync`.
- A red `verify:` is fixed in the same tree. For a `wt-rc` whose work branch fails `verify:` too, the fix lands through a change lane, then `sync`.
- Ledgers: `bugs.py`, `backlog.py` and `release.py` `check` and `dadaia doctor` on the tree's `specs/`, a red one showing its own fix line. The workspace's installed scripts run, never those the tree tracks. An associated repo holds no `specs/`, so its merges skip them.
- A backlog lane lands only `specs/`, the repo's `AGENTS.md` and the paths that merging the principal into the work branch yields. It needs no review when its diff stays in `specs/backlog/` and `specs/bugs/` without either folder's `AGENTS.md`; a moved path counts at both ends. It runs no `verify:`.
- A change lane carries a fix or a change that needs no SPEC, inside the bar of `worktrees/AGENTS.md` §2. The reviewer judges the bar; nothing mechanical checks it.
- Uncommitted files in the parent checkout that block the fast-forward refuse the merge; the fix commits or removes them there.

## Verbs and lifecycle

- `dadaia worktree <verb>` has eight verbs: `new`, `merge`, `clean`, `sync`, `hash`, `list`, `pause` and `resume`. It runs the workspace's installed `worktree.py`; when that is missing, the fix is `public install`. `hash <path> --sha <sha>` prints the diff binding a verdict carries.
- The six verbs that write refuse a session no workspace hook governs; `hash` and `list` do not ask ([[context-management]]).
- A repo no context owns is refused with `doctor` as the fix; a context list that cannot be read, with the CLI's own fix, else `doctor`.
- A path is in one state, and each state has one act that ends it:

| State | What is there | Act |
|---|---|---|
| `normal` | the branch's tree | `clean`, when it blocks a `new` or a `resume` |
| `held` | nothing; the branch's tree sits at another path | move it back |
| `foreign` | another worktree | land its work, then switch it onto the branch, or remove it when the branch is gone or held elsewhere |
| `folder` | files git does not list | stop what holds them open, then move them aside: they may be work |
| `branch` | no tree, the branch left | `merge` |
| `paused` | no tree, a bundle | `resume` |
| `absent` | nothing | `new`; for a task or hotfix, a path `list` prints |

- A detached worktree in the path, when its branch holds all its commits or is gone, only switches onto that branch.
- `merge`, `clean` and `pause` take `normal` or `branch`, `hash` and `sync` `normal`, `resume` `paused`, `new` `absent`. Any other state is refused with its act, touching nothing, and never reported as done.
- `merge` lands the exact HEAD it judged, then removes the tree, its local branch and its pushed copy. It never rebases, never force-deletes, and drops a branch only once the parent holds it.
- `merge` and `clean` refuse a tree whose ignored files would be lost: `--keep <files>` copies them into the parent checkout, `--drop` discards the rest. Caches and `*.pyc` never count.
- `merge` runs again after a stop: with the tree gone, a merged branch is removed and an unmerged one refused with the line that re-attaches its tree. A removal that leaves files behind is refused with the `folder` act.
- A git failure no check foresees is one refusal that names the git command and the call to run again, never a traceback.
- `clean` removes a tree with no commit ahead of its base, and finishes a branch with no tree as `merge` does. A tree with commits is refused: get the review its diff needs, then `merge`.
- `pause <path>` sets a lane or a `wt-rc` aside: it bundles the commits origin lacks into `.dadaia/dist/<repo>/<name>.bundle`, verifies the bundle, then removes the tree and its local branch. It commits and pushes nothing.
- `pause` refuses, touching nothing: a job or task tree, a dirty tree, ignored files other than caches and `*.pyc`, a `wt-rc` with an open tree below, a branch origin already holds whole (its `merge`), and an existing bundle with a commit the branch lacks (move it aside). A bundle that fails its verify leaves no file.
- `resume <path>` recreates the branch and the locked tree from the bundle, then deletes the bundle and the folders it leaves empty. With no bundle, the fix is a path of one under `.dadaia/dist/<repo>/`. A pushed lane or `wt-rc` resumes too.
- `sync <path>` rebases that tree and every open tree below it, parents first, each from the commit it was cut from, so a commit its parent later lost is kept. A tree that already holds its base is skipped. It never pushes.
- `sync` stops before any tree moves on a dirty tree, or on a merge commit whose own changes the rebase would drop: the fix merges the base into that tree, or redoes its commits as ordinary ones when the base moves in the same run. Git older than 2.36 stops on any two-parent merge.
- A `sync` conflict aborts that rebase and stops with one fix line, and a re-run finishes. A ledger conflict is redone by that ledger's own writer, never hand-merged.
- `list` reads git and `.dadaia/dist/`; no worktree state file exists. `--json` gives one row per path: `ready` (commits ahead, clean), `open` (commits ahead, dirty), `empty` (nothing ahead), `paused`, `orphan`, `foreign` or `unregistered`, with its kind, its `fix` and, when a verb can end it, its `exit`.
- `orphan` is a `wt/*` branch with no tree, or a tree whose folder is gone; its line is its state's act. For a branch whose name is no tree's, the line deletes it when the work branch holds it, else asks to land or archive it.
- `foreign` is a linked worktree of the repo that is not one of these trees; its fix lands its work, then removes it. `unregistered` is a stray folder at any depth under `worktrees/<repo>/`, whose fix moves it aside, never a delete (a level folder holding only its `AGENTS.md` is no stray), or, with `registered: false`, a linked tree of a repo no context owns.
- Closure of a candidate waits for every row of the repo but a `wt-rc` and the tree it runs from, a paused tree included ([[release-lifecycle]]). `context dead` waits for every row with an `exit` but a paused one, and for any other linked worktree; `context delete` waits for a paused one ([[context-management]]).
- Only the main thread opens and merges, and a leaf agent works only in the path it receives. This is law: the verbs check the session, not the role.

## Dependencies

[[sdd-gate-v3]], [[release-lifecycle]], [[bug-ledger]], [[workspace-doctor]], [[context-management]], [[agent-orchestration]].
