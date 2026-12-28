---
slug: QUALITY
title: quality-assurance
tldr: The measured quality principles, the test architecture (tiers, flake and quarantine policy) and the CI gate set with its slop ratchets.
summary: How this repository tests itself - the size tiers and their timeouts, the hermetic suite, the quarantine lane, the CI jobs and the guards that refuse slop.
tags: [testing, pytest, ci, quality, test-architecture, flake, quarantine, privacy]
---

## Principles

### P-21 · We give every test a size tier with an enforced timeout applied at collection.
Measured by: the guard `tier-timeout` (`python scripts/guards/run.py`), red when a tier's timeout or its Windows or coverage factor changes.
Rationale: a test needing more time than its tier is mis-tiered.

### P-22 · We gate quarantine on a registered bug: a `quarantine` mark without `bug=` refuses collection actionably, and every gating selector excludes the lane.
Measured by: the guard `quarantine-needs-bug`, red when a bare mark is collected and on a pytest selector of `.github/workflows` or `scripts/ci.py` that keeps the lane.
Rationale: the registered id is what makes the lane temporary.

### P-23 · We ratchet private-symbol imports in `tests/**` downward only; a per-statement `# allow-private-import: <reason>` marker is the sole exception.
Measured by: the guard `private-import-ratchet`; its two ceilings, statements and files, live in `scripts/guards/suite.py`.
Rationale: a test reaching into a private symbol turns a safe refactor red.

### P-28 · We keep the pytest marker set closed and single-sourced: `pyproject.toml`'s `markers` is the one list.
Measured by: `pytest --collect-only -q`, which `--strict-markers` in `pyproject.toml`'s `addopts` turns red on any mark absent from the list.
Rationale: a mark outside the list is a silent exclusion lane.

### P-33 · We call a model API from one workflow of this repository, `.github/workflows/eval.yml`, and only on `workflow_dispatch`; the rule never binds a user's CI.
Measured by: the guard `no-model-api-in-ci`, red on a model call or model secret in any other workflow, and in `eval.yml` on a secret read outside a job's `env` or a publication the secret scan does not precede. It admits a `schedule` trigger too, so that absence is read in the workflow's `on:`.
Rationale: a model call on a PR path fails closed without the paid key and exposes it.

## Test architecture

- A test has one of three sizes: `small` (10 s: no process, no real git), `medium` (60 s: reaches a process or real git) or `e2e` (120 s: a journey in `tests/e2e/**` naming its `Owner:`). Windows triples the time and coverage doubles it; a test's own `@pytest.mark.timeout` wins.
- `small` or `medium` is read from what the test reaches, never from its folder; a small test that starts a process fails (`small-spawns-no-process`).
- `tests/<p>/test_<m>.py` mirrors `dadaia_workspace/<p>/<m>.py`, and `tests/scripts/` mirrors `scripts/`; a second file for a module is `test_<m>__<topic>.py` (`tests-mirror-the-package`).
- The suite is hermetic: every test starts in an empty directory, resolves no real workspace, and builds no real workspace venv in its own process.
- Every CLI or hook subprocess a test spawns imports the checkout under test, never the venv's installed package.
- The guards read git-tracked files only, so a scratch file another process writes never turns one red.
- Output naming a foreign Spec Context enters evidence only through `--redact` (`dadaia doctor`, `dadaia context list`, `dadaia context show`).
- `flaky` marks a pass-and-fail on identical code and still gates; `quarantine` leaves every gating selector (P-22).
- Each Linux test, lint and typecheck job has a wall-clock budget, set by ADR 0284; growth past it is a budget breach, judged by `dd-code-reviewer` from the CI job durations. The Windows and macOS legs carry no budget.
- Scaffolding (a seam RED, a refactor pin, a bug reproduction) is versioned in `tests/tmp/<job>/` (a hotfix: `<bug-id>`; a change lane: `<slug>`) and collected while the work is open; the merge refuses while git tracks a file there, so each test moves into its contract's home first.
- `scripts/mutate.py` is optional review evidence: no gate and no test reads its score, and it never authorizes a deletion (ADR 0249).

## Gates

- A push runs the Linux jobs: lint (ruff, `lint-imports`), mypy `--strict`, the guards (plain and `--planted`), the small tier, coverage with a floor of 80%, the medium tier, E2E, repo hygiene and `dadaia doctor` over the checked-out tree. `scripts/ci.py <job>` runs each one locally.
- A PR to `develop` or `main` adds an import smoke, the small tier and the coverage run on Windows and macOS, the PR title check, `pr-source-guard` and gitleaks. Every PR job is a required check listed in `.github/required-checks.json` (`required-checks-listed`).
- Push triggers are `main`, `develop`, `feature/**` and `wt/**`; the guard `ci-triggers-gitflow` refuses a trigger that drifts from the constitution's `gitflow:` block.
- `release.yml` runs the Linux jobs of `ci.yml` again before it builds, and builds only when they pass.
- `pr-source-guard` admits into `main` only the integration branch and the release-please branch, and into `develop` only a work branch or a Dependabot branch; the roles come from the base branch's constitution, never from the PR.
- Tool caches stay out of the tree from any cwd: pytest writes none, Hypothesis writes to a temp directory with no example database, and the env projected for Claude Code and Codex sends ruff and mypy to `.dadaia/tmp/<tool>-cache` (`tests/infrastructure/test_runtime_config__tool_caches_stay_in_the_tmp_zone.py`).
- The `repo-hygiene` job refuses `.claude`, `.agents`, `.codex`, `.dadaia`, `Makefile` or `test-results` at the repo root, tracked or not; `dadaia doctor` reports a nested `.dadaia/` at any depth of an ALIVE repo.
- Memory that cites a dead `dadaia <verb>` or path is a `dadaia doctor` WARNING (`MEM-DRIFT-2`), never a red build. The one exception is `ARCHITECTURE.md`'s features package map: the guard `features-map-matches-architecture` fails while it and the tracked feature packages disagree.
- A doctor fix line is proven by running it: a test plants the finding, runs the printed fix and requires the rule to fall silent (`tests/cli/commands/test_doctor.py` for the specs rules, `tests/cli/commands/test_doctor__workspace_fix_lines_clear_their_finding.py` for the workspace rules).
- No package code types a `fix:`, `Agent action:` or `Operator action:` label by hand: the shared fix-line producer spells them, and the pre-push hook holds one exempt line (`tests/core/test_cli_line.py`).
- Every `ci.yml` checkout fetches full history (`ci-checkout-history`), as do `release.yml`'s build and `secret-scan.yml`.

The slop guards of `scripts/guards/slop.py`, each named as `run.py` prints it:

- `v32`: no comment or docstring in `dadaia_workspace/`, `tests/` or `scripts/` cites a governance id (requirement, ADR, task, candidate, review, audit) or an id of the bug and backlog ledgers, archives included.
- `v37`: a function or constant has one home in the package.
- `v38`: the package deletes files only in `features/spec_context/sweep.py`; each other deleter is a row keyed to the test that pins its delete, and outside the skill scripts no row is ever added.
- `v40`: a JSONL ledger is read through the one reader, never line by line. `v41`: a text-mode subprocess call names its encoding.
- `ignore-cap`: the import contracts suppress no layering edge.
- `no-size-pin`: no test or script pins a file's line or byte count (ADR 0143).

The derived docs are held by `tests/contract/test_docs_derived_from_memory.py`:

- `llms.txt` names every `docs/*.md` page and links `llms-full.txt`; README links are absolute; README, `llms.txt` and `pyproject.toml` share one tagline; no doc cites a dead verb or path.
- `docs/cli.md` and `llms-full.txt` equal their generators' output: `dadaia help tree` and `python scripts/llms_full.py`.
- `pyproject.toml` declares the five PyPI links and the README names every PyPI keyword; the README's agent section opens with at most five lines.
- `docs/index.md` and `docs/quickstart.md` name `init --from`, and the index promises no `pip install`; `tests/e2e/test_onboarding_journey.py` runs the quickstart's first three shell blocks as printed, but for `REPO_URL` and the wheel `uvx` installs.

<!-- dadaia:fixed slop-tests -->
### Slop — tests (fixed)
- A test follows the root `AGENTS.md` map §1 test basics; an own module is tested through its interface.
- A test name states current behavior; a tombstone is a test of an absence (removal: root map §1).
- Detection: `dd-code-review` SLOP.md S3.
<!-- /dadaia:fixed slop-tests -->
