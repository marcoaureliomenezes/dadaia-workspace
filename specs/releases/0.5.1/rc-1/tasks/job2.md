# Job 2 — the small-change lane and the backlog commit subject (AC3.3, FR4, FR5)

**Status:** Approved

| task | who | AC | `W:` | owner test | outcome |
|---|---|---|---|---|---|
| J2.T1 | sr | AC4.1 to AC4.3, AC5.1 | `tests/public/skills/dd_gitflow_default/scripts/test__worktree_names.py` `tests/public/skills/dd_gitflow_default/scripts/test__worktree_new.py` `tests/public/skills/dd_gitflow_default/scripts/test__worktree_pause.py` `tests/public/skills/dd_gitflow_default/scripts/test__worktree_end__scaffold.py` `tests/cli/commands/test_specs.py` | `tests/public/skills/dd_gitflow_default/scripts` | RED: the `wt-change-<slug>` leaf, its merge list, a mixed commit refused, its pause; stamp 14 |
| J2.T2 | jr | AC4.1 to AC4.3 | `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_names.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_end.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_pause.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_git.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/worktree.py` `dadaia_workspace/public/skills/dd-gitflow-default/scripts/levels/version.md` `dadaia_workspace/features/chokepoints/branch_policy.py` | `tests/public/skills/dd_gitflow_default/scripts` | one regex alternative; a `change` row of existing checks; texts name the leaf |
| J2.T3 | jr | AC4.4 | `dadaia_workspace/public/skills/dd-gitflow-default/SKILL.md` `dadaia_workspace/public/data/worktrees-AGENTS.md` `dadaia_workspace/public/data/AGENTS.md` `dadaia_workspace/public/skills/dd-code-review/SKILL.md` `dadaia_workspace/public/agents/dd-code-reviewer.md` `dadaia_workspace/public/agents/dd-sw-engineer-sr.md` `dadaia_workspace/public/skills/dd-spec-navigator/SKILL.md` `llms-full.txt` | `tests/core/test_gitflow.py` `tests/contract/test_docs_derived_from_memory.py` | the bar in its one home; every other site points to it |
| J2.T4 | sr | AC4.4, AC5.1, AC5.2 | `dadaia_workspace/public/templates/specs-AGENTS.md` `specs/AGENTS.md` `dadaia_workspace/public/scaffold/bugs/AGENTS.md` `specs/bugs/AGENTS.md` `dadaia_workspace/public/templates/shipped-hashes.json` `dadaia_workspace/core/specs_version.py` | `tests/core/test_specs_version.py` | precondition and bugs-law clauses; canon stamp 14 |
| J2.T5 | pe | AC5.1 | `specs/constitution.md` | `tests/core/test_specs_version.py` | `specs_pattern_version: 14` only; §2 already landed with ADR 0286's acceptance |
| J2.T6 | sr | AC3.3 | `tests/public/skills/dd_backlog_definition/scripts/test_backlog.py` | `tests/public/skills/dd_backlog_definition/scripts/test_backlog.py` | RED: `new` and `exit` print the commit subject after `[ok]` |
| J2.T7 | jr | AC3.3 | `dadaia_workspace/public/skills/dd-backlog-definition/scripts/backlog.py` `dadaia_workspace/public/skills/dd-backlog-definition/SKILL.md` | `tests/public/skills/dd_backlog_definition/scripts/test_backlog.py` | two printed lines; "Done when" asks for the commit |

Order: T1; then T2 and T3; then T4; then T5. T6 then T7 run beside them. PLAN section 1.2 holds the bar, the merge list and the risks. Each task's Definition of done is `python scripts/ci.py job` plus the test files of its row. Never the full CI line.

## J2.T1

- Add the change name to every parametrized table of `test__worktree_names.py`; `pushable` is False.
- `test__worktree_new.py`: opens with no rc and no bug record, cut from the work branch; `merge` refused without a verdict; lands with one.
- RED (AC4.2): a commit holding both a test file and a source file refuses the merge; so does a `test(` commit touching source.
- `test__worktree_end__scaffold.py`: a tracked `tests/tmp/<slug>/` refuses the merge.
- `test__worktree_pause.py`: add the change name to the pause/resume table.
- `test_specs.py:138`: `13` to `14`; the commit body quotes the operator's words, "Aprovo e aceito a ADR 0286 (Recomendado)".
- The stamp test stays red until T4; no edit to it.

## J2.T2

- `_worktree_names.py`: `|change-(?P<change>{_WORD})` beside `backlog` and `hotfix`; docstring. `pushable` unchanged.
- `_worktree_end.py`: a `change` row in `_kind_checks`: `scaffold`, `ancestor`, `partial(_refuse_implementation_tests, tree, onto, onto)`, `denylist`, `verdict`, `job_gate`. Do not copy the task row's lambda: it runs `target()` on the parent tree, which a lane does not have. `_scaffold` reads `job`, `bug` or `change`; module docstring. No other branch.
- `_worktree_pause.py`: `"change"` in `CARRIED`.
- Net code at most +5 lines.

## J2.T3

- `worktrees-AGENTS.md` §2: the bar of PLAN 1.2 verbatim, the only home; `wt-change` in the merge item and the denylist item.
- gitflow SKILL: §2a lane row and work-branch row; §3a rows 6, 11, 12, 13 admit the tree (`<id>` is its slug).
- Root map §1: one line, "A change that needs no SPEC takes a `wt-change` tree (`worktrees/AGENTS.md`, Merges, gates, review)."
- `dd-code-review` §3: "A `wt-change` tree has no SPEC: judge it against the bar in `worktrees/AGENTS.md`; a range outside it is REJECTED."
- Reviewer persona description, sr persona procedure step 1 and `dd-spec-navigator` Phase 3 step 2 name the tree.
- Regenerate `llms-full.txt` with `python scripts/llms_full.py`.

## J2.T4

- `specs-AGENTS.md` "Before implementing": "A `wt-change` tree needs none of these (`worktrees/AGENTS.md`)." Re-render `specs/AGENTS.md`.
- Bugs law §1, on the NOT-a-bug line: unprinted law or doc text is fixed under commit shape 11, without a record.
- Bugs law §2, on the REBUILD line: "A culprit that landed through a `wt-change` tree has no id: the record keeps `caused_by: none`, names the commit in `cause`, and the fix is still the REBUILD."
- `CANONICAL_SPECS_VERSION = 14`; `CANON_AT` pins the new digest under key 14 (key 13 is published in v0.5.0 and is never re-pinned); digests appended to `shipped-hashes.json`.

## J2.T6, J2.T7

- After the `[ok]` line, `new` prints `commit subject: chore(backlog): add <slug>` and `exit` prints `commit subject: chore(backlog): exit <slug> (<disposition>)`.
- T6 adds those asserts to the tests that already own `new` and `exit`; no existing assert moves.
- `dd-backlog-definition` "Done when": each write is committed in its lane under commit shape 2 (`dd-gitflow-default` §Commit shapes).
- The T3 eval grader, its instruction and its floor are not touched.
