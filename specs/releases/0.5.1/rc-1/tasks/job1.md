# Job 1 — fewer verdict fields, one eval harness, two review sentences (FR1, FR2, FR3)

**Status:** Approved

| task | who | AC | `W:` | owner test | outcome |
|---|---|---|---|---|---|
| J1.T1 | sr | AC1.1, AC1.2 | `tests/public/skills/dd_handoff_emitter/scripts/test_verdict.py` | `tests/public/skills/dd_handoff_emitter/scripts/test_verdict.py` | RED: omitted `artifact` and `metrics` accepted; INFO without `fix_recommendation` accepted |
| J1.T2 | jr | AC1.1, AC1.2 | `dadaia_workspace/public/skills/dd-handoff-emitter/scripts/verdict.py` `dadaia_workspace/public/schemas/handoff-v1.schema.json` | `tests/public/skills/dd_handoff_emitter/scripts/test_verdict.py` | defaults before `**body`; fix required only when severity is not INFO |
| J1.T3 | sr | AC2.1 | `tests/e2e/test_evals_scripts.py` `tests/e2e/test_evals_render.py` | `tests/e2e/test_evals_scripts.py` | RED: one-harness table; Codex tests removed on the operator's order |
| J1.T4 | jr | AC2.1, AC2.2 | `.github/workflows/eval.yml` `evals/scripts/compare.py` `evals/scripts/preflight.py` `evals/scripts/render.py` `evals/RESEED.md` | `tests/e2e/test_evals_scripts.py` | cron, Codex rows, Codex step, trust flags and `render.py` deleted |
| J1.T5 | jr | AC3.1, AC3.2 | `dadaia_workspace/public/skills/dd-code-review/SKILL.md` `dadaia_workspace/public/skills/dd-release-definition/SKILL.md` | no test: law text | wording cap; INFO needs no fix; grill lists the operator acts |

Job 1 opens only after the two U+2028 hotfix lanes land and the `wt-rc` is synced (PLAN section 3). Order: T1, T2; then T3, T4; T5 beside. PLAN sections 1, 4 and 5 hold the design. Each task's Definition of done is `python scripts/ci.py job` plus the test files named in its row. Never the full CI line.

## J1.T1, J1.T2

`test_verdict.py:997-1003` (a LOW finding without a fix is refused) stays untouched. The schema keeps `artifact` and `metrics` required: `verdict.py` supplies `{"type": "other"}` and `{}` only when stdin omits them. The INFO rule is an `if`/`then` on the finding item, so the refusal text and path are unchanged.

## J1.T3

The commit body quotes the operator's words, "Aprovo e aceito a ADR 0285 (Recomendado)", and lists each removed test and moved assert of PLAN section 5 by `path:line`. Tests that only swap the literal `codex` for `claude-code` keep their expectations.

## J1.T4

- Keep the `harness` matrix dimension, `gate.py`, `scan.py` and `scripts/guards/repo.py`.
- `RESEED.md` is rewritten for `CLAUDE_CODE_OAUTH_TOKEN`; check the command against the live CLI before writing it. The file name stays: the preflight message and its test name it.
- Run `python scripts/guards/run.py` and `--planted`.

## J1.T5

- `dd-code-review` §4a: "A wording error in a ledger record that changes no fact, classification, `expected`, `caused_by` or label is at most LOW."
- `dd-code-review` §5: the fix direction is required on every finding but INFO.
- `dd-release-definition` §3: "The grill closes by listing the operator acts the candidate will need, one question each, in the same sitting."
