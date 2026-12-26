# PLAN — Release: 0.5.1, candidate 1

**Status:** Approved
**Release ID:** 0.5.1
**Owner:** dd-sw-engineer-sr

The SPEC says what (FR1 to FR5; `AC<n>.<k>` belongs to FR`<n>`). This PLAN records the as-is review (section 1), the DAG of two jobs (the DAG heading), the dispatch (section 2), the acts that are not tasks (section 3), the consumers of every changed name (section 4), the tests of record (section 5), the risks (section 6) and the net lines (section 7).

**Rulings carried.** "Os 5 cortes seguros (Recomendado)"; "esquece codex, otario. esquecce opencode e codex agora irmão to mandando ja falei. vai porra. tira o peso excessivo". Main-thread reading: no Codex leg in the eval pipeline or deploy gate, no Codex login, no OpenCode work; the shipped Codex harness stays; the `opencode-*` entries stay in `active[]`. A wrong fix/REBUILD label still blocks (code reads it). The single-tree shortcut (code committed in `wt-rc`) stays out. The worktree levels are not touched.

**Operator approval, 2026-12-26 (AskUserQuestion).** Part 1, the SPEC and PLAN of that part and ADR 0285: "Aprovo e aceito a ADR 0285 (Recomendado)". It covers the Codex test removals and the 6-to-3 row assert. Part 2, the change lane and ADR 0286: "Aprovo e aceito a ADR 0286 (Recomendado)". It covers the `13` to `14` assert.

## 1. As-is review

| unit | today | bugs | verdict | why |
|---|---|---|---|---|
| `dd-handoff-emitter/scripts/verdict.py` `_run` (:123-134) | the reviewer types `artifact` and `metrics` | `verdict-refusals-print-no-fix-line`, `a-session-outside-the-workspace-root-merges-on-its-own-verdict` | UPDATE | two defaults before `**body` |
| `public/schemas/handoff-v1.schema.json` (:96) | every finding requires `fix_recommendation` | `public-schemas-and-a-refusal-carry-release-and-requirement-ids`, `reports-validate-calls-a-missing-content-hash-a-mismatch` | UPDATE | required only when severity is not INFO |
| `.github/workflows/eval.yml` | cron; 3 Claude and 3 Codex legs | `eval-claude-leg-publishes-the-claude-config-dir` | DELETE (cron, Codex rows and steps) | ruling; 8 of 8 scheduled runs red |
| `evals/scripts/compare.py` (:46-65) | two harness identity rules; :47 splits the Codex rollout by `splitlines()` | none read | DELETE (Codex rule, :47 with it) | one harness |
| `evals/scripts/preflight.py` | non-empty, JSON for Codex | none read | DELETE (Codex branch) | one harness |
| `evals/scripts/render.py` | writes the Codex copy of the tasks | none read | DELETE | one caller, the Codex step |
| `scripts/guards/repo.py`, `gate.py` | allow dispatch or schedule; no Codex branch | `release-workflow-canon-guard-is-red-on-every-release-pr` | KEEP | allowlists stay true |
| `dd-code-review/SKILL.md` (§3, §4a, :68) | no severity cap for wording; SPEC-only Axis 2 | `review-qa-lens-lost-the-removed-assert-grep`, `qa-assert-guard-drops-loosened-asserts-and-misreads-headers-and-moves` | UPDATE | one cap line; one change-tree line; INFO needs no fix |
| `dd-gitflow-default/scripts/_worktree_names.py` `NAME_RE` (:20-23) | five leaves; a slug leaf only for backlog and hotfix | `protected-globs-miss-a-plain-tree-path` (the deleted plain kind) | UPDATE | one regex alternative; base, kind and pushability already derive from it |
| `_worktree_end.py` `_kind_checks` (:462-474), `_scaffold` (:328), `_refuse_implementation_tests` (:280) | a table of ordered checks per kind; test separation in the `task` row only | about 40 records on this file, among them `job-merge-accepts-any-ci-run-url`, `merge-accepts-a-verdict-written-by-the-merger`, `merge-lands-the-branch-tip-not-the-judged-head` | UPDATE | the `change` row is the `hotfix` list plus the existing separation check; the job lookup reads the new group |
| `_worktree_pause.py` `CARRIED` (:39) | backlog, hotfix, rc | `new-over-a-paused-lane-loses-its-bundle`, `resume-fix-lines-loop-after-the-state-table-rebuild` | UPDATE | a lane pauses and exports |
| `_worktree_git.py` `not_a_name` (:197), `worktree.py` `new` help (:43-48), `levels/version.md`, `features/chokepoints/branch_policy.py` ref-gate fix text (:~190) | list the leaves | `several-work-*` family | UPDATE | text names the new leaf |
| `_worktree_new.py`, `_worktree_sync.py`, `export/service.py`, doctor, `release.py phase CLOSURE`, ref-transaction gate | generic over kinds | `new-reconcile-opens-while-a-job-is-open` | KEEP | a change tree needs no precondition; it blocks closure like any tree |
| `templates/specs-AGENTS.md` (:23) "Before implementing" | code needs an Approved candidate, or a hotfix's open bug | `law-cites-dead-sections-and-retired-terms` | UPDATE | a change tree needs neither; canon stamp 13 is published in v0.5.0, so it becomes 14 |
| `dd-backlog-definition/scripts/backlog.py` `_new`, `_exit` (:68-82) and its `SKILL.md` "Done when" | `new` and `exit` print `[ok]` only; nothing says the write is committed | `skill-script-help-takes-the-docstring-first-line-and-cuts-the-sentence` (the parser only); eval run 50741754362: two of three T3 trials left the entry uncommitted and called it recorded | UPDATE | AC3.3: each prints the shape 2 commit subject, as `release.py` does; "Done when" asks for the commit in the lane |
| `dd-manager-orchestration/SKILL.md` (:39-40) | asks nothing between launch and closure | `orchestration-operator-only-list-is-closed` | KEEP | the collected-approvals item is already law |

No REBUILD is due: no unit here is a bug fix.

### 1.1 Authorities

| question | authority | consults | deleted |
|---|---|---|---|
| what a finding must carry | `handoff-v1.schema.json` | `dd-code-review` :68 | none |
| who supplies `artifact` and `metrics` | `verdict.py` | `dd-handoff-emitter` | the hand-typed requirement |
| which harnesses gate a deploy | `eval.yml` matrix | `compare.py` `HARNESS`, `agent-evals` | Codex rows, `render.py`, `_codex_*` |
| which leaves a tree may have | `_worktree_names.NAME_RE` | `not_a_name`, `new` help, `levels/version.md`, gitflow §2a, ref-gate fix text | none |
| what a change tree must pass to land | `_worktree_end._kind_checks`; separation is `_refuse_implementation_tests`, reused | `worktrees/AGENTS.md` §2 | none |
| what may enter through a change tree | `worktrees-AGENTS.md` §2 (the one home) | gitflow §2a, root map §1, `specs-AGENTS.md` :23, `dd-code-review` §3 | none |
| under which subject a backlog write is committed | `dd-gitflow-default` §3a shape 2 | `backlog.py` output, `dd-backlog-definition` "Done when" | none |
| when code needs no approved candidate | `specs-AGENTS.md` "Before implementing" | `dd-spec-navigator` Phase 3, sr persona | none |

### 1.2 The small-change lane

**Bar** (written once, in `worktrees-AGENTS.md` §2): "A `wt-change-<slug>` tree carries a change that needs no SPEC: a refactor, a dependency or tool bump, a text or config fix, or a small addition. It holds one task's size (`dd-release-definition`, The job file — tasks) and changes no public contract: no new or removed verb, flag, format, schema, public name, fix line or dependency, no `verify:` or gate line, no ADR-threshold decision, no `specs/` write beyond a scaffold mirror. A broken documented contract is Arm B, never this tree. A behaviour change lands its RED test in an earlier `test(` commit. Anything else goes to the backlog; the reviewer REJECTS it."

The size is the existing task size (one owner, one session, about 100 new code lines): no new number. The merge has its own row in `_kind_checks`, every check an existing function: clean tree, no tracked `tests/tmp/<slug>/`, base is an ancestor, test and implementation in separate commits, denylist, verdict bound to the diff, `verify:`. Local only (not pushable), cut from and merged into the work branch.

**The separation call.** The row passes `_refuse_implementation_tests(tree, onto, onto)`. Its third argument is the ref whose `AGENTS.md` `tests:` line is read. The task row reads it through `target()` on the parent tree (`wt-main`), which yields the job's trusted base; a lane has no parent tree, and its trusted base is `onto` itself, the work branch, the same ref `_gate` reads `verify:` from. A lane therefore cannot relax its own `tests:` line. The check judges `onto..HEAD`, and the ancestor check runs first. It proves separate commits, not that the test was red first. A commit that moves source and test together (a rename, a format run) is refused and must be split.

**What stops ADR 0264's `plain` misuse.** (a) The base derives from the path and is the work branch alone, so the tree cannot target integration or principal: no promote. (b) The leaf is `wt-change-<slug>`, never a free name. (c) A bug fix is NOT stopped mechanically: the bar and the reviewer refuse a `fix(bugs)`/`refactor(bugs)` line or a fix of a documented contract there. That is a judgement, and it is the weakest point of the lane. No new gate is added for it.

**ADR 0286 (accepted)** amends 0264: its (1) lists only the hotfix and backlog lanes, and its (3) reads "The plain kind is deleted: a bug goes to the hotfix lane or a next-rc job, a promote to its PR and release.py ship." Options: the change lane (chosen); code committed on `wt-rc` (no script change, loses task-level test separation, still needs an rc); rc only (today). What it buys against the heavier path it skips: an rc's define, SPEC, PLAN, job trees, two reviews, two `verify:` runs, closure and memory pass, for one review and one `verify:`.

**Argued against.**
- ADR 0264 deleted `plain` 10 weeks ago for being used outside its purpose.
- Lineage: a change-lane commit has no id, so `caused_by` cannot name it; the automatic "REBUILD due" decider (`bugs.py`) reads only bug-fix commits and never sees it. The bugs law clause of J2.T4 keeps the REBUILD duty by judgement only.
- It edits `_worktree_end.py`, the unit the operator deferred the worktree levels for. The edit is one table row and one group name.
- Product memory is not reconciled per change; the next candidate's memory window picks the commits up. A project that opens no further candidate drifts.

## DAG

| job | waits on | wave | `W:` |
|---|---|---:|---|
| Job 1 | - | 1 | `tests/public/skills/dd_handoff_emitter/scripts/test_verdict.py` `dadaia_workspace/public/skills/dd-handoff-emitter/scripts/verdict.py` `dadaia_workspace/public/schemas/handoff-v1.schema.json` `tests/e2e/test_evals_scripts.py` `tests/e2e/test_evals_render.py` `.github/workflows/eval.yml` `evals/scripts/compare.py` `evals/scripts/preflight.py` `evals/scripts/render.py` `evals/RESEED.md` `dadaia_workspace/public/skills/dd-code-review/SKILL.md` `dadaia_workspace/public/skills/dd-release-definition/SKILL.md` |
| Job 2 | Job 1 | 2 | `tests/public/skills/dd_gitflow_default/scripts/test__worktree_names.py` `tests/public/skills/dd_gitflow_default/scripts/test__worktree_new.py` `tests/public/skills/dd_gitflow_default/scripts/test__worktree_pause.py` `tests/public/skills/dd_gitflow_default/scripts/test__worktree_end__scaffold.py` `tests/cli/commands/test_specs.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_names.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_end.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_pause.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_git.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/worktree.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/levels/version.md` `dadaia_workspace/features/chokepoints/branch_policy.py` `dadaia_workspace/public/skills/dd-gitflow-default/SKILL.md` `dadaia_workspace/public/data/worktrees-AGENTS.md` `dadaia_workspace/public/data/AGENTS.md` `dadaia_workspace/public/skills/dd-code-review/SKILL.md` `dadaia_workspace/public/agents/dd-code-reviewer.md` `dadaia_workspace/public/agents/dd-sw-engineer-sr.md` `dadaia_workspace/public/skills/dd-spec-navigator/SKILL.md` `llms-full.txt` `dadaia_workspace/public/templates/specs-AGENTS.md` `specs/AGENTS.md` `dadaia_workspace/public/scaffold/bugs/AGENTS.md` `specs/bugs/AGENTS.md` `dadaia_workspace/public/templates/shipped-hashes.json` `dadaia_workspace/core/specs_version.py` `specs/constitution.md` `tests/public/skills/dd_backlog_definition/scripts/test_backlog.py` `dadaia_workspace/public/skills/dd-backlog-definition/scripts/backlog.py` `dadaia_workspace/public/skills/dd-backlog-definition/SKILL.md` |

The edge exists because both jobs write `dd-code-review/SKILL.md`. Job 1 opens only after the U+2028 hotfix lane lands and the `wt-rc` is synced (section 3). The SPEC's wave ranking (FR1 and FR3, then FR4 and FR5, then the stamp, then AC2.3, then AC2.1 and AC2.2) orders review attention, not dispatch.

## 2. Dispatch

- Job 1: T1 then T2; T3 then T4; T5 beside them.
- Job 2: T1 first; then T2 and T3 together; then T4; then T5. T6 then T7 run beside them (disjoint `W:`); the T3 eval grader, instruction and floor are in no `W:`.
- `sr`: J1.T1, J1.T3, J2.T1, J2.T4, J2.T6. `jr`: J1.T2, J1.T4, J1.T5, J2.T2, J2.T3, J2.T7. `pe`: J2.T5.
- One review per job merge, one for the `wt-rc`.

## 3. Acts that are not tasks

- 0.5.0 is shipped (`ce3c868ac`); `feature/0.5.1` and the `rc-1/wt-rc` tree exist.
- `wt-rc` define commits: `pyproject.toml` to `0.5.1rc1`; SPEC, PLAN, job files; ADR 0285.
- ADR 0286's acceptance and the constitution §2 text land together in a `wt-backlog` lane (shapes 2 and 8), before the `wt-rc` is synced. ADR ids follow append order, so 0285 is appended before 0286.
- The two U+2028 bugs are a hotfix, outside the jobs: register `eval-scan-splits-json-lines-at-u2028` (`evals/scripts/scan.py:45`, culprit `eval-artifacts-publish-secrets-the-scan-misses`) and `eval-compare-splits-a-transcript-line-at-u2028` (`evals/scripts/compare.py:75`, culprit task J6.T4) in a backlog lane (shape 1), then one `0.5.1/wt-hotfix-<bug-id>` lane for both: RED case in `test_evals_scripts.py`, REBUILD to a newline split, review, merge, `resolve`. Then `worktree sync` the `wt-rc`; Job 1 opens only after that. `compare.py:47` is a known sweep hit that J1.T4 deletes.
- Still needed from the operator: that the `CLAUDE_CODE_OAUTH_TOKEN` secret is valid; later, the publication order and the release approval.
- Before the `wt-rc` merge: if the instance doctor refuses the new canon, reconcile the instance from the candidate.
- Closure (`dd-product-engineer`): backlog exits of `eval-workflow-dispatch-only` and `verdict-fills-known-fields`; memory pass over `agent-evals`, `pypi-distribution` :27, `agent-comms`, `worktrees`, `release-lifecycle`, `bug-ledger`, `specs-migration`, `ARCHITECTURE.md` (:116 stamp, ADR list), `docs/getting-started.md` (lanes), `index.md`, `catalog.json`, `llms-full.txt`.
- Closure intake: guard V40 (`scripts/guards/slop.py:273`) does not read `evals/`; widening it is about one line and needs the operator's ruling.

## 4. Consumers of changed names

| name | consumers |
|---|---|
| leaf `wt-change-<slug>` | `not_a_name`, `new` help, `levels/version.md`, ref-gate fix text, gitflow §2a and §3a, `worktrees-AGENTS.md`, reviewer persona; export, pause, sync, doctor, closure and the pre-gate read the grammar and need no edit |
| canon stamp 14 | `specs/constitution.md` frontmatter; `test_specs.py:138`; every user tree runs `dadaia specs upgrade` after `init`; `capabilities` reports 14 |
| `HARNESS` in `compare.py` | `eval.yml`, `test_evals_scripts.py`, `agent-evals` |

## 5. Tests of record

- AC2.3's two RED cases belong to the hotfix lane (section 3), not to a job.
- Job 1 removals, on the operator's order: `test_evals_render.py` whole (`test_render_changes_exactly_the_two_tokens`, `test_render_keeps_every_tests_folder_byte_equal`, `test_render_exits_nonzero_on_an_absent_token`); in `test_evals_scripts.py`: `test_compare_zeroes_a_codex_verdict_written_outside_the_reviewer` with `_rollout`, the `codex-empty`, `codex-non-json`, `codex-json` cases, the `codex` case of `test_preflight_error_is_one_line_naming_harness_secret_and_reseed_doc`, `test_table_merges_two_harnesses_into_six_rows`, `test_table_missing_harness_blocks`.
- Job 1 assert moved: `test_table_empty_directory_reads_six_missing_rows`, 6 rows to 3. Literal `codex` to `claude-code` in `test_table_statistics`, `test_table_floor_is_per_harness_and_task`, `test_table_missing_task_leg_blocks`, `test_table_errored_column_counts_an_errored_trial`, `test_compare_judges_only_the_tasks_it_names`, `test_compare_without_a_task_judges_every_gated_task`.
- Job 1 additions: verdict accepted without `artifact`/`metrics`; INFO accepted without a fix; `test_verdict.py:997-1003` (LOW without a fix refused) stays.
- Job 2 additions: a change name in every table of `test__worktree_names.py`; the lane opens with no rc and no record, is refused without a verdict, is refused with a commit mixing test and source, and lands with a verdict; a tracked `tests/tmp/<slug>/` refuses it; it pauses and resumes. No existing worktree assert moves.
- Job 2 assert moved: `tests/cli/commands/test_specs.py:138`, "pattern version 13" to 14.
- Job 2 additions for AC3.3: `test_backlog.py` asserts the `commit subject:` line after `[ok]` for `new` and `exit`. No existing assert moves: no test pins the whole stdout of either verb.
- `test_a_canon_change_bumps_the_stamp` goes red on the canon edit and green on the bump.

## 6. Risks

- Canon bump: the heaviest part of FR4 for users (an upgrade per project). It also carries J2.T4's bugs-law clauses.
- Self-hosted merge: the instance runs 0.5.0 scripts; it cannot open a `wt-change` tree until reprojected.
- No end-to-end check of the shipped Codex hooks remains after FR2.
- `Eval gate` runs only on a PR into main (`ci.yml:415`) while `release.yml:62` calls CI on other events: out of scope, stays open.
- The scorecard (constitution §5) precedes evals and promote; both jobs edit skills and law.

## 7. Net lines (estimates)

| | shipped (`dadaia_workspace/`) | private source (CI, evals) | tests | specs law |
|---|---:|---:|---:|---:|
| Job 1 | +7 | -104 | -120 | 0 |
| Job 2 | +20 | 0 | +79 | +4 |
| total | +27 | -104 | -41 | +4 |

Candidate total about -115, meeting the SPEC §2 goal of below 0. Ledger records, release documents, `llms-full.txt` and the hotfix lane (about +16 test lines) are not counted.
