# SPEC — Release: 0.5.2

**Status:** Draft
**Release ID:** 0.5.2
**Owner:** dd-product-engineer
**Opened:** 2026-12-31
**Origin:** backlog:doctor-lists-the-projects-behind,upgrade-test-from-a-published-version,harness-remove-verb,stored-verdicts-expire,memory-dead-path-check-false-positives

Operator demand, 2026-12-30: "the evolution must carry a mechanism do adapt and equalized 1. the workspace itself", and the projects. His answers of 2026-12-31 picked the four mechanisms (FR1, FR5, FR6, FR7) and ruled three contract changes (FR2, FR3, FR4). FR2 and FR4 have no backlog entry: they enter as operator demand, recorded here.

---

## 1. Problem

A user of 0.4.7 or 0.5.0 who upgrades gets a current workspace and projects left behind, and the tool does not say so. Measured on 2026-12-31:

- 7 of this workspace's 8 projects were behind; the workspace scan listed none.
- In five drill runs from the published 0.4.7 and 0.5.0 to 0.5.1, `specs init` committed only when it cut the work branch itself. With the branch present it left 9 modified files, uncommitted and unmentioned. With `develop` behind `main` it built an empty tree on a branch cut from `develop`, and the real one stayed on `main`.
- `MEM-DRIFT-2` raised 6 false alarms in 4 projects over build output git ignores.
- Six projects still carried the generated photo page, which every session loads; no command said so.
- No verb takes a harness out. No stored verdict ever leaves: 1,210 files since 2026-10-21.
- No test starts from a workspace a published version made.

## 2. Measurable goals

| goal | today | target | read from |
|---|---|---|---|
| projects behind that `dadaia doctor` names | 0 of 7 | all | AC1.1 |
| drill cases that end committed, on the tree the doctor judged | 1 of 5 | 5 of 5 | AC2.5 |
| false `MEM-DRIFT-2` lines over ignored paths | 6 | 0 | AC3.1 |
| published versions an upgrade test starts from | 0 | 1 (0.5.0) | AC7.2 |
| verdicts kept past 30 days | 881 files | 0 | AC6.1 |
| lines added to the repo's `verify:` or steps to `ci.py job` | — | 0 | `git diff` at review |

## 3. Out of scope

- The contract breaks fixed in their own change trees: the no-op line of `specs upgrade`, `doctor --specs-dir` over a tree that is not canonical, the `tmp/` expiry unit, the unrecognised 0.4.7 law file.
- The rest of `memory-dead-path-check-false-positives`: a path cited relative to a subfolder, and whether `memory.py check` stays. It gets its own backlog entry at the reconcile, before the picked one exits.
- A `develop` that holds an older `specs/` than `main`: it holds the tree, so the work branch is still cut from it.
- Comparing the running version with the manifest, `reconcile` refreshing repo hooks, migrating what 0.4.7 left, moving the specs law out of the repositories: each is a backlog entry.
- Removing a harness from the user's home, or from another workspace.

## 4. Requirements

**Wave ranking:**

1. Law, skills and dev loop: FR6.
2. Shared foundation: FR1, whose decider the rest reads.
3. Features: FR2, FR3, FR4, FR5.
4. Promote-facing: FR7, last, because it runs the lines FR1 and FR2 print.

FR1 and FR2 start after the `upgrade-noop` change tree is merged. Every `fix:` line comes from the shared producer and prints real values.

### FR1 — `dadaia doctor` lists the projects behind

"Current" means: the stamp is the canonical version, and neither a migration step nor a doctor repair is pending. It is the answer on which `specs upgrade --dry-run` prints its no-op line, and one function gives it to both.

- AC1.1 The `workspace` section prints one `SPECS-BEHIND warning` line per ALIVE context that is not current. It names the context and its state: `absent` (no `specs/`), `foreign`, `upgradable`, `malformed`, `file`, or the canonical stamp with its number of pending repairs and migration steps. With every project current the section prints none. Test: integration, `tests/cli/commands/test_doctor.py`.
- AC1.2 The line's fix is `fix: <cli> specs init --context <ctx>`; a foreign tree's adds `--replace-foreign`. A `malformed` or `file` tree, which `specs init` refuses, carries that state's own `Agent action:`. After the fix runs the line is gone; a law file the project edited never makes a tree "behind". Test: integration, the fix-line home `test_doctor__workspace_fix_lines_clear_their_finding.py`.
- AC1.3 The section prints it, like `ONBOARDING`, whenever a workspace root resolves, for every ALIVE context, whatever `--context`, `--specs-dir` or the bind says; outside a workspace it prints nothing. It never changes the exit code. It is absent from `--expired-only`, so a session start does not pay for it. `--redact` masks foreign names; `--json` carries the same finding. A context whose repo is not on disk is `INV-4`'s alone. A tree that cannot be read is listed with that refusal's fix and never hides the others. With one bound project both lines name it, as intended: `ONBOARDING` is the next step, `SPECS-BEHIND` is the list. It and the state line of a `--specs-dir` run name the same tree only when `--specs-dir` points at an ALIVE context's own. Test: integration, `test_doctor.py`.
- AC1.4 Cost: at most 50 ms per context, read on this workspace before the merge and stated in the job's hand-back with the machine load. Read on 2026-12-31 (8 contexts, load 12 to 14): 14 to 19 ms per context and 0.12 s in all when only the rules that own a repair run; 29 to 957 ms per context and 1.9 to 2.4 s when all 16 run. A whole `doctor` took 4.7 s. Test: none, a clock assert is flaky.

### FR2 — `specs init` always commits, on the tree that holds the specs

- AC2.1 In a git repo the verb enters the branch before any write or move: the work branch, cut when absent, switched to when present and not checked out. In a linked worktree it stays on the branch checked out there and commits on it, since git holds a branch in one tree only.
- AC2.2 It then commits `specs/`, `specs-bkp/` and the repo's `AGENTS.md`, and prints `[committed] <branch>`. An uncommitted change already in those paths goes in the same commit; nothing outside them is staged or committed. With nothing to commit there is no commit and no such line. It never pushes. This holds for the scaffold, the upgrade and `--replace-foreign`.
- AC2.3 When the repair leaves an error, the commit lands first; the verb then exits 1 with the `[refused]` line and its fix. After the error is fixed, a re-run commits the correction and exits 0.
- AC2.4 The branch is cut from the first of these that holds `specs/`: `origin/<work>`, the integration branch (local, then `origin`), the checked-out commit. When none holds it, the present order stands. When the work branch exists without `specs/` and the checked-out commit holds it, the verb exits 1 with one `Agent action:` to merge that commit into the work branch, then rerun.
- AC2.5 The five drill cases, each a row of one parametrized test: integration, `tests/cli/commands/test_specs.py`.

| Case | Ends with |
|---|---|
| work branch present, stamp 13 | exit 0, one new commit, clean tree, the project's atom kept byte for byte |
| only `main`, stamp 7 | exit 0, work branch cut from `main`, one commit, clean tree, atom kept |
| `main` holds `specs/`, `develop` does not | exit 0, work branch cut from `main`'s commit, atom kept, stamp 14 |
| an atom that fails `LINT-1` | exit 1, `[committed]` and `[refused]` with its fix both printed, clean tree |
| the same tree, atom fixed, verb run again | exit 0, `[committed]`, clean tree |

- AC2.6 A refusal leaves the files, the index and the checked-out branch as they were. That covers a malformed, non-directory or unconsented foreign tree, the missing-specs case of AC2.4, a switch git refuses over uncommitted work, and two asked before any write: git resolves no identity (`identity_fix`, the probe `context baseline` already asks), and the work branch is checked out in another worktree, whose one act is to rerun with `--specs-dir` on that tree's `specs/`. Each prints one fix line. A commit a repo hook refuses comes after the write: the verb prints git's output and exits 1, the files stay written on the entered branch, and its one `Agent action:` is to clear what the hook reports, then rerun the verb, which commits them (AC2.2). Test: integration, `test_specs.py`, one case each.
- AC2.7 The fix of `GITFLOW-1` and of the push gate's absent-tree line becomes one act: run `<cli> specs init --specs-dir <specs>`, which commits `<specs>/constitution.md`. It no longer asks for a separate commit. Test: `test_ci__push_gate_gitflow_resolution.py`, unmoved, and the `GITFLOW-1` test of `test_doctor.py`, which drops its own `git add` and `git commit` and so proves that the verb commits (§4).
- AC2.8 `context baseline` still publishes after the new verb: one run of `specs init`, then `context baseline`, against a bare origin publishes the work branch with the committed tree. Its docstring stops saying that no existing branch holds the onboarding commit. Test: integration, `tests/features/spec_context/test_service__context_baseline.py`.
- AC2.9 `--help`, `docs/cli.md`, `llms-full.txt`, `docs/quickstart.md`, `docs/getting-started.md` and README say when the verb commits, wherever they say otherwise today. `tests/fixtures/quickstart.md` stays byte-equal to its page. Test: the existing derived-docs test and the `workspace-quickstart-fixture` guard.

### FR3 — `MEM-DRIFT-2` does not judge a path git ignores

- AC3.1 For `MEM-DRIFT-2`, a cited path that does not resolve is asked of the repo's git; an ignored one yields no finding. The answer is the same in a clean checkout and in a built one, and for `frontend/dist` as for `frontend/dist/` under the pattern `dist/`: git alone calls the first one not ignored while the folder is absent (run 2026-12-31). Test: integration, `tests/features/specs/test_citations.py`.
- AC3.2 Still a finding: a missing path git does not ignore, a tracked file deleted from disk even when a pattern matches it, a path that leaves the repo, a link, a dead `dadaia` verb. Outside a git repo, or when git cannot answer, the rule is as today. Git is asked nothing when every cited path resolves. Test: same home.
- AC3.3 The guard over the shipped public law shares the finder and stays strict: it never asks git, and an ignored path cited there is still dead. Test: the existing `tests/infrastructure/test_entity_doctor.py`, unmoved.

### FR4 — the doctor reports the generated photo page

- AC4.1 A `memory/product/index.md` that holds a line only the library wrote is a pending file of the onboarding step `first-pass`. There are three such markers, quoted in the PLAN: the header of the generated catalogue table (every generator, 0.1.4 to 0.5.0), the line of an empty render, and the placeholder row of the 0.1.4 to 0.4.6 scaffold. The title is not read, so a hand-written page that kept `Product catalog` is not flagged. Today's decider misses a generated page, since it knows only the shipped scaffolds: this is one new rule inside it, with no new finding code, step or second read of the file. Test: integration, `tests/features/workspace/test_onboarding.py`: each marker, and the hand-written page that stays silent.
- AC4.2 When that page is the only pending file, the reason says that the page is the old generated catalogue, never that memory holds no audited content. The one fix is an `Agent action:` to open the first-pass lane, then rewrite that file in the shape of the scaffold's page. A rewritten page prints nothing. Test: same home.
- AC4.3 `doctor` prints it as the one `ONBOARDING info` line of the judged context, under the same rule as AC1.3 for where the section prints, and the start of a bound session shows it, until the page is rewritten. The exit code does not change.

### FR5 — `dadaia harness remove <name>`

- AC5.1 The verb takes the name out of the roster, then runs the whole install, whose ledger prune deletes that harness's projections. After it, `harness list` does not show the name, no unedited file the ledger recorded only for that harness is in the workspace, `public doctor` and `dadaia doctor` exit 0 with no error, and every other harness's files are what a whole install writes. The prune never removes a zone the workspace provisions: `.dadaia/hooks/` stays when emptied, as when only `kimi-code` remains. Output: one line naming the harness removed, then the install's `[prune]` and `[warn]` lines. Test: integration, `tests/cli/commands/test_harness.py`, over every registered harness.
- AC5.2 Only the ledger decides which file is deleted. A projected file edited by hand stays, with one `[warn]` line per file; as for any orphan today, it leaves the ledger and is the operator's from then on. The gate still refuses file tools on the hook wiring paths, which it protects without the ledger. A file the operator put in the harness's folder stays. The folder is deleted when no file or link remains in it; otherwise one line says that it stays and names what is in it.
- AC5.3 `.claude/settings.json` is shared with the operator. The library's hook entries and env keys leave it and everything else stays, whether or not he edited it since the last install; it is deleted only when nothing else is in it, and one that is not readable JSON is kept whole with a `[warn]` line. Today's prune would delete it with his keys, because the ledger digests the merged file. What is kept leaves the ledger too.
- AC5.4 Removing `kimi-code` touches nothing in the user's Kimi home, which serves every workspace of that user; one line names the kept path.
- AC5.5 Removing the last harness exits 1 and writes nothing, with one `fix: Agent action:` to add the harness that stays with `<cli> harness add`, then rerun the removal. An unknown name is the usage error `harness add` gives, exit 2. A registered name that is not in the roster exits 0 and changes no roster, so a removal cut short is finished by running it again.
- AC5.6 `--help`, `docs/cli.md`, `llms-full.txt`, README, `docs/getting-started.md` and `dd-cli-library` name the verb. Test: the existing derived-docs contract test.

### FR6 — a stored verdict expires after 30 days

**The number.** The longest interval from an APPROVED verdict to the moment its reviewed commit reached the work branch is 525.5 hours, 21.9 days (a job approved 2026-11-14, landed 2026-12-06). 30 days is the first round figure above it, with 8 days to spare.

Source: the 1,210 files of `.dadaia/states/verdicts/` against the `HEAD` reflog of each checkout under `repos/`, read on 2026-12-31 at 01:48Z. Of 881 APPROVED verdicts, 574 landed and give an interval, 254 name a commit that reached no work branch under that sha (rebased, superseded by a later round, or not merged), and 53 belong to a context whose repo is gone.

| tree | landed | median | longest |
|---|---|---|---|
| lane or `wt-rc`, merged straight into the work branch | 410 | under 3 min | 11.7 h |
| job, merged into its `wt-rc` first | 164 | 4.2 h | 525.5 h |

A job's figure is an upper bound of verdict to merge: its own merge into the `wt-rc` was earlier, and that reflog left with the tree. It is the right bound here, because `verdict.py stats` reads the job verdicts until the candidate closes.

- AC6.1 `.dadaia/states/verdicts/` has a 30-day expiry in the zone table, shown as a row of the projected `.dadaia/AGENTS.md`. The existing walk judges it by each file's mtime, as in every zone, in both lanes, session start included. An expired verdict is held in `.dadaia/reaped/` for 7 days like an expired handoff, so the first run after an upgrade can be undone. A context's folder goes when all its verdicts expired. No other member of `states/` ever expires. There is no new mechanism: the reaper reads no verdict and asks git nothing about one. Test: integration, `tests/features/spec_context/test_doctor__doctor_gc.py`: 31 days held, 29 days kept, an emptied folder gone.
- AC6.2 and AC6.3 are withdrawn; the numbers stay free, since the PLAN cites the others.
- AC6.4 The folder stays closed to file tools: a write there is refused as today, whatever the class of its row. Test: `tests/hooks/test_pre_gate.py`.
- AC6.5 Known effect, no test. A tree still unmerged when its verdict expires is refused by `worktree merge` as any tree without a verdict, and the cost is one review; it never lands unreviewed. The longest interval measured leaves 8 days to spare. The readout of a candidate whose verdicts expired counts only those left, and its `oldest record` row shows the date.

Read on 2026-12-31: 881 of the 1,210 files are past 30 days. None of them names a `wt/` branch that still existed, so the first run costs this workspace no review.

### FR7 — CI upgrades a workspace the published 0.5.0 made

- AC7.1 One fixture, frozen once: one archive under `tests/fixtures/`, 236 KB and 318 entries in the trial build. The published 0.5.0 made it in a neutral folder with an isolated home, and the test module states the command and the sha256. An archive, because a nested `.dadaia/` in a repo tree is slop to the doctor and a plain copy would meet the repo's own guards. `.gitattributes` marks it binary in a rule placed after `/tests/** text eol=lf`, since the last match wins. The sdist does not carry it: `pyproject.toml` packages only `dadaia_workspace`.
- AC7.2 In `tests/e2e/test_onboarding_journey.py` the journey unpacks it, runs `init` with this checkout's wheel, then the `init` under the next label it already runs; the published package is never installed (ADR 0274). After that second `init`, `doctor` exits 0 with no error, and its only warning is the project's `SPECS-BEHIND` line. After the first one it is not clean: with no venv the workspace reads as a fresh install, so the old repo hooks stay and give two `HOOKS-DRIFT-1` (trial, 2026-12-30). Test: E2E.
- AC7.3 The journey then runs that line's `fix:` as printed. `doctor --context` exits 0 with no error and no warning, the `SPECS-BEHIND` line is gone, the project repo is clean on its work branch one commit ahead, and the atom is byte-identical. The one onboarding line left is `first-pass`, whose only pending file is the generated page (AC4.2). Test: E2E.
- AC7.4 It runs in the existing `E2E Python` job, outside `ci.py job`, with no new job or gate and no venv build added. The PR states the job's time, which stays under the job's 12-minute limit; a new job is allowed only if that limit is broken. Expected change: 1 to 2 s more, from two local runs (PLAN, Job 7).
- AC7.5 What the fixture covers: the 0.5.0 states, projections, workspace and repo hooks, and one project's git history with a stamp-13 `specs/`, an authored atom, an authored `ARCHITECTURE.md` and `QUALITY.md`, and a catalogue page 0.5.0 generated. What it does not: the version label `init` reads from a live 0.5.0 venv, so `upgraded 0.5.0 -> <new>` is proven by the drill, not by CI.
- AC7.6 The push gate skips a binary, so the content is judged unpacked: the job commits it, with the project's `git log -p`, to a scratch repo and runs `ci push-gate-check` over it with the workspace's denylist, exit 0; the reviewer repeats it. It holds no home path, user name or foreign project. Test: none, a check of a frozen file.

### Replaces

- `specs init`'s two paths, commit on a fresh cut and silence on a present branch, are rebuilt as one: enter the branch, write, commit.
- The cut order that ignored where `specs/` is.
- The no-op answer computed inside `specs upgrade` alone, by the shared decider of FR1.
- "A path that does not exist" as the whole dead-path rule.
- "No reaper empties the verdict folder".
- The separate commit act in the `GITFLOW-1` fix line.
- The journey's fresh `init --repo` birth and its hand-typed `specs init`, by the unpacked workspace and the printed fix; the quickstart test still runs `init --repo`.

**Asserts that move, all of them, for the operator's approval:**

| File | What moves | Why |
|---|---|---|
| `tests/core/test_workspace_layout__workspace_layout_zones.py` | the zone record gains a row, the expiring-zone list gains `states/verdicts`, the walked-zone slice grows by one | FR6, a thirteenth row |
| `tests/core/test_workspace_layout__render_golden.py` | the rendered zone table gains a row | FR6 |
| `tests/features/spec_context/test_doctor__doctor_gc.py` | the classes that may expire gain `state` | FR6 |
| `tests/cli/commands/test_init__init_from.py` | `test_init_from_replicates_the_workspace_and_what_follows_leaves_no_finding`: a revived project with no `specs/` now gives one `SPECS-BEHIND warning` beside the `info` | FR1 |
| `tests/cli/commands/test_specs.py` | `test_init_with_the_work_branch_present_cuts_and_commits_nothing`: `HEAD` now advances by the commit | FR2 |
| `tests/cli/commands/test_specs.py` | `test_init_leaves_a_canonical_tree_on_another_branch_where_it_is`: the verb now ends on the work branch | FR2 |
| `tests/cli/commands/test_doctor.py` | `test_gitflow_1_fix_is_one_agent_action_that_commits_and_performing_it_clears_it`: its hand commit leaves, since the verb committed; its asserts stay and prove more | FR2 |

Each row was confirmed by a trial patch on a scratch copy (2026-12-31). FR6's zone row turned red only its three files among the zone, reaper, gate and install tests; the `SPECS-BEHIND` line only its one test among 409 that run `doctor` (stamp states only; pending repairs were not simulated); the review's FR2 patch only its three, with 618 passing. No other assert is known to move, and one found later goes back to the operator. No test leaves. `test_init_in_a_linked_worktree_whose_work_branch_is_checked_out_elsewhere_is_a_no_op` stays as it is.

## 5. What the history of these units asks

Read with the id-line query on each file; `bugs.py status` shows 0 open bugs.

- **Reaper and zone table:** nine fixes on `sweep.py`, most of them correcting how expiry is judged or who deletes (`reaper-judges-ttl-by-walking-every-file`, `doctor-ttl-walk-quadratic-on-live-trees`, `reaper-deletes-linked-git-worktrees`). FR6 adds a row to the table, never a second walk, deleter or question.
- **Install and prune:** `sa-public-install-unlinks-operator-files-outside-its-ledger` and `sa-scoped-public-install-prunes-the-gate-wiring`. `claude-install-destroys-operator-settings` (CRITICAL) erased the operator's `settings.json`, and its child `claude-install-prunes-operator-authored-files` his other files. So FR5 prunes only in a whole install, only from the ledger, and AC5.3 closes the same hole in the shared file.
- **Memory citations:** two rebuilds of the judge in October. FR3 changes one answer inside it.
- **`merge-accepts-a-verdict-written-by-the-merger`** closed the verdict folder to file tools; AC6.4 keeps it closed.

## 6. Consumers and memory

- `specs init`: the documents of AC2.9, the fix line of AC2.7, `context baseline` (AC2.8) and the journey test. Each keeps its command.
- `reviewer_records`, the one lister of verdicts: the merge and `verdict.py stats`, both covered by AC6.5.
- `scripts/CONSUMER_VALIDATION_RECIPE.md` asserts 0 errors and 0 warnings after `context create`, before any `specs init` (:19 and :41), and over a `--specs-dir` tree while such a context is ALIVE (:26 and :37). `SPECS-BEHIND` makes that false, and FR1's job corrects those lines: the one warning allowed there is that line, with state `absent`.

Memory that becomes false or incomplete. A job corrects the sentence it makes false; the release's memory pass adds the rest.

| Atom | What changes | By |
|---|---|---|
| `platform/specs-migration.md` | :27 and :28, the cut and commit bullets; :29, what `baseline` still commits; :30, the `GITFLOW-1` act | FR2's job |
| `philosophy/spec-context-project.md` | :21, "with no local work branch it cuts one and commits only the scaffold" | FR2's job |
| `platform/context-management.md` | :66, `baseline`'s commit "apart from every existing branch" | FR2's job |
| `platform/workspace-init.md` | the `first-pass` step | FR4's job |
| `platform/workspace-init.md` | :31 and :36, the roster verbs; :50, still true, gains that the refresh is committed | memory pass |
| `platform/workspace-doctor.md` | :78 and :84, `MEM-DRIFT-2` | FR3's job |
| `platform/workspace-doctor.md` | the `workspace` section gains `SPECS-BEHIND`, the reaper section the verdict expiry | memory pass |
| `agents/agent-comms.md` | the `tldr` and :26, "no reaper empties" | FR6's job |
| `distribution/public-asset-distribution.md` | the prune and roster bullets gain `harness remove` | memory pass |

## 7. Risks

- **`specs init` now commits on a branch the user already works on.** His uncommitted edits inside the three paths enter its commit. That follows the ruling; the commit is local and names its branch.
- **`harness remove` run inside the harness it removes** takes away that session's gate. The verb does not guard against it.
- **A kept harness folder can bring the harness back.** If `harness_profile.json` is lost, the roster is rebuilt from the folders present, as today.
- **A tree parked for more than 30 days** needs a new review before it merges.
- **E2E time.** The job took 299 to 459 s over the last 12 green push runs (`gh run view --json jobs`, 2026-12-28 to 2026-12-31); 11 of them exceed the 333 s budget of ADR 0284. FR7 adds an estimated 1 to 2 s.
- **The first expiry is large:** about 881 files here, held for 7 days.

## 8. Open questions

For the operator, at the approval:

- The moved asserts of §4.
- The E2E budget of ADR 0284, which the job already exceeds (§7): his ruling, not a decision of this SPEC.
