# PLAN — Release: 0.5.2, candidate 1

**Status:** Draft
**Release ID:** 0.5.2

## DAG

| job | waits on | wave | W: |
|---|---|---|---|
| Job 1 (FR6) | — | 1 | `dadaia_workspace/core/workspace_layout.py`, `dadaia_workspace/features/spec_context/doctor.py`, `tests/core/test_workspace_layout__workspace_layout_zones.py`, `tests/core/test_workspace_layout__render_golden.py`, `tests/features/spec_context/test_doctor__doctor_gc.py`, `tests/hooks/test_pre_gate.py`, `specs/memory/product/agents/agent-comms.md` |
| Job 2 (FR1) | `upgrade-noop` merged | 1 | `dadaia_workspace/cli/commands/doctor.py`, `dadaia_workspace/cli/commands/specs.py`, `dadaia_workspace/features/specs/doctor.py`, `tests/cli/commands/test_doctor.py`, `tests/cli/commands/test_doctor__workspace_fix_lines_clear_their_finding.py` |
| Job 3 (FR3) | — | 1 | `dadaia_workspace/features/specs/citations.py`, `tests/features/specs/test_citations.py`, `specs/memory/product/platform/workspace-doctor.md` |
| Job 4 (FR4) | — | 1 | `dadaia_workspace/features/workspace/onboarding.py`, `tests/features/workspace/test_onboarding.py`, `specs/memory/product/platform/workspace-init.md` |
| Job 5 (FR5) | — | 1 | `dadaia_workspace/cli/commands/harness.py`, `dadaia_workspace/infrastructure/public_assets.py`, `dadaia_workspace/infrastructure/runtime_config.py`, `dadaia_workspace/public/skills/dd-cli-library/SKILL.md`, `tests/cli/commands/test_harness.py`, `docs/cli.md`, `docs/getting-started.md`, `README.md`, `llms-full.txt` |
| Job 6 (FR2) | `upgrade-noop`, Job 2, Job 5 | 2 | — |
| Job 7 (FR7) | Job 4, Job 6 | 3 | — |

- Wave 1 is five agents. `upgrade-noop` is the open tree `wt-change-upgrade-noop`: Jobs 2 and 6 are cut after it merges and `wt-rc` is synced onto it. Jobs 1, 3, 4 and 5 start now.
- Job 6 waits on Job 2 for `cli/commands/specs.py` and on Job 5 for the derived documents.
- Each job: RED in a `test(J<n>)` commit, then source. Done is `python scripts/ci.py job` plus the test directories the change reaches.
- No new gate, CI job, lock or review round.
- Net lines: these are new contracts, so most jobs add code. Each adds inside an existing path (the walk, the roster install, the first-pass loop, the branch entry) and names what it deletes.
- An existing assert moves only where a job names it below. Any other red old assert goes back to the main thread.

## Rulings the SPEC text does not hold yet

The main thread ruled these after the pre-mortem. The jobs follow them.

| SPEC | ruling |
|---|---|
| AC1.1 | an `absent` tree is not "behind"; it stays the `ONBOARDING` line |
| AC1.3, AC4.3 | the `workspace` section prints whenever a workspace root resolves, whatever `--specs-dir` says; outside a workspace it prints nothing |
| AC2 | the branch is entered before any write or move; the verb's `gitflow_fix` line and `baseline` are FR2's |
| AC4.1 | the decider does not flag a generated page today: one new rule, on text the library wrote, not on the title |
| AC5 | a kept file leaves the ledger; the harness folder is deleted when nothing of the operator's remains, else named with its files; a lost profile can bring a kept folder's harness back |
| AC6.2, AC6.3 | deleted: expiry is by mtime only; a tree still unmerged after 30 days costs one review (AC6.5) |
| AC7.1 | the push gate's judgement of the fixture is part of the job |

## Job 1 — FR6, stored verdicts expire

Owner: `dd-sw-engineer-jr`.

Results:

- One zone row after `states`: `states/verdicts`, class `state`, creator `runtime`, 30 days (AC6.1). A nested name needs no other change to the zone table: the walk joins it to `.dadaia/`.
- `_EXPIRY_ACT` holds `state` entries in `reaped/`. Age is mtime, as for every zone. A context folder goes by the walk's own join.
- The class keeps the folder out of the gate's ADDITIVE prefixes; `CORE_FLOOR` already refuses the write (AC6.4).
- No branch or git question, and no linked-worktree question beyond the walk's.
- `agent-comms.md`: the `tldr` and the "no reaper empties" sentence say what is now true.

RED: in `test_doctor__doctor_gc.py`, a 31-day verdict is held, a 29-day one stays, and an emptied context folder goes. In `test_pre_gate.py`, the refused write (green before and after).

Asserts that move (operator approval; the SPEC names only the first):

| file | assert | why |
|---|---|---|
| `test_workspace_layout__workspace_layout_zones.py` | `_SPEC_ZONES` gains a row; the `zones_with_ttl` list gains `states/verdicts`; the `walked_zones` slice `[:9]` becomes `[:10]` | a thirteenth zone |
| `test_workspace_layout__render_golden.py` | the `ZONES` literal gains a row | the rendered table |
| `test_doctor__doctor_gc.py` | the TTL class set gains `ZoneClass.STATE`, with the row its comment asks for | a third TTL class |

Deletes: the two false sentences. Code is one row and one mapping entry.

## Job 2 — FR1, the doctor lists the projects behind

Owner: `dd-sw-engineer-sr`.

Results:

- `SpecsDoctor` answers its repairs by running only the rules that own a fix. `specs upgrade` takes its fixable set from it, dry run included.
- One function in `cli/commands/specs.py` says "current": canonical, no migration step planned, no repair pending. The no-op line of `_echo_upgrade` and the new finding both read it (AC1.1).
- `cli/commands/doctor.py` adds one `SPECS-BEHIND warning` per ALIVE context whose tree exists and is not current, merged into the `workspace` section beside `_onboarding_section`; the features stay independent. It reads `_alive_context_trees`, skips a repo absent from disk (`INV-4`'s), and prints nothing under `--expired-only` (AC1.3).
- The fix is `state(..., root=, context=)`'s own line for `foreign`, `upgradable`, `malformed` and `file`; a canonical tree with pending repairs gets `specs init --context <ctx>` (AC1.2). The count is repairs plus migration steps.
- A tree the function cannot read is listed with that refusal's fix; the loop goes on.
- The hand-back states the milliseconds per context and the load (AC1.4). Reading on 2026-12-30, 1-minute load 2.5: the repair rules alone took 5 to 7 ms per context, 46 ms for 8; all 16 rules took 17 to 2500 ms.

RED: `test_doctor.py`, a workspace with a current, an absent, an upgradable, a foreign and a pending-repair project; the fix-line home runs each printed fix.

Deletes: the fixable filter over a full `check()` in `_repair`, and the second spelling of the no-op condition.

## Job 3 — FR3, ignored paths are not judged

Owner: `dd-sw-engineer-jr`.

Results:

- `dead_path_citations` takes an `ignored(token)` predicate, default "no", asked only for a token that does not resolve, stays inside the repo and is not a link. Only `memory_citation_violations` (`MEM-DRIFT-2`) passes a real one; the public-law guard stays strict.
- Ignored means: `git check-ignore -q -- <path without its trailing slash>` exits 0; or `git ls-files -- <path>` is empty and `check-ignore` of `<path>/` exits 0. Both halves are needed, run on git 2.43: under `dist/`, the absent `frontend/dist` is ignored only with the slash; under `*.txt`, the tracked and deleted `t.txt/` also reads as ignored.
- A git that refuses or is missing answers "no" (AC3.2).
- `workspace-doctor.md`, the `MEM-DRIFT-2` row and bullet: a path git ignores is not judged.

RED: `test_citations.py`, both spellings of `frontend/dist` in a clean and a built checkout (AC3.1); the four cases of AC3.2.

Deletes: the "does not exist" sentence as the whole rule.

## Job 4 — FR4, the generated photo page

Owner: `dd-sw-engineer-jr`.

Results:

- One rule inside `_first_pass`: `product/index.md` is pending when it holds a line only the library wrote. Three markers: the header `| slug | title | tldr |` followed by `|------|-------|------|` (every generator, 0.1.4 to 0.5.0); the line `_No features found._` (an empty render); the placeholder row of the 0.1.4 to 0.4.6 scaffold, `| placeholder | placeholder | Placeholder — substituir pela primeira feature real do projeto. |`, which the shipped history does not recognise. The title is not read.
- Zero false positives: none of the 8 photo pages of this workspace nor the 0.5.1 scaffold holds one of them (grep, 2026-12-30). The job repeats that grep.
- When that page is the only pending file, the reason names the old generated catalogue and the fix is one `Agent action:`: open the first-pass lane, then rewrite that file in the shape of the scaffold's page (AC4.2). With other files pending, reason and fix stay as today and list the page.
- No new finding id, step, reader or exit change (AC4.1).
- `workspace-init.md`, the `first-pass` bullet: the generated page is pending too.

RED: `test_onboarding.py`, each marker, the page beside a stub, and a hand-written page titled `Product catalog`, which stays silent.

Deletes: nothing; one test inside the existing loop.

## Job 5 — FR5, `harness remove`

Owner: `dd-sw-engineer-sr`.

Results:

- The verb writes the roster without the name, then runs the whole `install`; the ledger prune is the only deleter of files (AC5.1, AC5.2). A registered name outside the roster writes no roster and still installs. The last harness is refused before any write; an unknown name is `harness add`'s usage error (AC5.5).
- Output: the removal line, then the install's `[prune]` and `[warn]` lines, one per kept file. A kept file leaves the ledger, as any orphan does.
- After the install, a harness folder holding no file or link is removed, empty subfolders included; otherwise one line says it stays and names what is in it.
- A harness with no folder gets one line naming the kept `kimi_code_home()` path (AC5.4).
- The prune retracts a shared file instead of comparing its digest: for `.claude/settings.json` it removes the dadaia hook entries (`_is_dadaia_hook_entry`) and the env keys, deletes the file only when nothing remains, and keeps an unparseable one with `[warn]` (AC5.3). The env keys have one list, read by the merge and the retraction.
- The verb is named in `--help`, the four documents and `dd-cli-library` (AC5.6; `llms-full.txt` from `scripts/llms_full.py`). `positioning.md`, `CONTEXT-MAP.md` and the harness atoms describe `add` and `list` and stay true; the release's memory pass adds `remove`.

RED: `test_harness.py`, remove each registered harness from a two-harness workspace; a `settings.json` with an operator key and hook; a hand-edited projection; an operator file in the folder; the last harness.

Deletes: the stale "absent profile means all-four" comment in `public_assets.py`.

## Job 6 — FR2, `specs init` commits on the tree that holds the specs

Owner: `dd-sw-engineer-sr`.

Results:

- `_enter_work_branch` is one path returning the branch to commit on, run before any write or move: not a git root, none; a linked worktree (`is_worktree_gitfile`), its checked-out branch (AC2.1); else the work branch, switched to or cut.
- A cut starts at the first of `origin/<work>`, integration, `origin/<integration>`, HEAD whose tree holds `specs/`; with none, the present order (AC2.4).
- Every refusal is judged before the switch (AC2.6): an existing work branch without `specs/` while HEAD holds it (one `Agent action:` to merge, then rerun); the destination commit's constitution through `state(target, text)` when the verb will leave HEAD; a switch git refuses (one fix line). No switch back and no rollback.
- Then write, commit `ONBOARDING` paths whenever they differ, and only then exit 1 on a refused repair (AC2.2, AC2.3). The commit subject stays. The verb never pushes.
- `gitflow_fix` loses its separate commit act: one act, run `specs init --specs-dir <specs>`, which commits `<specs>/constitution.md`. `test_doctor.py`'s asserts on that line hold.
- `baseline`: one integration run, `specs init` then `context baseline` against a bare origin, publishes the work branch; its docstring and `context-management.md` stop saying the anchor is off every branch.
- The `--help` text, `docs/cli.md`, `llms-full.txt`, `docs/quickstart.md` with its byte-equal fixture, `docs/getting-started.md` and `README.md` say when it commits, wherever they say otherwise.
- Memory: `specs-migration.md` (cut, commit, `baseline` and `GITFLOW-1` bullets), `spec-context-project.md`, `context-management.md`.

Writes: `dadaia_workspace/cli/commands/specs.py`, `dadaia_workspace/infrastructure/git_subprocess.py`, `dadaia_workspace/features/spec_context/service.py`, `tests/cli/commands/test_specs.py`, `tests/features/spec_context/test_service__context_baseline.py`, `tests/fixtures/quickstart.md`, the three atoms and the documents above.

RED: the five cases of AC2.5 as one parametrized test, plus the refusals of AC2.6, in `test_specs.py`.

Asserts that move (the SPEC names both):

- `test_init_with_the_work_branch_present_cuts_and_commits_nothing`: HEAD now advances by the commit.
- `test_init_leaves_a_canonical_tree_on_another_branch_where_it_is`: the verb now ends on the work branch.

Deletes: the present-branch early return, the `cut` flag and its `if cut:` guard, the order blind to `specs/`, the second act of `gitflow_fix`.

## Job 7 — FR7, the journey starts from 0.5.0

Owner: `dd-sw-engineer-sr`.

Results:

- `tests/fixtures/workspace-0.5.0.tar.gz`, built once with `uvx --from dadaia-workspace==0.5.0` under a neutral `/tmp` folder and an isolated `HOME`: `init --harness claude --repo`, `specs init`, one atom valid under today's `LINT-1`, authored `ARCHITECTURE.md` and `QUALITY.md`, then 0.5.0's `memory.py catalog generate`, so the generated page is the one pending file. Context and slug are `green`. It leaves out `.venv`, `.dadaia/agentic` (restaged by `init`), `.dadaia/tmp` and `*.sample` hooks.
- An archive, not a plain tree. Trial build: archive 1 file, 236 KB, 318 entries. Plain tree without the project's git: 157 files and links (138 files, 630 KB, 52 of them `.py` that ruff would judge under `tests/`), with `.dadaia`, `.claude` and `AGENTS.md` to rename against the repo's own guards.
- The push gate skips a binary, so the job judges the content: it unpacks into a scratch repo, adds the project's `git log -p`, commits, and runs `ci push-gate-check` over that range with the workspace's denylist. The reviewer repeats it.
- `.gitattributes`, after `/tests/** text eol=lf`: `/tests/fixtures/*.tar.gz binary`. The module states the command and the sha256 (AC7.1).
- The journey: unpack (`filter="data"`), `init up` on this wheel in place of `init --repo`, then the upgrade to the next label it already runs, then `doctor` (AC7.2), then the `SPECS-BEHIND` fix as printed in place of the hand-typed `specs init`, then the asserts of AC7.3.
- The second `init` is what makes AC7.2 hold. Trial on 2026-12-30: a venv-less 0.5.0 workspace reads as an install, not an upgrade, so one `init` leaves hooks untouched and `doctor` exits 1 with two `HOOKS-DRIFT-1`. After the upgrade label it exited 0.
- The refresh changes the tree (9 files in the trial), so "HEAD moves one commit" holds. `init --repo` stays covered by the quickstart test.
- E2E time: no venv build added. Two local runs, 1-minute load 2.4 to 2.6: `init --repo` 9.5 and 11.0 s, `init` over the unpacked workspace 9.7 and 10.4 s; the added `doctor` 1.5 s. Expected change about +1 to +2 s. The PR states the job's time (AC7.4).

Writes: the fixture, `.gitattributes`, `tests/e2e/test_onboarding_journey.py`.

RED: the rebuilt journey; with Job 6 reverted it fails on the commit asserts.

Asserts that move: none. `env.bare("green")` leaves as arrangement.

Deletes: the fresh `--repo` birth of the journey and its `green` bare repo.
