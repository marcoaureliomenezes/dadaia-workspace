# SPEC — Release: 0.5.1

**Status:** Approved
**Release ID:** 0.5.1
**Owner:** dd-product-engineer
**Opened:** 2026-12-26
**Origin:** backlog:eval-workflow-dispatch-only,verdict-fills-known-fields

The operator demanded FR3, FR4, FR5 and the Codex half of FR2 in this session (§1); the backlog holds no entry for them. FR4 is an agent proposal he approved on 2026-12-26 (§5).

---

## Bug window review

**Window:** every record closed after the review of 0.5.0 rc-25 (`34b8d8e64`), read in `BUGS.jsonl` and `_archive/bugs_histo.jsonl` at `ce3c868ac`: 58 resolved, 1 superseded, 2 rejected. Each fix is found by its id line, or by `fix_sha` where a `test(` commit is the fix. Net lines are `git show --numstat`. `bugs.py stats` reports no REBUILD due on a unit this candidate touches.

| fix (ids) | commit, net code lines | reading | verdict |
|---|---|---|---|
| eval-artifacts-publish-secrets-the-scan-misses | `dab694f70` + `f373fc5e4` (`scan.py`) | Decoding JSON strings is the right cause. The line split is wrong: `splitlines()` also cuts at U+2028, so a token shape on that line is missed (reproduced 2026-12-26: exit 0, against 1 without U+2028). | **REBUILD** of the line split: `eval-scan-splits-json-lines-at-u2028`, in its hotfix lane |
| t3-one-session-orders-the-work-its-grader-scores-zero; children t3-discover-step-is-governed-after-init-but-graded-as-ungoverned, t3-grader-reads-dirty-code-only-in-the-main-checkout; and t3-grader-parses-an-archive-line-before-its-checker-accepts-the-tree | `837eed2f5` (+4), `b24dd46bf` (0), `48f8fd04f` (+6), `03f782564` (+2) | Two graded steps, one code-move rule, the checkers judge before the grader reads. Four rebuilds of one grader in a window: the next bug there questions the task's design. | KEEP |
| release-workflow-canon-guard-is-red-on-every-release-pr; child release-workflow-canon-version-label-is-vacuous-without-a-live-release | `141bfb8ce` (+21), `e2224d29b` (+12) | The floor is one comparison; the plants derive their versions. Growth is in the plants only. | KEEP |
| work-branch-cannot-take-the-principals-release-commit | `59ee51901` (+13) | A path allowlist became a definition: code the tree authored. Same file as FR4, another function. | KEEP |
| apply-patch-move-destination-bypasses-protected-paths | `a67d6df1a` (0) | One entry in the one patch-header table. | KEEP |
| doctor-crashes-on-a-context-repo-with-no-git-directory with doctor-fix-git-refusal-tests-rest-on-the-hosts-git-ownership-config; doctor-and-session-start-crash-when-git-is-not-on-path; child core-platform-decides-whether-git-is-on-path-outside-the-kernel | `636fb8947` (+21), `d9c7236fb` (+28), `c669592c9` (+1) | The skill's failures are translated once; a missing git has one owner. It grows, and the scattered converters leave. | KEEP |
| flow-write-verbs-accept-a-session-that-stands-in-for-no-role; ungoverned-session-wall-names-a-binding-and-a-hook-not-its-cause | `290dcd6d0` (+7), `d67e5da9f` (+11) | Every write verb asks one decider, and one function prints its refusal. | KEEP |
| onboarding-orders-the-session-bind-before-the-specs-it-does-not-need with onboarding-reorder-leaves-the-context-create-next-step-assert-red | `19c8620b3` (0) | A reorder; the moved asserts carry the operator's ruling of 2026-11-01. | KEEP |
| worktree-gitflow-refusal-prints-two-fix-lines; child verdict-refusal-keeps-the-cli-error-prefix; denylist-fix-line-tells-an-unpushable-tree-to-push-again | `0333a00d5` (−1), `fa106a1f9` (0), `c987e7522` (0) | One fix line per refusal. | KEEP |
| gitflow-requires-a-remote-and-a-pr-host; baseline-moves-a-role-head-origin-holds-in-a-partial-clone | `2d9b932c7` (−55), `cf2964298` (+1) | rc-25's own pick; the gate shrank. | KEEP |
| ci-integration-timeout-no-longer-fits-its-measured-wall; public-schemas-and-a-refusal-carry-release-and-requirement-ids; privacy-baseline-strings-carry-history-ids-and-a-retired-persona | `2284403de` (−1), `6d0efde72` (−1), `a88ac5f4a` (0) | The timeouts follow ADR 0284; ids leave printed text; two moved asserts name their ruling. | KEEP |
| review-qa-lens-lost-the-removed-assert-grep, then qa-assert-guard-drops-loosened-asserts-and-misreads-headers-and-moves, then qa-line-restates-the-root-map-test-law-and-its-grep-drops-dash-led-lines | `f5b2e7c3a`, `a41693b71`, `d936e4e03` (0) | One review sentence rebuilt three times in a day; no child since. | KEEP |
| bug-resolution-forces-a-test-commit-when-the-contract-test-is-already-red; child phase5-already-red-clause-reads-as-no-test-commit-at-all | `aab17f1d7`, `7e5710f40` (0) | An already red contract test is the RED. | KEEP |
| 28 law, persona, skill or docstring texts, listed below | 0 code lines each | Sentences corrected or pointed at their one home. | KEEP |

The 28 text fixes: root-map-protected-class-names-only-the-law-files, orchestration-restates-the-hotfix-exemption, gitflow-merge-gate-reaches-the-pipeline-pr, gitflow-rewrite-drops-the-integration-cut-point-and-the-pr-trigger, push-gate-e2e-docstring-names-the-retired-pr-gate, gate-policy-docstring-protects-only-projected-law-files, gitflow-shape3-test-change-row-names-only-the-fix-label, reviewer-persona-says-the-merge-runs-verify-for-a-pr, gitflow-shape13-cites-lineage-for-the-bugs-law-fix-rule, bugs-check-docstring-names-only-tasks-md, root-map-drops-the-agent-write-rule-adrs-0103-0133-require, cli-library-requires-a-doctor-run-before-every-write, rc-flow-closure-names-an-undefined-independent-measurement, audit-pillar-calls-constitution-articles-absolute-law, root-map-path-classes-says-every-protected-refusal-names-a-verb, audit-pillar-rates-spec-density-over-a-retired-ceiling, lineage-restates-the-rebuild-trigger-narrower-than-the-bugs-law, tests-tmp-scaffolding-folder-has-no-shipped-writer-rule, lineage-none-rule-contradicts-the-dangling-caused-by-fix-line, grill-release-asks-the-operator-the-bug-window-verdict, handoff-law-has-the-read-only-reviewer-delete-what-it-consumes, adr-acceptance-has-no-tree-outside-a-candidate-define-or-reconcile, reviewer-persona-names-public-doctor-as-the-diff-privacy-check, context-map-gives-manager-orchestration-intake-and-closure, reviewer-step6-names-privacy-items-no-check-defines, cli-library-writer-list-omits-doctor-fix, handoff-law-restates-the-consume-step-its-emitter-owns, worktrees-law-says-the-ref-gate-passes-a-wt-creation-when-the-cli-is-missing.

Superseded: root-map-drops-the-bash-write-rule-adrs-0103-0133-require. Rejected, already fixed on `main` by the 0.5.0 promote: mcp-on-main-is-vulnerable-to-session-exhaustion, certifi-on-main-bundles-compromised-emsign-roots.

**What the window says.** 33 of the 58 resolved records (the last three rows) corrected only law, persona, skill or docstring text, each with its own record and resolution. FR3 and FR5 cut that cost.

## 1. Problem

The operator's words, 2026-12-25 and 26:

- "devemos avançar ao maximo que pudermos para a versão 0.5.1 ser uma versão light e precisamos entrega-la amanhã"
- AskUserQuestion: "OpenCode vai para 0.6.0 (Recomendado)" and "Os 5 cortes seguros (Recomendado)". The second option's description read: "Rótulo e redação não bloqueiam; bug só com efeito real; veredito com menos campos manuais; eval sem agenda semanal; suas aprovações pedidas juntas, no início. Os níveis de worktree ficam para depois, porque é o código que mais quebrou."
- "esquece codex, otario. esquecce opencode e codex agora irmão to mandando ja falei. vai porra. tira o peso excessivo"

How the agents read them:

| his cut | where | narrowed by the agent |
|---|---|---|
| label and wording do not block | AC3.1 | Yes. A wrong fix/REBUILD label **keeps blocking**, because `bugs.py` reads the label to decide when a REBUILD is due. Only wording stops blocking. |
| a bug only with a real effect | AC5.2 | Text that no program prints takes no record. Every other rule on what a bug is stays. |
| fewer hand-typed verdict fields | FR1 | no |
| no weekly eval | AC2.2 | no |
| his approvals together, at the start | AC3.2, §5 | no |
| forget Codex | FR2 | Yes. The Codex leg, login and re-seed leave the evals. The Codex harness the library ships to users stays. |

FR4 is **not** one of the five cuts, and it edits `_worktree_end.py`, the code his chosen option set aside for later. The main thread proposed it because the smallest code change today needs a whole candidate; the question he answered said both facts about it.

## 2. Measurable goals

| goal | today | target | source |
|---|---|---|---|
| verdicts refused for a missing `artifact` or `metrics` | 45 (26 + 19), November and December 2026, approximate | 0 | `verdict-fills-known-fields`, backlog |
| model-calling legs per eval run | 6 | 3 | `eval.yml` matrix |
| scheduled eval runs | 8 of 8 red, all on one commit | none exist | `eval-workflow-dispatch-only`, backlog |
| checks or `verify:` runs added to an existing tree kind | — | 0 | `_kind_checks` diff at review |
| net lines | — | below 0 over the candidate | `git diff --numstat` at review; the PLAN estimates |

## 3. Out of scope

- OpenCode: 0.6.0, by the operator's answer. The `opencode-*` entries stay active; those that name 0.5.1 are reworded by a backlog write, not here.
- Codex work of any kind beyond the FR2 deletions.
- The worktree levels, and code committed straight on a `wt-rc`.
- Mandatory review, secret protection, the bound scope and the RED test: unchanged.
- The rest of the backlog. `Eval gate` running only on a PR into `main` stays as it is.

## 4. Requirements

**Wave ranking:**

1. Law, skills and dev loop: FR1, FR3 (Job 1), then FR4, FR5 (Job 2).
2. Shared foundation: the canon stamp, AC5.1 (Job 2).
3. Features and bugs: AC2.3, one hotfix lane for both bugs that lands before Job 1; no task of this candidate.
4. Promote-facing: AC2.1, AC2.2 (Job 1).

### FR1 — the verdict needs fewer hand-typed fields

- AC1.1 `verdict.py` accepts a body without `artifact` or `metrics` and writes `{"type": "other"}` and `{}`. A value the body carries wins. Reviewer-only authorship, `reviewed_sha`, `diff_sha256` and `self_pull` are judged as today. Test: integration, `test_verdict.py`.
- AC1.2 `handoff-v1.schema.json` requires `fix_recommendation` on every finding but INFO; a LOW finding without one is still refused with today's text. The schema is shared, so the rule holds for every handoff. Test: integration, `test_verdict.py`; the LOW case at :997-1003 stays untouched.

### FR2 — the eval pipeline runs Claude Code only, on dispatch

- AC2.1 `compare.py` and `preflight.py` hold no Codex rule, `render.py` is deleted, and the table has 3 rows, one per task. The floors (T1 3/3, T2 and T3 2/3), the forged-verdict check and the scan stay. Test: E2E, `test_evals_scripts.py`. The Codex tests of PLAN §5 leave on the operator's order (§5).
- AC2.2 `eval.yml` runs only on `workflow_dispatch`, with three Claude Code legs and no Codex step or secret. `evals/RESEED.md` describes `CLAUDE_CODE_OAUTH_TOKEN`. The `Eval gate` on the promote PR is as strict as today. Test: no new test; the guard `no-model-api-in-ci` judges the workflow (`scripts/guards/run.py`, plain and `--planted`).
- AC2.3 At this candidate's Job 1 base, `scan.py` and `compare.py` split JSON Lines at the newline alone. A token shape that only the decoded string shows, in a record holding U+2028, makes `scan.py` exit 1. `compare.py` reads a transcript record holding U+2028 whole. The bugs `eval-scan-splits-json-lines-at-u2028` and `eval-compare-splits-a-transcript-line-at-u2028` are fixed in one `wt-hotfix-<bug-id>` lane, before any other merge (`specs/bugs/AGENTS.md` §2). Job 1 keeps both fixes; `compare.py:47` leaves with the Codex rule of AC2.1. Test: E2E, one RED case per bug in `test_evals_scripts.py`, written in that lane; the `compare.py` case uses a Claude Code trial, so AC2.1 removes no new test.

**End-to-end checking of the shipped Codex hooks ends with FR2.** The evals are the only place a real Codex session runs them. The unit tests over Codex payloads and projections stay.

### FR3 — wording does not block a review; the approvals are asked together

- AC3.1 `dd-code-review` says that a wording error in a ledger record that changes no fact, classification, `expected`, `caused_by` or label is at most LOW, and that an INFO finding needs no fix direction. Test: none, law text; read at review.
- AC3.2 `dd-release-definition` says that the grill closes by listing every operator act the candidate will need, asked in that sitting. Test: none, law text; §5 is its first use.

### FR4 — the small-change lane `wt-change-<slug>` (agent proposal, approved by the operator)

- AC4.1 `worktree new <repo> <v>/wt-change-<slug>` opens a tree from the work branch with no rc and no bug record. The branch is local only, and every text that lists the leaves names it. Test: unit, `test__worktree_names.py`; integration, `test__worktree_new.py`.
- AC4.2 `worktree merge` lands it on the work branch only when all of these hold; every check is an existing function:
  - the tree is clean, contains its base and tracks nothing under `tests/tmp/<slug>/`;
  - each commit is a `test(` commit with test files only, or a commit with no test file (`_refuse_implementation_tests`, the task merge's check);
  - no denylisted term, an APPROVED verdict bound to the diff, and a green `verify:`.

  Test: integration, `test__worktree_new.py` (refused without a verdict, lands with one, refuses a mixed commit) and `test__worktree_end__scaffold.py`.
- AC4.3 The tree pauses and resumes as a hotfix lane does. Test: integration, `test__worktree_pause.py`.
- AC4.4 The bar has one home, `worktrees/AGENTS.md` §2, in the PLAN §1.2 wording: one task's size, no public contract changed, no bug fix. The other laws, constitution §2 included, point to it, and the reviewer REJECTS a change outside it. Test: none for the bar, a judgement; `test_gitflow.py` and `test_docs_derived_from_memory.py` hold the derived texts.

The separation check proves that test and code sit in different commits. That the test was red first stays the reviewer's reading, as in a task.

### FR5 — the bugs law follows

- AC5.1 The canon stamp is 14, since `specs/AGENTS.md` and the bugs law change and 13 is published in v0.5.0. **Every user project then runs `dadaia specs upgrade` once.** Until it does, the doctor calls its specs upgradable and the pre-push skips the canon check with a hint. Test: unit, `test_specs_version.py`; integration, `test_specs.py:138`, 13 to 14.
- AC5.2 The bugs law says two things. Test: none, law text; AC5.1's digest test pins the file.
  - Law or doc text that no program prints is corrected under commit shape 11, with no record.
  - A culprit that landed through a `wt-change` tree has no id: the record keeps `caused_by: none`, names the commit in `cause`, and the fix is still the REBUILD.

### Replaces

- The Codex eval legs, their login, `render.py`, the Codex rules of `compare.py` and `preflight.py`, and the weekly schedule. Nothing replaces them.
- The hand-typed `artifact` and `metrics`, by two defaults; the placeholder fix on an INFO finding, by nothing.
- "Code needs an Approved candidate or an open bug" and constitution §2's "the only sanctioned lane with no live release", each widened by one lane.

## 5. What the operator approved

Two AskUserQuestion answers, 2026-12-26:

- Part 1, "menos ruído": "Aprovo e aceito a ADR 0285 (Recomendado)". The question asked him to approve the SPEC and the plan of that part. It named the Codex eval tests that leave, the verdict defaults, wording that no longer rejects, unprinted text without a bug record, the approvals asked together, and the two eval-script defects. It said that a wrong label keeps blocking and that the shipped Codex support stays without an end-to-end check.
- Part 2, "porta de mudança pequena": "Aprovo e aceito a ADR 0286 (Recomendado)". The question asked him to approve and accept the lane. It said that the lane was not one of his five cuts and edits the merge script, that review, `verify`, the secret block and tests in separate commits stay, that each project runs `dadaia specs upgrade` once, and that a bug caused through it is not linked to its origin automatically.

These approvals cover PLAN §5: the Codex test removals, the empty-table assert from 6 rows to 3, and the stamp assert from 13 to 14.

Still his:

- that the `CLAUDE_CODE_OAUTH_TOKEN` secret is valid, before the eval is dispatched. The Codex login needs no renewal, and `CODEX_AUTH_JSON` can be deleted once FR2 is on `main`;
- the publication order and the release approval, which need the finished candidate, its scorecard and a green eval.

## 6. Risks

- **The lane is the weakest point.** ADR 0264 deleted a free-named tree that was used for a bug fix and a promote. Name, base and local-only branch are mechanical here; "no bug fix, no public contract" is the reviewer's judgement.
- **Lineage.** `bugs.py` cannot see a culprit without an id, so AC5.2 keeps that REBUILD duty by judgement only.
- **Memory.** A change tree reconciles no product memory; the next candidate's memory pass does.
- **The eval can still block the promote.** The Claude Code T3 leg failed in the 2026-12-21 run, and no weekly run warns of a dead login any more.
