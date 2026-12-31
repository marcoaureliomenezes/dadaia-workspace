# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Versioning note (SPEC v0.4.2 FR13 — the PyPI lineage is the only version axis)

ADR R2 (v0.4.2) retires the two-axis split between "package version" and "internal
spec-release id": the **published PyPI lineage is the only axis this project tracks**,
and the release id *is* the minted version (this release is `v0.4.2`, minting package
version `0.4.2`). Measured directly against the package index at implementation time
(`https://pypi.org/pypi/dadaia-workspace/json`, captured
2026-08-16T17:32:59Z — evidence:
`.dadaia/tmp/software-engineer/20260816/t-042-16-pypi-versions.json`): **13 versions are
published**, `0.1.0` through `0.4.1`; `0.4.2` is not yet published — it is minted at this
release's ship.

The headings below from **`[0.9.0]` down through `[0.5.0]`** (inclusive of the three
`[Unreleased] — spec release vX` sections nested among them) were **minted internally
and never published to PyPI** — kept exactly as written, never renamed, renumbered or
removed, mapped here to the internal spec-release id each one documents:

| CHANGELOG heading | Internal spec-release id |
|---|---|
| `[0.9.0]` — 2026-08-15 | `v0.12.0` ("backlog-tooling-single-source") |
| `[0.8.0]` — 2026-08-15 | `v0.11.0` ("scan-v2") |
| `[0.7.1]` — 2026-08-15 | hotfix (Arm B, `hotfix/0.7.1`) — hotfixes mint no spec-release id, by design |
| `[0.7.0]` — 2026-08-15 | `v0.10.0` (`dd-lifecycle-skills-family`) |
| `[0.6.0]` — 2026-08-14 | `v0.9.0` (`push-range-denylist-scan`) |
| `[0.5.2]` — 2026-08-14 | hotfix (Arm B, `hotfix/v0.5.2`) — hotfixes mint no spec-release id, by design |
| `[0.5.1]` — 2026-08-14 | hotfix (Arm B, `hotfix/v0.5.1`) — hotfixes mint no spec-release id, by design |
| `[Unreleased] — spec release v0.7.0` | `v0.7.0` (self-named in its own heading) |
| `[Unreleased] — spec release v0.6.0` | `v0.6.0` (self-named in its own heading) |
| `[Unreleased] — spec release v0.5.0` | `v0.5.0` (self-named in its own heading) |
| `[0.5.0]` — Unreleased | `v0.3.0` (self-named in its own heading, "spec release v0.3.0") |

**From `0.4.2` onward, one `## [x.y.z]` section corresponds to exactly one published
package version** — no further internal spec-release id is minted under a
package-version-shaped heading; the `[0.4.2]` section for this release is added at ship.

**Known, separate gap — observed here, not reconciled by this preamble.** The same
package-index measurement shows further pre-existing discrepancies between the
CHANGELOG's `[0.1.x]` section headings and the real PyPI lineage — out of SPEC v0.4.2
FR13's scope (reconciling them would add/rename/backfill headings, which A13.2 forbids
for this task, so none is touched here):

- Three existing headings do not match any published version: `[0.1.24] — Unreleased`,
  `[0.1.7]` — 2026-06-13, and `[0.1.3]` — 2026-06-03 (PyPI's `0.1.x` lineage runs
  `0.1.0`, `0.1.1`, `0.1.2`, `0.1.4`, `0.1.5`, `0.1.6` — there is no published `0.1.3`,
  `0.1.7` or `0.1.24`).
- Ten published versions have no CHANGELOG section at all: `0.1.2`, `0.1.5`, `0.1.6`,
  `0.2.0`, `0.2.1`, `0.2.2`, `0.2.3`, `0.3.0`, `0.4.0`, `0.4.1`.

Left exactly as written; a future task can pick this up.

## [0.5.2](https://github.com/marcoaureliomenezes/dadaia-workspace/compare/v0.5.1...v0.5.2) (2026-12-31)


### Features

* `dadaia harness remove <name>` takes a harness out of a workspace and deletes only what the install recorded ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* `specs init` always ends on the work branch with its writes committed, and refuses before it switches ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* the first pass counts the photo page an older version generated as pending, with its own act ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* the workspace doctor prints one `SPECS-BEHIND` warning per live project whose specs tree is not current, with the act that brings it current ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))


### Bug Fixes

* `doctor --specs-dir` on a tree short of the canon prints one next step and judges nothing ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* `MEM-DRIFT-2` does not judge a path git ignores ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* `specs upgrade` prints its no-op line only on a current tree, and its dry run reports what the real run would refuse ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* a backlog tree merges the principal from the promote it holds, and the ship ledger keys a release by its id and release ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* a hook in `.claude/settings.json` is owned per command, so an install keeps the user's own command inside a group the library wires ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* the tmp expiry joins a folder into one entry only when no linked worktree lies below it ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))
* the writers under `specs/` refuse a link they would write through, and the doctor reports it as `TREE-9` with a fix line ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))


### Tests

* the E2E upgrade journey starts from a workspace the published 0.5.0 made ([ce81570](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/ce8157031dfc3c9be1014f8f364d84a230d10864))

## [0.5.1](https://github.com/marcoaureliomenezes/dadaia-workspace/compare/v0.5.0...v0.5.1) (2026-12-29)


### Features

* `release.py drift` prints the memory worklist per file (delete, update, thin, read, then add), and the memory record names every memory file ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))
* a backlog entry is a title, three lines, a date and a source ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))
* a light release: the lifecycle keeps one review per merge, one job gate and one memory pass per release; bug records, ADRs, audits and the scorecard are written on request ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))
* a rejection takes one of four classes, and a finding below HIGH ends at the merge; a verdict body may omit `artifact` and `metrics` ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))
* a task is a commit, one agent runs a job, and a candidate has one SPEC; a PLAN is the job graph and its result lists ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))
* the `wt-change-<slug>` lane lands a small change that needs no SPEC through one tree, one review and one merge; a ledger-only backlog lane merges without a verdict ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))
* the eval runs Claude Code only, on dispatch; one run is read at publication, and its scan withholds a token-shaped file while the leg's own secret still fails ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))


### Bug Fixes

* `worktree sync` keeps what a merge commit authored, and every worktree merge scans its range for denylisted terms ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))
* a forced hook install keeps the user's own hook, and the CI-secret guards run in the job gate ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))


### Refactoring

* one git hook: the reference-transaction ref gate and the pre-push canon scan leave; the fix line is a convention; the shape guards run in CI only ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))


### Documentation

* product memory rewritten against the code, from 303 KB to 190 KB ([4995e47](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/4995e4704469d85d98388be8fc8e1bcecdf4e43a))

## [0.5.0](https://github.com/marcoaureliomenezes/dadaia-workspace/compare/v0.4.7...v0.5.0) (2026-11-01)


### Features

* agent-behavior evals (T1 cold onboarding, T2 block-list bug, T3 two-step discovery) on harbor, with an eval workflow run on dispatch and weekly, and an eval deploy gate on PRs to main ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))
* bug lineage derived from git (caused_by by blame, REBUILD-due), terminal transitions as commits, and the agentic-set scorecard bar ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))
* governed onboarding: doctor and SessionStart print one next step (constitution, specs, bind, first pass, publish) with its one fix line, and a refused step shows its refusal ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))
* root canon and `.dadaiaignore` protected section; one deleter; one grammar owner and one text renderer ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))
* the reference-transaction ref gate beside the pre-push gate: a work-branch update must land on origin's sha, and a raw wt/* creation is the worktree runner's alone ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))
* the worktree hierarchy: rc, job, task, hotfix and backlog lanes with `dadaia worktree new|merge|sync|clean|pause|resume`, one job gate (verify) and one review verdict per merge ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))


### Bug Fixes

* dependency CVEs closed by removing certifi and mcp from the lock ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))
* doctor and SessionStart never crash on an unreadable repo, a skill refusal, an unreadable path or git off PATH ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))


### Refactoring

* one owner per fact: one fix-line producer, the skill kernel decides every host fact, a missing git is one refusal with one fix ([c4bd106](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/c4bd106d5d8014274bfef70e71211b6dcf27ad13))


### Continuous Integration

* the guards pass on the release PR and after the ship ([08243da](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/08243da6a62cc4db6571d50662f99c3246ed5c5e))
* the publish workflow is release.yml again (ADR 0026) ([#268](https://github.com/marcoaureliomenezes/dadaia-workspace/issues/268)) ([9941038](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/9941038c9642a5bc08ce3c904b45c2657b807f2f))

## [0.4.7](https://github.com/marcoaureliomenezes/dadaia-workspace/compare/v0.4.6...v0.4.7) (2026-09-23)


### Features

* dadaia-workspace 0.4.7 — one-line bootstrap, six harnesses, memory that cannot stack, release-please ([#262](https://github.com/marcoaureliomenezes/dadaia-workspace/issues/262)) ([b50f0c9](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/b50f0c971c3d711841de843ec7d506ce7c6aa65a))


### Bug Fixes

* the release-please release PR passes CI — version-free CLI digest, release heading sentinel, memory sources ([#266](https://github.com/marcoaureliomenezes/dadaia-workspace/issues/266)) ([e44712b](https://github.com/marcoaureliomenezes/dadaia-workspace/commit/e44712bf234fa2725468b5db4223336d6e969e60))

## 0.4.7 — candidate record (hand-written; the published section is written by release-please above)

Open-scope release (ADRs 0005–0009): version minted at birth from the PyPI lineage
(latest published `0.4.6` + 1 patch); each closed-scope candidate appends here.

### Candidate 1 — records tell the truth

#### Added
- `dadaia release archive <id> --shipped <sha> --pr <n> --next <M.m.p>`: the promote lane as one
  all-or-nothing verb — validates, sets `shipped` + `ARCHIVED`, moves to `_archive/<id>/`, appends
  the `releases_histo.jsonl` record, births `<next>`, runs `bugs archive`, prints the git `next:` lines.
- `features/specs/release_tree.py::validate_release_tree`: every `_RELEASE.json`, live and archived,
  validated and parsed (`RELEASE-TREE-STATE-MISSING|SCHEMA|PARSE|TS-ORDER|PHASE|ARCHIVED|TRIO`).
- `core/doctor_rules.py::Rule(codes, section, run, fix, fix_help)`: the one rule record and section
  scorer; `compliance(<section>): N/M <unit> canonical (P%)` lines and `compliance(total)`.
- `ledgers` section: `LEDGER-<NAME>-SCHEMA` over `decisions.jsonl`, `BACKLOG.json`, `BUGS.jsonl`,
  every `FINDINGS.jsonl` and the three `_histo.jsonl` (`features/specs/ledgers.py`, `schemas.py`).
- `histo-record-v1` `{id, ts, disposition, release, reason, summary, entry}` and the one terminal
  vocabulary `delivered resolved superseded deferred rejected` (`core/models/histo.py`).
- Bug `closed_at`: write-once, stamped by the four terminal transitions (`BugRecord._reach_terminal`);
  505 records back-filled from the ledger's commit dates.
- `TREE-5` covers `memory/AGENTS.md`: a scaffolded law file matching neither its source nor any
  shipped version is `copy-drift`.
- ADR `measured_by` resolvable pattern enforced by `decision-record-v1`; ADR 0004 accepted, 0010
  rewritten and accepted, 0005–0009 re-pointed to resolvable checks; P-02 `ADR: none`.

#### Changed
- `dadaia doctor` is the one compliance surface: sections `workspace`/`specs`/`ledgers`, one line
  `<CODE> <verdict> <message>` per finding, `--json`, exit 1 on any error-class finding;
  `--specs-dir`/`--context`/`--public-dir` moved here; the CI hygiene job runs it.
- `dadaia release new <id>` writes `SPEC.md` and `_RELEASE.json` (DEFINITION) in one transaction and
  refuses a second live release with a `fix:` line.
- `dadaia release rc-archive` validates the whole tree, parks the release in `DEFINITION`, runs
  `bugs archive`.
- `release-state-v1`: four phases `DEFINITION IMPLEMENTATION CLOSURE ARCHIVED`; `log.kind` enum
  `note summary size drifts dispositions test-dispositions artifact-gc reviews merge memory`.
- The audit window is read from `audits_histo.jsonl`; an audit is not a release milestone.
- `bugs archive` and `SPEC-DOC-041` age by `closed_at`; `bugs resolve` derives `diff_direction` from
  `--evidence-diff`'s `net-*:` prefix.
- A picked backlog item stays `picked` in `active[]` and exits once, at closure, as one histo record.
- Histories migrated in place, one commit each: `backlog_histo.jsonl` (136), `audits_histo.jsonl`
  (23), `releases_histo.jsonl` (179 events -> one record per release).
- Memory frontmatter is five fields (`slug title tldr summary tags`); `catalog.json` carries `tldr`
  for every atom; the generated index heading is English.
- DADAIA §6.2/§6.4/§6.5/§6.6/§6.7/§6.8/§8.5, the releases/backlog/ADRs/audits scaffolds,
  `dd-release-definition`, `dd-release-implementation`, `dd-backlog-definition`, `dd-audit-project`,
  `dd-cli-library`, `dd-workspace-doctor` and `CONTEXT.md` say one thing about doctors, histories and
  release verbs.

#### Removed
- `dadaia specs doctor`, `dadaia backlog doctor` (deleted, not aliased).
- `consumed_backlog_histo.jsonl`, `features/backlog/ledger.py`, `ConsumedBacklogHistoRecord`, its
  store builder, the `CONSUMED` token, purge-on-pick, BL-STALE (a), `SPEC-DOC-031`, `TREE-5M`.
- `specs/ADRs/_superseded/` (status `superseded` in place); `public/data/memory-AGENTS.md` (byte twin
  of the scaffold).
- `segment` and `audited` from `release-state-v1`; the `DISCOVERY`/`SPEC`/`PLAN`/`TASKS`/`none` phases.
- The wikilink alias table (`memory_canon`, `memory_lint`, panel `_md_render`);
  `_TLDR_INJECTED_CATEGORIES`; `category` from `memory-frontmatter-v1`;
  `test_adr_canon.py::_record_violations`; `bugs resolve --diff-direction`.

#### Fixed
- `archived-release-state-invalid-and-unparseable-doctor-silent`,
  `backlog-subject-registry-lacks-top-level-doctor-cli-anchor`,
  `adr-records-violate-schema-and-no-test-validates-committed-file`,
  `provisional-consumed-histo-records-never-finalized-no-writer-no-check`,
  `release-new-writes-spec-only-never-creates-release-state`,
  `minted-feature-branch-without-live-release-blocks-every-memory-write`,
  `scoped-memory-agents-md-prose-rewrite-undetected-by-doctor`.

### Candidate 2 — the gate blocks three things

#### Added
- Scope rule: a bound session's MUTATING write under a `repos/<slug>/` outside its scope (main +
  associated repos, `core/invocation.py::Bind`/`all_repos`) is BLOCKed with `fix: … context bind <owner>`.
- `fix:` grammar: every BLOCK from every enforcement point carries exactly one executable command;
  `tests/contract/test_every_block_carries_a_fix.py` (68 refusals) feeds each line back through the gate.
- `core/workspace_layout.py` is the one canon registry: `SPECS_CANON` rows, `REPO_TREE_EXCLUDED`,
  `INSTALLED_GIT_HOOKS`, `reaped` zone (7-day TTL); `public stage` renders `<!-- root -->`,
  `<!-- repo-excluded -->`, `<!-- specs-canon -->` into DADAIA §5.1/§5.3/§6.2.
- `features/spec_context/sweep.py`: one traversal primitive (`walk`/`mtime`/`move`/`remove`) behind one guard.
- Reaper hold: slop and INV-5 leftovers MOVED to `.dadaia/reaped/<YYYYMMDD>/<path>`, listed
  `WS-reaped-reaped (Nd left)`; deletion only by TTL expiry.
- `HOOKS-DRIFT-1`: an ALIVE repo's installed `.git/hooks/{pre-commit,pre-push}` byte-differing from the
  shipped script; `fix: … ci install-hook --force`.
- `[tool.ruff] cache-dir`, `[tool.mypy] cache_dir` → `../../.dadaia/tmp/<tool>-cache`; bare commands leave
  the tree clean (`test_no_pollution.py`).
- gitleaks is a required status check on `develop` (18 contexts re-supplied, recorded in `_RELEASE.json`).

#### Changed
- Path classes are `ADDITIVE MUTATING PROTECTED`; `specs/memory/` is MUTATING in every phase; the gate
  reads no `_RELEASE.json`.
- `dadaia context bind <ctx> [--print-env]` is one verb; the session record carries no `mode`/`release`.
- The workspace walk covers the top of every ALIVE repo (main + associated), excluded names at any depth
  and a nested `.dadaia/`, pruned at `.git .venv node_modules`; `--expired-only` scopes the report only.
- `sdd_post_gate`'s throttle runs `doctor.reap` (which owns `presence.gc`).
- Privacy scan: full layer set on every pushed path of this public repository; fixtures synthetic
  (`tests/helpers/privacy_fixtures.py`); `test_repo_self_scan.py` asserts zero hits with no tolerated list.
- DADAIA §3.1–§3.5/§5.1/§5.3/§7.4/§8.5/§10.2, `.dadaia/AGENTS.md`, `scaffold/memory/AGENTS.md`,
  `entities/registry.json`, six skills, `CONSUMER_VALIDATION_RECIPE.md`, `software-engineer.md`,
  `CONTEXT.md` (Scope, Reaped, Publication boundary, Sweep, Stall) say one thing about the gate, the canon,
  the reaper and the scan.

#### Removed
- Path classes `MEMORY`, `LAW`, `UNGATED`; `release_state.MEMORY_WRITE_PHASES`; `Invocation.release/.phase`;
  `resolve_mode`; the READ-mode self-block; `DADAIA_MODE`.
- `context bind --mode/--release/--force/--reason`.
- Venv guard rule 2 (cache guard) and its helpers; preflight per-command cache flags; `resolve_mypy_cache_dir`.
- Five per-site doctor guards; the INV-5 `rmtree`; `REPO-DADAIA-1`; the `Compliance` twin; the runtime
  `_with_fix` raise.
- `_TESTS_SCOPE_BASELINE` (23 rows) and the last path-scoped `privacy_baseline.json` `exclude_regex`.
- Tests: `test_read_mode_non_acquiring.py`, `test_mypy_local_invocation_hygiene.py`,
  `test_doctor_repo_dadaia.py`.

#### Fixed
- `context-bind-implementation-requires-release-id-stall-when-none-live` — by deletion of `--release`.

### Candidate 3 — one verb per record change

#### Added
- `dadaia backlog exit <slug> --disposition delivered|superseded|rejected [--release] [--reason]`:
  the one backlog exit — one `active[]` object removed, one `histo-record-v1` appended, evidence per
  disposition from `core/models/histo.py::REQUIRED_EVIDENCE`.
- `dadaia audit disposition <dir> <finding-id> --disposition resolved|superseded|deferred|rejected`
  and `dadaia audit close <dir> --sha <window-end>` (`features/specs/audit.py`): all-or-nothing,
  `<dir>` confined to `specs/audits/`, histo `entry {sha, pillars{bugs,specs,memory}, dispositions}`.
- `dadaia release phase IMPLEMENTATION|CLOSURE --sha <sha>`: the trio-`Approved` and every-task-`[x]`
  checks stamp `defined` / `implemented {sha, rc, ts}`; `phase` and milestones move only by verb.
- `GovernanceEvent {event_id, ts, session_id, context, verb, ledger, record_id, record_hash}` in the
  telemetry store (migration 7, `container.build_telemetry_store()`), written once per governance verb
  by `cli/_governance_event.py`; `resolve_event_context_for_cli` is the one context decider for writer
  and reader; a store that cannot open never fails the verb.
- `dadaia doctor`: `LEDGER-BUGS|BACKLOG-HISTO|AUDITS-HISTO|RELEASES-HISTO-HANDEDIT` and
  `RELEASE-TREE-HANDEDIT` (WARNING) — a verb-owned record changed with no matching event; silent
  without a store.
- `bug-record-v1` `surface`: the feature arm is derived from `features/*` at load
  (`x-enum-append: feature-packages`); `bugs append --surface unknown` is refused.
- V35 in `tests/contract/test_slop_ratchets.py` (skill directories ≤ 18, corpus lines pinned) and the
  body-pointer finder in `test_behavior_map.py`.
- ADR 0011: P-16 deleted — no derived provenance is stored, so nothing needs to equal a re-derivation.

#### Changed
- Bug registration is ask-first: the agent proposes (contract line, one repro, why not agent error,
  severity rubric), the operator confirms; with no operator the proposal is a `bug-proposal:` handoff
  finding, never a record. A bug is fixed on the live branch in any phase; §6.7's pick line is gone.
- Lineage has one writer: `bugs resolve --caused-by <bug-id>|none` validated against the ledger;
  `bugs update --set caused_by` is refused.
- `finding-record-v1` disposition enum is `open resolved superseded deferred rejected`
  (`FINDINGS_DISPOSITIONS`); SPEC-DOC-036/038 `fix:` lines name the audit verbs.
- `dadaia doctor --fix` re-serializes any `BUGS.jsonl`/`bugs_histo.jsonl` record that parses but fails
  the schema or the model invariant — retired keys stripped (509 + 179 records), a terminal record's
  missing `closed_at` back-filled.
- Skills 20 → 18 (2916 lines); RC-FLOW ends at the candidate PR; personas carry no playbook table and
  no `--with-report`; `product-engineer` holds `Bash`; registry mandates are one sentence;
  `constitution.md` 6.0.0 keeps identity, the operational-change lane, dispatcher purity, versioning;
  `templates/specs-AGENTS.md` is a statement list; DADAIA §1.1/§6.6/§6.7/§6.8/§7.3/§8.5/§10.2 and
  `CONTEXT.md` say each thing once (hand edit, governance verb, governance event, bug proposal).
- CI checks out at default depth; `fetch-depth: 0` stays on `security-verdict-gate` only.

#### Removed
- `core/bug_provenance.py`, `core/models/git_history.py`, `GitSubprocessClient.log_added_lines`,
  `BugEventKind`, `BugService.resolved_commit` and the seven derived bug-record keys
  (`lineage_source registration_commit registration_granularity resolved_commit
  resolution_granularity root_cause migration_note`); P-16 and its test.
- `dd-workspace-doctor/`, `dd-task-manager/`, `dd-audit-project/SPEC-REVIEW.md`;
  `doctor_closure_audit._TERMINAL_DISPOSITIONS`; `ctx_inject._fixed_law_blocks`; two
  `_REQUIRED_EVIDENCE` copies; `release archive`'s refusal on a hand-set `implemented`.

#### Fixed
- `handoff-v12-role-atom-map-unsatisfiable-in-pattern5-tree`: the role-atom rule is skipped when the
  mapped atom is absent from the tree.
- `bugs-update-cannot-heal-terminal-record-missing-closed-at`: the `closed_at` invariant ships with
  its migration — a doctor fixer back-fills from the record's own `ts`.
- Review round (27e5e787 → a88b2e2e): audit directory confinement (CWE-22), FR3 evidence rules as
  approved, one context decider for events, the `bugs update` lineage arm deleted, a retired key named
  nowhere in public law, the governance baseline indexed.

### Candidate 4 — docs derived from memory

#### Added
- `tests/contract/test_docs_derived_from_memory.py`: every `## ` section of `README.md`, `llms.txt` and
  `docs/*.md` names its memory atom under `<!-- derived-from: <slug> sha256:<12 hex> -->` — red on a
  stale hash, an unknown slug, a missing marker or `none`; `docs/cli.md` body-equal to `render_digest()`;
  the 10 KB README budget; one tagline across `README.md`, `pyproject.toml` and `llms.txt`; the five
  `[tool.poetry.urls]` keys; `dead_citations` over the whole set.
- `MEM-DRIFT-2` (`dadaia doctor` `specs` section, WARNING, unit = atom, no fix): a memory atom citing a
  `dadaia <verb>` absent from the live command tree or a `specs/`/`dadaia_workspace/`/`.github/` path
  absent from the repo.
- `features/specs/citations.py::dead_citations(text, *, command_paths, repo_root)` — the one citation
  finder, relocated from `test_behavior_map.py`'s two test-local finders;
  `cli/help_digest.py::command_paths()` — the one Typer walk `render_digest`, the doctor CLI root and
  the contract tests share (`features` never imports `cli`).
- `llms.txt` (llmstxt.org index of link lines), `docs/getting-started.md`, `docs/concepts.md`,
  `docs/distribution.md` (channel | artifact | state | who acts), `docs/cli.md` (the committed output
  of `dadaia help tree`).
- `pyproject.toml`: `description` = the README tagline; `[tool.poetry.urls]`
  Homepage/Repository/Documentation/Changelog/Issues.
- `dd-release-implementation` `MEMORY-UPDATE.md`: the re-derive step — run the derived-docs test,
  re-read the atom, re-derive the section, re-record the hash in the atom's own commit; RC-FLOW step 5
  Done-when adds the green test.
- `QUALITY.md` P-29 (ADR 0012, proposed): every human- and agent-facing document derives from a named
  memory atom under a content hash.
- Memory: `product-vision` gains the tagline and the two usage paths; `pypi-distribution` the metadata
  contract and the channel list; `workspace-doctor` `MEM-DRIFT-2`; `ARCHITECTURE.md` Part 2 rows for
  `citations.py` and `command_paths()`; `QUALITY.md` Part 2 names the derived-docs contract beside the
  ratchets.

#### Changed
- `README.md` rewritten from memory (15 KB → 7 KB): what it is, a human installs and uses it, an agent
  reads `DADAIA.md` and uses it, links.
- Memory reviewed file by file against the code (T-047-34 report, 25 files): 14 atoms corrected —
  `projection_rules(plan, harnesses)` and the `ProjectionRule` fields, the Claude Code
  `permissionDecision: deny` envelope, five Kimi shims, the panel `_Route` table, the handoff enum, the
  behavior-map row keys, `F-01…F-25`/`R-01…R-21`, the ten catalog keys, three OS ports, the
  `core/models/` mutation score, the ledger fixer's executed-path test, `release.yml`/`secret-scan.yml`
  fetch depth, the `public/` package include, the panel composition diagram node — and every unpinned
  literal deleted (68 refusals, 25 %, baseline v8, `#3d3600`, `CERTIFIED_100`); `CONTEXT.md` senses
  applied (finding verdict, injection sentinel, record store, candidate wheel, context).
- GitHub repository description, homepage and topics set from the same tagline and keyword set
  (project-manager, 7ecb02a0).

#### Removed
- `docs/01_medium_codex.md`; the README's hand-kept CLI table and its dead claims (`ACTIVE.md`,
  `CLOSURE.md`, `dadaia academy`, `dadaia clean`, four harnesses, the TTL lease, six-axis reviews,
  event-sourced bugs, Academy/Games tabs, memory writable in two phases, the pre-commit lease gate);
  `test_behavior_map.py`'s `_find_dead_path_citations`, `_find_dead_verb_citations` and
  `_derive_command_tree`.

#### Fixed
- `LEDGER-BUGS-SCHEMA`'s fixer is proven on the executed path again
  (`tests/unit/features/specs/test_ledgers_fix_canonical_form.py`, c79f9997) after its test was deleted
  at 717c08ae — a stewardship gap, not a product bug.

### Post-closure fixes on the branch (no candidate — bugs fix in any phase)

#### Added
- `dadaia release fold <id> --into <published> [--shipped <sha> --pr <n> --shipped-ts <ts>] [--final]`:
  the one governed repair for a wrongly archived release (ADR 0014); `RELEASE-TREE-ARCHIVE-ID` and
  `RELEASE-TREE-ARCHIVE-UNSHIPPED` refuse an archive entry at or above the live release or without a
  publication.
- The archive rebuilt as PyPI history: `_archive/0.4.5/` = rc-1 v0.4.5, rc-2 0.5.0, rc-3 0.5.1, rc-4 0.5.2,
  root 0.5.3 (all published together as 0.4.5); the four `0.5.x` archived releases are gone.

#### Fixed
- `dadaia doctor --specs-dir` reads an explicit tree with no instance around the run (CI over a bare
  checkout); two trees is a usage error before any resolution.
- Verdict liveness on merge commits: the git port exposes `parents(sha)`; `live_verdict_shas` follows each
  merged line along gitflow's two edges; the compliance job checks out full history.
- Pre-push canon scan range-scoped and pattern-aware; the published-slug amnesty is a subset of detection by
  construction (ADR 0013).
- Windows runner: derived-doc hashes over LF bytes, POSIX path filters, the telemetry backstop assertion.

### Candidate 10 — the release is a release PR

Commits `8cafd923..8999f047`. **This is the LAST hand-written section in this file.**
From the first release PR onward, release-please owns everything above it — the version,
the section and the tag are written from the Conventional Commits, never by hand.

#### Added
- `.github/workflows/release-please.yml` with `release-please-config.json` and
  `.release-please-manifest.json` at the `0.4.6` floor: one workflow on every push to `main`
  maintains one release PR proposing the next version from the commit history.
- The publish side folded into that same workflow — five test legs, `build`, `approve` on the
  `release-gate` environment, `publish` under OIDC, `smoke-test` and `publish-skills-repo`,
  every job `needs` the release-please job and gated on `release_created == 'true'`. One
  workflow, no PAT, no second trigger.
- `release.py phase CLOSURE --sha <sha> --pr <n>`: `--pr` names the merged release PR and
  records the promote act in the candidate's note; promote is merging that PR, nothing else.

#### Removed
- `.github/workflows/release.yml`, its `check` job comparing `pyproject` to the `v*` tags, and
  the step that pushed the tag — release-please creates the tag when its PR merges.
- `release.py rc-archive`, `release.py fold` and `release.py archive`, with the five modules
  behind them (`_release_rc`, `_release_fold`, `_release_fold_plan`, `_release_archive`,
  `_release_histo`): a closed candidate's trio is overwritten in place and lives in git at its
  CLOSURE commit, so nothing copies it anywhere.
- `rc` from `release-state-v1` and `implemented.rc` with it; the archived-candidate count
  counted a directory shape that no longer exists.
- The `RELEASE-TREE-ARCHIVE-ID`/`-UNSHIPPED` doctor rules and `SPEC-DOC-045`: the doctor stops
  policing an archive nobody writes and stops requiring `pyproject` to equal the live release id.
- Every `rc-archive` / `fold` / `archive` / `rc-N` mention from the shipped law, the skills, the
  templates, the root map and the memory atoms; ADR 0005, 0006, 0008, 0009 and 0014 are
  `superseded` by ADR 0021, and ADR 0019's `measured_by` now names `SPEC-DOC-048`.
- The hand-minted version: `pyproject.toml` is reset to `0.4.6`, the last published number and
  the floor release-please bumps from — the first release PR is the one that proposes `0.4.7`.

#### Operator actions pending
- Merge the release PR when it appears on `main` — that merge IS promote, and it writes the
  next section of this file.
- D3–D6 from candidate 9 are unchanged and still open.

### Candidate 9 — skills as a package, a public face

Commits `abaca618..079ede37`. No verb entered and no verb left: the skills repository is
built by a script and the second install name is a table line, so ADR 0018's "no new CLI
surface for a distribution concern" holds.

#### Added
- `standalone_skills` in `dadaia_workspace/public/manifest.json` and a `compatibility:`
  frontmatter line on the eight standalone skills — the corpus states which harnesses it
  runs under, and the slop ratchet V35 moves down 2880 -> 2877.
- `dadaia_workspace/public/scripts/build-skills-repo.py`: the eight standalone skills built
  into the Agent Skills layout with the Claude marketplace manifests and a derived README,
  `claude plugin validate` clean over the output.
- The release job `publish-skills-repo` publishes that build to the skills repository,
  fail-closed on a missing `SKILLS_REPO_TOKEN` — no silent skip.
- Five derived pages — `docs/index.md`, `docs/quickstart.md`, `docs/positioning.md`,
  `docs/bug-loop.md`, `docs/bug-ledger-lessons.md` — each section naming the atom it derives
  from under that atom's current hash; `README.md` gains a Documentation section, `llms.txt`
  lists every page, and `[tool.poetry.urls]` `Documentation` is the Pages site.
- `dadaia-workspace` in `[tool.poetry.scripts]` beside `dadaia`, both resolving to the one
  callable, so `uvx dadaia-workspace init <dir> --harness <name> --repo <url>` resolves once
  0.4.7 is on PyPI; `docs/quickstart.md` shows the uvx line first and the pip line second.

#### Removed
- Nothing. The candidate is additive by construction: a package layout, a build script, a
  workflow job, five pages and a second install name — no verb, no module, no behaviour
  removed.

#### Operator actions pending
- Enable GitHub Pages from `/docs` on `main`; submit the plugin to the Claude marketplace; make the launch posts.

### Candidate 8 — one line, one harness (ADR 0020)

#### Added
- `dadaia init <dir> --harness <name> [--repo <url>]`: the directory is a required positional
  argument and the harness a required option — one runtime at birth. With `--repo`, `init` is a
  CALLER of the context lifecycle (`create` -> `alive`'s clone -> the pre-push chokepoint -> the
  session binding) and closes with the `--print-env` export lines instead of the closing notes;
  re-running the identical command is a no-op that exits 0.
- `dadaia harness add <name>` and `dadaia harness list`: a harness joins a live workspace by
  name, is recorded in `.dadaia/states/harness_profile.json`, and `public install` scopes to the
  registered set.
- `cursor`, `devin` and `copilot` as `core/harness_registry.py` records with their agent
  transcodes, hook dialects and probes — a roster of six, every table derived from the record.
- SPEC-DOC-048: every `SPEC.md` carries an `Origin` line; `release.py new --origin` seeds it, and
  the flow weights are stated in `specs/releases/AGENTS.md`.
- `tests/e2e/test_one_line_bootstrap.py` — AC1.1 through the INSTALLED console script: a local
  bare repo as `--repo`, then `doctor` exit 0, `context show --json` reporting the repo ALIVE as
  `main_repo`, and the cloned repo's `pre-push` byte-equal to the shipped gate.

#### Changed
- `core/workspace_layout.py::provisioned_zones()` is the ONE answer to "which `.dadaia/` zone
  must exist": `init` creates exactly it and the doctor reports exactly it as `missing`.
- The whole `tests/e2e` tree runs in CI's e2e job (the journeys at the tree root ran nowhere);
  the release smoke job inits with the new signature.

#### Removed
- `dadaia public install --target <name>`, `--harness all`, the comma-separated harness set and
  `init -w/--workspace` — one verb in, one verb out.
- `dadaia context update`, `dadaia context repo list`, `_orphan_claude_bridge` and the
  Codex-only hook-wrapper functions (generalised into the dialect table); `certify` no longer
  probes retired verbs. Every verb in `dadaia help tree` is cited by a skill, an agent or the
  map — 30 or fewer.

#### Fixed
- `WS-hooks-missing`: a `claude`-only `init` was born doctor-red. `init` provisioned the
  `init`-created zones while the doctor demanded the `install`-created ones too, and a hook
  format that projects no `.dadaia/hooks/` wrapper left the zone absent — two views of one
  invariant, now one.

### Candidate 7 — ledger verbs to skill scripts (ADR 0018)

#### Removed
- The five ledger CLI groups — `dadaia bugs`, `dadaia backlog`, `dadaia release`, `dadaia audit`
  and `dadaia memory` — with their command modules, their container wiring and the feature
  packages behind them (`features/bugs/`, and the release/audit/memory ledger services). The
  CLI's verb tree went 41 -> 20 verbs; `dadaia_workspace/` went 36,315 -> 36,304 lines, with
  4,191 of those now the stdlib-only scripts the ledgers moved into (the CLI+feature side is
  down by that much again).
- `features/specs/ledgers.py`: the doctor's second implementation of every ledger schema. The
  `ledgers` section now delegates to each script's own `check`, run as a subprocess.

#### Added
- One writer script per ledger, stdlib-only, self-contained and runnable straight from a
  projected skill folder — 36 files / 4,191 lines under `public/skills/*/scripts/`:
  `dd-bug-resolution/scripts/bugs.py` (5 files, 628 lines), `dd-backlog-definition/scripts/backlog.py`
  (7 / 738), `dd-release-implementation/scripts/release.py` (12 / 1,367),
  `dd-audit-project/scripts/audit.py` (5 / 527), `dd-spec-navigator/scripts/memory.py` (6 / 592).
  Each ships a `check` verb, validates its own write before replacing the file atomically, and
  carries its shipped JSON schema as a copy `dadaia public stage` puts beside it.
- `hash_tuple.scripts` in `public/entities/behavior-map.json`: one sha256 over every file under
  a skill's `scripts/` plus the shipped schemas copied in beside them — a script byte changed or
  a schema forked without a re-record is RED.
- A second reachability rule in `public/scripts/lint-dadaia-cli-reachability.py`: every
  skill-script citation under `public/**/*.md`, long form and the `<ALIAS>_PY` short form a
  scoped `AGENTS.md` defines, must actually run.

#### Changed
- A projection copies its source's exec bit, so a skill script projects runnable.
- Every `dadaia <ledger> <verb>` citation under `public/**`, `README.md` and `docs/cli.md` names
  the script instead.
- Ratchets re-pinned downward on the measured tree: V32 707 -> 686, V33 37 -> 35, V26 38/35 ->
  37/34, V31 unit 89 -> 86 and integration 33 -> 29, `#upgrade` CC 26 -> 8, `#doctor` CC 8 -> 6,
  the `doctor*.py` module ceiling 700 -> 699. V35 holds at 18 dirs / 2,880 Markdown lines, and a
  new V36 pins the skill-script corpus at 36 files / 4,191 lines.

### Candidate 6 — universal context core (ADRs 0017-0021; grill 2026-09-20)

#### Removed
- `public/data/DADAIA.md` and every reference to it. The workspace law had two homes — the
  36 KB monolith and the scoped files — and loaded twice per Claude session. ONE root
  `AGENTS.md` map now carries the flow, the roster, the gate, the output paths and the
  pointers; each governed area's scoped `AGENTS.md` is the system of record for its own rules.
- `_law_projection_rules` and the per-harness law copies: `.codex/DADAIA.md`,
  `.kimi-code/DADAIA.md`, `.kimi-code/AGENTS.md`, `repos/<slug>/CLAUDE.md`.
- The per-harness byte-drift finding classes, replaced by the single `SYMLINK-TARGET-1`.
- The scoped-subtree pointer list in `.dadaia/AGENTS.md` (the root map's §5 table is its
  one home).

#### Added
- `public/data/CONTEXT-MAP.md` — a library document, projected nowhere: one row per context
  surface (root map, each scoped law, each skill, each persona) with purpose, what belongs
  there, byte ceiling and measured installed bytes, plus the 10-harness compatibility table.
- `tests/contract/test_context_map.py` — every scoped law is cited by the map or by a skill's
  step 1, every step-1 path names a shipped file, every row names a real surface, and the
  AC1.1 ceilings hold on the INSTALLED (registry-rendered) form.
- Every `dd-` skill opens its area's scoped `AGENTS.md` as step 1 of its procedure, by
  workspace-relative path, so it works from any harness with any config.
- The FR6 freeze statement in `.dadaia/AGENTS.md` (no new context verb, state file or session
  field) and the founding paradigm opening `README.md`.

#### Changed
- One authored entity set under `.agents/`, projected by symlink; personas renamed `dd-*`.
- A link target is a POSIX relative path on every OS; `read_link_target` is the one reading of
  it, shared by the ledger digest, the doctor compare, the install skip and the tests.
- `main repo` / `associated repos` is the user-facing vocabulary; a single-repo context is the
  degenerate multi-repo case, never a second mode.
- English control vocabulary, one status authority.
- Measured at closure (installed bytes, registry tables rendered): root `AGENTS.md` 6,107 B
  (ceiling 8,192); largest scoped law `specs/memory/AGENTS.md` 4,080 B and `.dadaia/AGENTS.md`
  4,086 B (ceiling 4,096); largest `SKILL.md` `dd-codebase-design` 5,455 B (ceiling 6,144);
  largest persona `dd-software-engineer` 8,664 B. `dadaia_workspace/` 36,100 -> 36,315 LOC;
  tests 371 -> 321 files (1,790 -> 1,820 functions). Ratchets re-pinned downward: V26 38/35,
  V31 unit 89 / integration 33, V32 765; held at their measured value V33 37, V35 18 dirs /
  2,881 lines.

### Candidate 5 — demolition (ADR 0016; grill 2026-09-18..20)

#### Removed
- The panel (`features/panel`, `dadaia panel`, `panel_composition`, `mistune`, the Playwright
  suite and the `e2e-panel` CI jobs) and `features/agents` (its only seam); the model/effort
  policy stays a JSON edited by hand with two templates (`balanced`, `max-quality`).
- Telemetry (`features/telemetry`, the SQLite store, the session readers, the locks and models),
  the governance-event writer and every call site, `LEDGER-*-HANDEDIT` and
  `RELEASE-TREE-HANDEDIT`.
- Advisory presence (`presence.py`, the presence zone, `PRESENCE-GC`), the pre-commit hook and
  `ci pre-commit-check`, `context heartbeat`, `context release`; a MUTATING write records
  nothing. The throttle-marker idiom moved to `features/spec_context/markers.py`.
- The `dadaia server` group and `features/server_registry` — the registry JSON is now owned by
  `dd-cli-library/scripts/registry.py` (list, next, register, release, clean, scan).
- The sha-keyed security verdict (`chokepoints/verdict.py`, `ci verdict-check`,
  `pr-verdict-check.sh`, `check-verdict.sh`, the `verdict-gate` jobs, `SPEC-DOC-044`, the
  `verdicts/` canon row).
- Six personas — `ai-engineer`, `product-engineer`, `project-auditor`, `qa-engineer`,
  `security-reviewer`, `software-architect` — and the nine-persona router; the role-atom map.
- The doctor's `compliance(<section>)` and `compliance(total)` lines and the `--json`
  compliance payload.
- `specs/releases/_ideas/` (canon, scaffold, tests), `repos list` with `openpyxl` and
  `repos.xlsx`, `public list`, `reports doctor`.

#### Changed
- Roster 9 -> 3: `project-manager` (SPEC, memory, dispatch), `software-engineer` (PLAN, TASKS,
  code, tests), `code-reviewer` (three axes plus six lenses: architecture, security, QA,
  product, audit, AI surface). Fable is never assigned to `code-reviewer`.
- Least privilege derives from each persona's `activity_class` at install: Claude
  `permissionMode`/`disallowedTools`, Codex `sandbox_mode`.
- The PR gate is CI's `security-review` job — the official
  `anthropics/claude-code-security-review` Action over the diff (`CLAUDE_API_KEY` secret,
  branch ruleset owned by the operator).
- `dadaia doctor` is findings plus an exit code; new error rule `ADR-SUPERSEDED-CITATION`.
- Retired feature names (`agents`, `panel`, `repos`, `telemetry`) stay valid on committed bug
  records (`RETIRED_FEATURE_PACKAGES`).
- `specs upgrade` removes a live `releases/_ideas/` that holds only its scaffolded AGENTS.md.
- Measured at closure: `dadaia_workspace/` 48,816 -> 36,100 LOC; tests 464 -> 371 files
  (2,147 -> 1,790 functions); ratchets re-pinned downward (V26 39/36, V32 769, V33 37,
  V35 2,906 lines).

## [0.4.6] — 2026-09-04

Open-scope release under the release-candidates model it implements (ADRs
0005–0009): the version is minted at birth from the PyPI lineage (latest
published `0.4.5` + 1 patch) and each closed-scope candidate appends here.

### Candidate 1 — release-candidates system
- **Release-candidates model**: one live open-scope release, closed-scope
  candidates archived to `rc-N/` by `dadaia release rc-archive`; version
  increment and next branch only at operator-approved deploy.
- `_RELEASE.json` is the canonical state filename (one decider in
  `core.release_state`; legacy `RELEASE.json` read-side + SPEC-DOC-046 fixable
  rename); archived releases migrated.
- `release new` refuses a second live release (exactly one, ever).
- Scaffolded segment lane (`alpha-N`, `**Segment:**` docs) retired; `rc-N` has
  one meaning: archived candidate.

### Candidate 2 — skills quality consolidation
- 15-rule skill authoring standard (`dd-ai-eng-knowhow/AUTHORING.md`); corpus
  25 → 20 `dd-*` skills: `dd-domain-modeling`, `dd-architecture-survey`,
  `dd-bug-resolution` (LINEAGE + RED-LOOP) and `dd-spec-navigator` absorb their
  reference siblings; unmanaged reference copies deleted after diff-fold.
- Systemic conformance pass over every kept skill (trigger-pointer
  descriptions, sediment purged, form-follows-content restructures).

### Candidate 3 — slop law
- One definition (`DADAIA.md` §7.6: slop = what passes the deletion test without
  loss) distributed as agentic entities (`dd-code-review/SLOP.md` S1–S10, six
  personas, `tests/AGENTS.md` halved) and as scaffolded fixed sections
  (`slop-law` / `slop-code` / `slop-tests` from `public/data/fixed/`, validated
  and healed by `specs doctor` FIXED-1/2).
- Ratchets down only: V31 (Intent-less tests per tier) replaces V27, V32, V33,
  V34 (SPEC 24 KB / TASKS 12 KB). Constitution 5.1.0; ADR 0010 proposed.

### Candidate 4 — workspace instance compliance
- One zone registry (`core/workspace_layout.DADAIA_ZONES`: 11 zones with class,
  creator, TTL and closed canon; `STATES_CANON`; root law gains `.env`,
  `.gitignore`, `.git`) from which init, the doctor, the gate, the root hook, the
  rendered `.dadaia/AGENTS.md` table and export derive; three hand-kept name
  lists deleted; ratchets pin table == registry and no second list.
- `dadaia doctor` is the one workspace scan and reaper: `WS-<zone>-<verdict>`
  findings, `compliance: N/M entries canonical (P%)`, `--json`, `--fix`,
  `--fix --expired-only` (SessionStart lane on Claude Code, Codex and Kimi Code),
  `--quiet`; skip-and-report on every step; TTL 1 day on `handoff/`, `tmp/`,
  `mcps/`, `.cache/`; `states/instance_exceptions.txt` replaces
  `root_exceptions.txt`.
- `dadaia export` writes one `.dadaia/dist/spec-contexts.json`; `dadaia import`
  registers unknown contexts DEAD through the one guarded registration seam
  (`SpecContextService.register`, shared with `context create` and `add_repo`).
- Retired: `dadaia clean`, `dadaia tmp gc`, reports retention and eight `reports`
  verbs (`validate`, `doctor` stay), the panel Reports and Academy tabs, the
  academy feature, hook telemetry writers and JSONL rotation, the reconciler's
  dirty-path chain, the legacy quarantine mover, the hygiene model, the
  `.dadaia/scripts` projection, the dead `commands` asset category.
- HTML reports live in `repos/<slug>/reports/`; law text in `DADAIA.md` §3.2,
  §5.1, §5.2, §5.4, §8.5, §10.
- Bugs fixed with RED tests: root `.env` flagged by the doctor; v3 migration
  backup outside the states canon; unreadable install ledger reclassifying
  projections; reaper aborting on an undeletable entry; TTL walk raising on a
  vanished entry; unvalidated slugs accepted by `import` (security HIGH);
  symlinked zone root walked; Windows-unsupported `utime` in the doctor tests.

### Post-merge additions (2026-09-06) — same release, re-shipped
- **Agent model templates re-tabled** (`core/agent_model_templates.py`): Fable 5.1 on
  project-manager, software-architect, product-engineer and project-auditor
  (balanced/max-quality; Opus 5 in subscription-saver); software-engineer Opus 5 · low
  everywhere; ai-engineer Opus 5 · medium (Sonnet 5 · medium in saver); qa-engineer
  Opus 5 · low (Sonnet 5 · low in saver); code-reviewer Opus 5 · high / Sonnet 5 · high
  / Fable 5.1 · medium; security-reviewer Sonnet 5 except max-quality (Opus 5 · xhigh).
- **G-1 guard is a Fable-family predicate** (`core/model_registry.fable_model_ids`):
  template import, policy-store parse and the panel validate endpoint refuse every
  registered `claude-fable-*` id on security-reviewer, not the literal `claude-fable-5`
  (bug `g1-fable-guard-matches-only-claude-fable-5-so-fable-5-1-lands-on-security-reviewer`).
- Ratchet V34 measures the live candidate when one exists and is vacuous in the
  post-ship window (bug `v34-ratchet-asserts-exactly-one-live-release-…`).
- **Zero open bugs at publication** (operator order): `import-export-workspace-flag-…`
  (one explicit-path resolver `resolve_cli_workspace_root` for every verb, init-only flag
  deleted); `public-install-skips-self-projection-…` (self-projection skip deleted, one
  provenance decider, library `AGENTS.md` hand-authored); `memory-gate-requires-closure-
  phase-…` (SPEC-DOC-047: memory is closure procedure, never a TASKS.md task).
- First ship attempt (main 570af642) was never published; this is the re-ship with everything.


## [0.4.5] — 2026-08-31

One published version for everything since `0.4.4`: the internal spec-release ids
`0.5.2` (canon-v6 first-audit remediation, 41 findings dispositioned) and `0.5.3`
(design/bug-surface remediation, 17 findings fixed, plus the AI-surface backlog
extension) ship together as PyPI `0.4.5` — a candidate never mints a version; the
version axis is the PyPI lineage, and its latest published version is `0.4.4`
(measured at ship time, 2026-08-31). The `[0.5.3]`, `[0.5.2]` and `[0.5.0]`
headings below are internal spec-release ids that were never published; their full
content is this release's content.

## [0.5.3] — 2026-08-31

Design/bug-surface remediation: all 17 findings of `20260830-design-bug-surface-audit`
fixed (spec release `0.5.3`; audit archived to `audits_histo.jsonl`). Oriented by the
539-bug ledger's measured thesis — deletion-shaped fixes end bug families — every fix
folds a duplicated decider, extracts policy from transport, or deletes a dead surface.

### Added
- `features/specs/specs_tree.py` — `SpecsTree`, the per-run parsed snapshot (active
  release read once per doctor run; fix/check freshness contract) (F010).
- `features/specs/rules.py` — the ONE ordered rule registry; check order, fix dispatch
  and the `--fix` CLI help are derived projections (the hand-written help was wrong at
  HEAD: claimed TREE-3 fixable, omitted six real fixables) (F012).
- `features/spec_context/injection_policy.py` — the ctx-inject decision as one pure
  function, unit-tested as a decision table encoding the four historical bug fixes (F009).
- `features/specs/memory_canon.py` — one home for the memory slug→file table, the
  forbidden-heading matcher and the wikilink grammar (F011).
- `core/session_store.py` owns the whole binding-record lifecycle: `new_binding_record`
  (one schema author), `is_live`/`live_session` (one predicate), `reap_stale` (one
  reaper); the three hand-assembled `gc_check` dicts are gone (F002).
- `core/release_state.py::PHASES`/`MEMORY_WRITE_PHASES` — the phase vocabulary's one
  home (F007); `core/specs_version.py::RELEASE_ID_FRAGMENT` — the release-id fragment
  derived from the ONE compiled pattern (F004).
- Bug `component` normalizer at the registration seam — path/module spellings converge
  to the on-disk `path#symbol` form; free text tolerated, never blocking (F017).
- Shipped-history coverage for every scoped scaffold law file + TREE-5 scoped repair;
  5 stale uncustomised projections refreshed on this instance (bug
  `releases-agents-projection-stale-vs-scaffold-source` resolved).
- Contract tests: no orphaned container factories; `gc_check` has one home; the gate
  import-surface test drives the real `evaluate_payload` path.

### Changed
- Hooks, container and CLI derive context specs paths through the one resolver
  (`core.invocation.resolve_context_specs_dir`), CLI via the sanctioned seam (F003).
- The consumer guardrail pair has ONE provenance classifier consumed by install and
  doctor alike — folding exposed a live disagreement (sha-first vs banner-first),
  resolved to the ruling-pinned banner-first order; the ledger reconciler consumes the
  guardrail's typed managed paths instead of re-parsing `[ok]/[skip]` strings that
  silently dropped `[updated]` restores (F006).
- The panel's 20-route composition moved to its single consumer
  (`cli/commands/panel_composition.py`, ADR 0001); the secret-scan engine to the
  privacy module; scoped-law placement to `scoped_law.py`; the harness-independent
  asset checks to `infrastructure/entity_doctor.py` (F001/F013/F014).
- `SPEC-DOC-016`/`SPEC-DOC-027` remedies name the bare, mintable release id; suffixed
  ids (`0.6.0-rc1`) are canon-conformant end to end (F004).
- `python_env` narrates a failed repack-install honestly with its own stderr (F016).

### Removed
- `TREE-6` and `SPEC-DOC-016` — each was a second implementation of an existing rule;
  `SPEC-DOC-004` and `SPEC-DOC-027` are the survivors, and one defect now yields one
  code; the `date.today()` gating (mocked-clock time-bomb class) died with 016 (F005).
- The dead process-ancestry chain (protocol + 3-adapter module + factory, zero
  production consumers) — third occurrence of the orphaned-factory class (F001).
- `public_assets`' ~25-name underscore re-export shim, the dead `_compare_content`,
  gate_policy's never-minted `BOUND_READ` token, ci.py's hand-rolled first-parent,
  sdd_gate's dead `_context_slug`, the binding record's dead `is_stale` field
  (F014/F015/F016).

### Extension — AI-surface backlog consumption (same release, operator order)

- **Skills**: `dadaia-codebase-design` (the shared design vocabulary; fuses and retires
  `architect-core-workflow`), `dd-architecture-survey` (the permanent architecture
  review as a procedure), `dd-code-review` (three axes side by side; the reviewer
  persona thins 7→3 inline axes), `dadaia-glossary` (+ five homonyms in CONTEXT.md);
  TASKS-as-tracer-bullets lands as a `dd-release-definition` section.
- **CLI**: docker-style help (Common/Management panels, epilog examples, one-line-help
  ratchet at 42); `dadaia help tree --digest` derives a ~1.8k-token stamped digest from
  the live command tree (regenerated by install/reconcile, never at hook fire);
  ctx-inject attaches it to every emission; Claude gains SessionStart `startup|resume`
  matchers (a new session no longer starts context-blind).
- **Nine-skill study executed**: Update×5 (two edits, three already landed by
  evolution), Merge×3 (`dadaia-workspace-spec-reviewer`→`dd-audit-project/SPEC-REVIEW.md`;
  `dadaia-workspace-manager` and `dev-server-registry`→the CLI-help surface).
- **Rejected with recorded reasons**: `dadaia-router` (superseded by
  DADAIA.md-in-statements + behavior-map), `dadaia-wizard` (speculative until a
  concrete human-only runbook exists). Backlog: 0 active entries.

## [0.5.2] — 2026-08-31

Audit-remediation release: all 32 open findings of `20260827-canon-v6-first-audit`
dispositioned (spec release `0.5.2`; audit archived to `audits_histo.jsonl`).

### Added
- Pre-commit bundled-ledger advisory (WARN-only, NO-LOCKS): staging `specs/bugs/BUGS.jsonl`
  together with other `specs/**` paths gets one FR8-isolation warn line (F015/F036).
- `dd-gitflow-default` §4 commit shape 6 — the ordinary task commit,
  `conventional-commit(task-id)` (F016).

### Changed
- `core/bug_provenance.py`: a single-registration commit derives `exact` registration
  granularity unconditionally — `ledger-only` remains a resolution-side marker (F010).
- `specs/memory/QUALITY.md` P-21 Measured-by names its three timeout assertions
  explicitly (F041).
- Bug-ledger lineage corrected in place: `certify-skip-detail-leaks-full-codex-output`
  and `frozen-clock-ratchet-scans-tests-tmp-scratch-dir` now name their true parent
  bugs (F001/F003).

### Removed
- `dadaia reports validate --strict`: dead flag (declared, documented, never read) —
  INVALID already exits 1 unconditionally (bug `reports-validate-strict-flag-dead`).

### Fixed
- `dadaia backlog new` reports the action performed — `created:` only when it created
  `BACKLOG.json`, `appended <slug>` otherwise (bug
  `backlog-new-append-reported-as-created`).

## [0.5.0] — 2026-08-30

One published version for everything since `0.4.4`: the internal spec-release ids `0.4.5`, `0.5.0` and `0.5.1` (canon v6, deepening simplification K1–K11, ADR 0001 executed) were staged to ship as PyPI `0.5.0` but the publication was retained (never approved at the release gate) — they publish in `[0.4.5]` above; a candidate never mints a version; the version axis is the PyPI lineage.

### Added
- **One atomic-write primitive** (`core/atomic_write.py`) replacing eleven per-feature
  writers; derived call-site census; injected-failure battery on the single seam.
- **Write-time bug-event redaction and sanitation**: the bug ledger masks denylisted
  terms through the push gate's own loader and strips raw control/format characters
  (TAB/LF/CR preserved) at the service seam.
- `specs init` refuses a symlinked target on the explicit `--specs-dir` branch.
- Workspace doctor **INV-6**: registry-wide slug-ownership collision detection
  (report-only); `.dadaia/references/` sanctioned as an operator-owned subtree.

- **One record per bug** (`specs/bugs/BUGS.jsonl`, `bug-record-v1`): immutable core,
  write-once root cause/solution/FR23 evidence, mutable governance fields (`status`,
  `cause`, `caused_by`, `resolved_commit`, `resolved_release`, `audited`); provenance
  (`registration_commit`, `resolved_commit`, granularity markers) derived from a
  `--full-history` walk of the ledger; one write seam — `dadaia bugs update` /
  `dadaia bugs archive`.
- **`RELEASE.jsonl`** milestones (`defined`, `implemented`, `shipped`, `audited`, `rc`,
  `phase`, `note`) replace `ACTIVE.md` and `CLOSURE.md`; archived releases back-filled into
  `specs/releases/_archive/releases_histo.jsonl`.
- **Audits as committed artifacts** (`specs/audits/<YYYYMMDD>-<slug>/AUDIT.md` +
  `FINDINGS.jsonl`, `finding-record-v1`), three pillars run together (bug history,
  spec compliance, memory drift); `dd-audit-project` rewritten; first audit shipped.
- **`specs/ADRs/`** canon (Nygard + MADR, operator-only acceptance) with the first
  28 proposed ADRs; memory trio split into Part 1 Principles (each with `Measured by:`)
  and Part 2 Implementation; constitution references principles by id.
- `dd-diagnose` skill (lineage as phase 0); `behavior-map.json` — every skill and scoped
  `AGENTS.md` maps to one `DADAIA.md` section, enforced by contract tests.
- `core/atomic_write` compare-and-swap (`expected_previous`) — the one primitive refuses
  a stale rewrite.

- `specs doctor` gains `SPEC-DOC-045` (ERROR): `pyproject.toml`'s `[tool.poetry].version` must equal
  the active release id once that release reaches `CLOSURE`/`ARCHIVED` — read off disk, never from
  installed-package metadata; silent without a `repo_root`, a `pyproject.toml` or a live release.

### Changed
- **LAW path class classified by origin** (workspace-root law family + manifest-tracked
  projections) — a repo's own domain-scoped `AGENTS.md` is MUTATING.
- Foreign-slug push-scan layer matches **whole tokens** only (hyphen/dot-glued
  identifiers are other identifiers).
- Byte goldens pin policy only; asset rosters and the skill-inventory oracle are derived
  by scanning `public/**` — three hand-kept inventories deleted.
- Always-on surface diet: `DADAIA.md` negations 58 → 28, bound-session prefix
  1 506 → 878 tokens, persona bodies −92 lines with coverage tables; Intent vocabulary
  fixed at four tokens.

- Specs pattern **v6**: canon tree, `TREE-8`, `specs doctor --recipe`; memory files
  `ARCHITECTURE.md` / `QUALITY.md` / `TECHSTACK.md`; backlog is a live photo with
  `backlog_histo.jsonl` (LEDGER section and BL-DUP retired).
- Hooks validate only at the publication boundary: pre-commit is advisory (always exit 0);
  pre-push keeps branch policy + denylist scan; the CI preflight is an always-on rule.
- `.gitignore` inversion tracks every canon governance path; the PR verdict gate derives
  its evidence roots from the canon and refuses `_ideas/`.
- `dd-bug-fix` renamed `dd-bug-resolution`; `dd-release-implement` rebuilt around
  `RELEASE.jsonl` records.

- **One decider per fact.** `core.invocation.resolve` resolves workspace, session, context, mode,
  release and phase once per process (K1); `core.session_store` is the sole owner of
  `.dadaia/sessions/`; `presence.gc` is the only reaper (K2); a declarative `ProjectionRule` table
  with three harness adapters drives install/doctor/ledger (K3); one `CANON` table folds scaffold
  and doctor (K4); bug status changes only through `dadaia bugs resolve|supersede|defer|reject`,
  one ledger parser, doctor reads through the store (K5); `core.handoff_index` is the one handoff
  reader (K6); chokepoints split into `branch_policy/pre_commit/push_gate/verdict` with one
  committed verdict store (K7); `TelemetryStore` owns the sqlite connection and the panel
  dispatches from one route table (K8); `core.frontmatter` is the one parser (K10).
- `specs upgrade` refuses trees below pattern v6 ("upgrade with 0.4.x first") and is a no-op at v6.
- `specs doctor` gains `MEM-DRIFT-1` (WARNING): the ARCHITECTURE.md package map vs live packages.
- `secret-scan.yml` runs on develop PRs; gitleaks allowlist targets the line for `*sha` keys.
- **ADR 0001 executed** ("ring rule stays; a Protocol exists only where two production adapters
  exist"). `core/protocols/` 23 → 8 modules — `agents_provider`, `context_project_provider`,
  `platform_services`, `process_ancestry`, `record_store` (retiring in the follow-up pass),
  `server_registry_provider`, `shutdown_handler`, `telemetry_lock`; every other adapter is now
  imported directly by the single feature or CLI verb that consumes it. `setup.cfg` drops
  `features-no-infrastructure` and `cli-no-infrastructure` (9 → 7 contracts), `features-no-subprocess`
  becomes direct-imports-only with zero ignored edges, the ignore-edge cap ratchets 14 → 4, and
  `container.py` falls 708 → 677 LOC. The two-adapter invariant is now
  `tests/contract/test_protocols_have_two_adapters.py`, not an import-linter contract.
- `SPEC-DOC-030` enforces the `<YYYYMMDD>-<slug>` audit-directory shape from its one home,
  `core/workspace_layout.py`'s `AUDIT_DIR_NAME_RE`, which `features/specs/canon.py` imports instead
  of keeping a second regex — the old rule stated a stale `<YYYYMMDDTHHMMSSZ>-<session-id>` shape
  that contradicted `DADAIA.md` §6.8.
- `dadaia memory product add` requires `--area` and writes `memory/product/<area>/<slug>.md`,
  validated by `features.specs.canon.is_canon_path` — the same decider `specs doctor` and the
  pre-push gate use; an area that fails it is refused instead of minting a flat atom path.
- The `SPECS-VERSION` hint no longer says "run specs upgrade": upgrade refuses pre-v6 trees, so the
  named fix is migrate the tree to canon v6 (0.4.x or by hand), then re-stamp `constitution.md`.
- `DADAIA.md` §3.3 states the git-index boundary as law: one harness session per checked-out tree
  (ADR 0002), a parallel session's worktree created before launch, staging discipline in §7.3.

### Removed
- Bug event fold and state machine, `jsonl_bug_store`, `ACTIVE.md`, `CLOSURE.md`
  parsers, `rules-skills-map.json`, `specs release open` / `specs segment open`,
  pre-commit `backlog doctor` block, root `specs/assets/`.

- `core/specs_resolver.py`, `core/session_env.py`, `features/spec_context/session_identity.py`,
  the post-gate reaper, `features/spec_artifacts/`, `features/chokepoints/service.py`,
  `features/bugs/migrate_v5.py`, the pre-v6 migration steps, the duplicate memory-catalog script,
  `core/models/adr.py`, `panel/reports_doctor.py`, `features/reports/validation.py`,
  `telemetry/store/{dao,schema,models}.py`, container dead lifecycle closures (incl. a `git add -A`
  committer), `_try_build_telemetry`, `AuthClass`, the D-CX codex regexes. Production 53,065 →
  49,679 LOC; import-linter ignore edges 18 → 14; unit test files 250 → 220.

### Fixed
- Nine open bugs closed with lineage (linked-worktree gate resolution, write-once evidence with no
  correction path, backlog doctor false positives, memory-lint diagnosis, reports self_pull
  resolution, radon/ruff complexity disagreement, mutation-baseline staging, secret-scan trigger,
  memory trio frontmatter) plus the bugs found while shipping (shallow-checkout history walk,
  tests/tmp xdist race, hook subprocess import pin, read-only projection rewrite on Windows).
- Four post-ship bugs, each root-caused at its single decider:
  `memory-product-add-writes-a-flat-atom-path-outside-the-canon-area-layout`,
  `spec-doc-030-audit-dir-rule-contradicts-dadaia-6-8-canon`,
  `release-shipped-without-a-pyproject-version-bump`,
  `verdict-check-head-or-first-parent-cannot-be-satisfied-by-a-develop-to-main-pr`.

## [0.4.4] — 2026-08-24

Internal spec-release id: `v0.4.4` ("organize the core"). Note: `0.4.3` was minted
locally and never published to PyPI — the published lineage jumps `0.4.2 → 0.4.4`.

### Added
- Spec-context **associated repos** (model v3, backup-first migration, one accessor,
  `context repo add/remove/list`, `create --associated`, alive/dead over the whole set,
  export/import + panel coverage, ownership predicate at both registry write seams).
- **Rules→skills governance map** (`rules-skills-map.json` + schema) enforced by one
  contract test — including dead-path/dead-verb citation checks and mutation fixtures.
- **FR23 resolved-evidence gate**: `dadaia bugs append --event resolved` requires
  `--evidence-loop`, `--evidence-seam`, `--evidence-diff` (direction-prefixed); a
  net-positive diff routes to `software-architect`.
- CI: `feature/**` push triggers, PR source guard, **security verdict gate** reading
  committed evidence at `specs/releases/<id>/verdicts/<sha>.handoff.json` (fail-closed).

### Changed
- **Gitflow v2**: three branch patterns only (`feature/{M.m.p}`, `develop`, `main`),
  feature cut from `main`, `develop`/`main` PR-only; the pre-push chokepoint inverted
  (feature pushable after local CI preflight; direct develop/main pushes refused).
- **Skills surface consolidated 25 → 21**: four AI skills fused into `dd-ai-eng-knowhow`;
  `dd-release-closure` folded into `dd-release-implement`; five renames to the `dd-*`
  lifecycle family; `dd-bug-fix` rewritten as a six-phase method with per-phase Done-when.
- The workspace law loads **once per harness** (root import chain for Claude Code;
  `.claude/rules/DADAIA.md` mirror retired); `ctx_inject` carries state, not restatement.
- Release-tree `.gitignore` inverted: release artifacts tracked by default, only
  `local-notes.md` and `tmp/` ignored (closes a four-recurrence class structurally).

### Fixed
- 24 bugs closed with three-field evidence (full list: the archived release CLOSURE);
  highlights: `context list`/`show` one branch-resolution seam; foreign-slug ownership
  refusal at `create` and `repo add`; symlinked specs root refused at the resolution
  seam; backlog parser refuses duplicate top-level sections; atomic-writer behavioural
  battery over all 9 writers; platform-agnostic citation rendering (Windows).

### Removed
- 50 slop branches archive-tagged (`archive/*`) and deleted on origin; local
  `hotfix/0.4.3` deleted. Production net **−130 LOC**; AI-surface net **−943 lines**.

## [0.4.3] — 2026-08-18

Hotfix (Arm B, `hotfix/0.4.3`) — bug
`specs-upgrade-emits-atoms-violating-frontmatter-schema` (HIGH).

`memory-frontmatter-v1` is a closed schema (`additionalProperties: false`), so every key
dropped from it turns existing consumer atoms into doctor errors. v0.1.72 shipped that
migration for `agent_tier` as a hard-coded single-key step; when `token_estimate` was
dropped later, no migration followed. `dadaia specs upgrade` therefore rewrote consumer
atoms and then failed its own post-upgrade doctor with LINT-1 `Additional properties are
not allowed ('token_estimate' was unexpected)`, pointing the operator at a backup and
leaving the tree stuck at its old pattern version — reproduced on three independent
consumer trees.

Fixed as a class, not an instance: the new `retired-frontmatter-keys` step (pattern
version **4 → 5**) derives the retired set from the shipped schema's `properties` at run
time, so a future schema-drop is migrated by construction. The frontmatter fence scanner
moved to `features/migrate/frontmatter_keys.py` and the historical `agent-tier-frontmatter`
step now delegates to it — one scanner, two callers. `CANONICAL_SPECS_VERSION` is 5 and
the scaffold constitution stamp follows it.

**Consumer action:** run `dadaia specs upgrade` per context to reach pattern version 5.

---

Second hotfix folded into this same unpublished mint (no separate PATCH number is minted
for a version that never reached the index — the `[0.4.2]` publish-number collapse above
is the precedent): bug `upgrade-never-refreshes-uncustomised-scoped-law-projection`
(MEDIUM).

`specs/AGENTS.md` is projected once and never refreshed: TREE-5 reports drift and
`--fix` declines, because overwriting could destroy operator customisation. With no way
to recognise our own earlier output, a file nobody had ever edited was frozen exactly like
a hand-written one — so instances kept scoped law ordering agents to run
`dadaia lifecycle`, a command the CLI no longer exposes.

The tool now ships the evidence it was missing: `public/templates/shipped-hashes.json`
records the sha256 of every published version of a template. When the on-disk bytes match
one of them the file is provably untouched, TREE-5 becomes **fixable**, and
`dadaia specs doctor --fix` refreshes it losslessly. Bytes we never shipped are operator
content and remain warn-only — re-verified inside the repair itself — and an instance with
no history file keeps the old conservative behaviour. The history is append-only by
contract, pinned by a test that fails if a template is edited without recording its new
digest.
Trees already at 4 are repaired by the new step; the migration is byte-preserving,
idempotent and dry-run-capable, and prose mentions of retired keys in document bodies are
never touched.

## [0.4.2] — 2026-08-18

One published version carrying the two merged, previously-unpublished internal releases
below (operator lineage ruling, 2026-08-18: the registry's latest published version is
0.4.1, so the next mint is 0.4.2; the internally-minted 0.4.3 number is retired
unpublished — internal provenance ids in code comments, task ids and `specs/_archive/`
directory names keep their historical spelling, mapped by the subheadings below).

### v0.4.3 "claims-made-true / backlog-zero" (2026-08-18)

The operator's standing order (the entire `## ACTIVE` backlog queue in one release,
residuals minimised to zero) shipped as one segmented release: 6 `alpha-N` increments
plus a shipping candidate, 32 FRs, 53 tasks, 24 backlog slugs delivered. Archived at
`specs/_archive/releases/v0.4.3/`.

#### Added
- **The push gate reads commit objects, not just blobs**: the header/body boundary is
  respected and a term is never amnestied path-less (fail-closed) — closes the
  commit/tag-body scanning gap.
- **Privacy baseline v8**: carve-outs now carry a stated rationale, the dotted-chain class
  has a structural rule, and the law-mandated co-author trailer no longer refuses its own
  push.
- **Cache guard**: the venv-guard layer refuses to let a pytest/ruff/mypy cache be born
  inside a repo working tree.
- **Governance primitives**: a non-terminal `picked` bug-ledger event; `specs/memory/`
  dotfiles ratified into the MEMORY path class; a repo-`AGENTS.md` destination write
  refuses a symlink target.
- **Suite curation + a first complexity ratchet**: the LARGE (E2E) census measured and
  curated (102 → 100); `C901`/`PLR1702` pinned at their measured maxima (63 / 6,
  downward-only ratchet); a first mutation-testing baseline (`mutmut==3.7.0`, 90.4% kill
  rate, off the push path).
- **Codex fidelity**: personas compacted −8.3% (law loaded once, never restated per
  session), a version-qualified trust boundary, and a live `codex exec` certification
  probe.
- **Event-driven artifact GC**: ack-on-consume for coordination handoffs, a push-verdict
  collector wired into the ship flow (`dadaia ci gc-push-verdicts`), a release-closure
  sweep, a reconciler that reaps what it already walks, write-time log rotation, and
  `dadaia tmp gc` as the sole calendar-based backstop.

#### Changed
- **Workspace-root resolution fixed** — the ancestor walk no longer silently mistargets
  from a nested working directory (found live by this release's own consumer round).
- **The whole assembled surface, GC included, validated on a throwaway real consumer
  workspace**, and the published CHANGELOG lineage backfilled from git history with no
  invention (this section's own predecessors, below).

### v0.4.2 "residual-convergence" (2026-08-16)

The first internal release under the one-axis rule (release id = minted package version,
PyPI lineage; latest published 0.4.1). Fixes the three root causes behind the recurring
per-release residual spray, at class level. Archived at `specs/_archive/releases/v0.4.2/`.

#### Added
- **Range-wide multi-path amnesty denial (fail-closed)**: a blob reachable at more than
  one path anywhere in the pushed range gets no prior-published-term amnesty — adapter
  side only, matcher untouched.
- **Privacy baseline v5**: structural home-path coverage for every declared platform —
  POSIX `/home`, macOS `/Users`, Windows `C:\Users` — with literal-anchored carve-outs
  and prose-form parity across the three patterns.
- **Self-scan sentinel covers archive-authored blobs**: a NEW blob authored directly
  into `specs/_archive/**` is scanned; `git mv` renames stay excluded (blob reuse).
- **Review-before-archive canon**: the six-axis code review runs on the thawed tree
  before close/archive (order: implementation → QA → code review → remediation →
  memory/CLOSURE/archive → ship). Proven on its own first run: two HIGH findings fixed
  and re-reviewed with zero reopened artifacts.
- **Calibrated intake routing**: reviews record everything; record-only observations
  terminate in the release CLOSURE or reviewer handoff; only actionable defects reach
  the operator's intake report.

#### Changed
- **One backlog grammar seam**: `backlog new` moved into `features/backlog/` and writes
  through the same fence-aware parser that validates the document (write-then-verify).
- **The refusal masker consumes the detector's own matchers** — one predicate for
  "what is a private name"; `GitObjectReadError` carries a structured, maskable path.
- **`token_estimate` is computed by the catalog generator** — the hand-maintained
  frontmatter key is deleted from every memory atom and from the schema; derived
  values are computed, never stored.
- **SPEC-DOC-031 counts consumption, not conversation** (an archived SPEC's
  `**Consumes:**` and CLOSURE `## Dispositions` rows) — the citation false-positive
  class died (12 → 0 warnings) instead of being annotated item by item.
- **Fence filter is O((H+F)·logF)** via bisect over ascending ranges; YAML loads via
  CSafeLoader.
- **Batch `missing` rows are classified by suffix**, so new paths containing spaces
  are absence, not a desync refusal; the git-read fail-soft is narrowed to the
  intentional early close only.

#### Removed
- **The dead hotfix-release scaffold surface**: `dadaia specs hotfix open`, both
  hotfix templates, and the unconditional `candidates.md` warning it emitted — Arm B
  needs no release ceremony by law, so the tooling for one was pure bug surface.

## [0.4.1] — 2026-07-20

*Retroactive section (T-043-48/FR31, SPEC R5) — derived strictly from `git log
v0.4.0..v0.4.1` (1 commit, `bd6c9f2a`); no invention, no category guessed from an
unread diff — the commit subject is quoted with any private name masked (`H…s` style,
DADAIA.md §7; the sha keeps every line reviewer-checkable) and the range is
reviewer-checkable.*

- `bd6c9f2a` feat: v0.2.9 — H…s real-use convergence (0.4.1) (#173)

## [0.4.0] — 2026-07-19

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.3.0..v0.4.0` (2 commits,
`987e76d4`..`a94f112a`); no invention.*

- `987e76d4` fix: H…s batch-4 - fake chains complete, index-free bootstrap repack,
  chain-proving certify (candidate 0.3.1) (#171)
- `a94f112a` feat: v0.2.8 — Kimi Code as Layer-1 entry harness (0.4.0) (#172)

## [0.3.0] — 2026-07-16

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.2.3..v0.3.0` (2 commits,
`86f4cd99`..`f20e4492`); no invention.*

- `86f4cd99` fix: 0.3.0 — consumer-validated hotfix line reconciled with v0.2.3 (#168)
- `f20e4492` fix: 0.3.0 H…s-validated fixes (slug help regex render, recipe
  precision, lifecycle help clarity) (#169)

## [0.2.3] — 2026-07-14

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.2.2..v0.2.3` (2 commits,
`2d7d93da`..`49f9940c`); no invention.*

- `2d7d93da` fix(lifecycle): gate-integrity overhaul from ALL-WORKFLOWS stress test —
  25 bugs root-caused (#162)
- `49f9940c` feat: v0.2.3 — simplified dadaia-workflows, release-folder handoffs,
  spark-only Layer-2 (#167)

## [0.2.2] — 2026-07-11

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.2.1..v0.2.2` (47 commits,
`4a433063`..`fa6e742d`, 2026-07-05 to 2026-07-11). Representative subjects below, not
exhaustive — the full range is git-checkable; no category breakdown invented from an
unread diff.*

- `11cfd37c` feat(v0.1.81)!: deprecation strips & doctor cleanup — tier: window closed
  (operator-waived date gate) (#159)
- `e002e7d9` feat(v0.1.77): central bind-resolution seam — one resolution path for
  every verb (#151)
- `5dbe209c` feat(v0.1.76): lock liberation — advisory presence replaces the blocking
  lease (#149)
- `3965df4c` feat: v0.1.61 Audit Remediation & Memory Truth — 41 dispositions,
  PluginStore wired, cli-no-infra cap (#116)
- `fa6e742d` chore: bump package version to 0.2.2 for PyPI release (#161) (tag commit)

## [0.2.1] — 2026-07-05

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.2.0..v0.2.1` (1 commit,
`b1cb28dc`); no invention.*

- `b1cb28dc` docs(readme): document current capabilities; release 0.2.1 to refresh
  PyPI page (#113)

## [0.2.0] — 2026-07-04

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.1.6..v0.2.0` (41 commits,
`a83589b1`..`13c85eea`, 2026-06-12 to 2026-07-04). Representative subjects below, not
exhaustive — the full range is git-checkable; no category breakdown invented from an
unread diff.*

- `4ccc6a21` feat: v0.1.60 Capability Tail — plugin packs + install command,
  efficiency-audit trigger, provenance-gated consumer fan-out (#110)
- `b0bd8217` feat: v0.1.58 Harness & Projection Distribution — typed registry, init
  profiles, profile-aware doctor, consumer fan-out (#106)
- `fc10dae7` feat: real Layer-2 workflows + coherent worker-output contract
  (v0.1.30–v0.1.32) (#69)
- `a83589b1` feat: PI fourth harness, two-layer model, drift elimination + Layer-1
  Ring-1 (v0.1.15→v0.1.21) (#66)
- `13c85eea` chore(release): bump version 0.1.7 -> 0.2.0 for PyPI deploy (#112) (tag
  commit)

## [0.1.6] — 2026-06-12

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.1.5..v0.1.6` (5 commits,
`8b80090e`..`6b637427`); no invention, all 5 commits listed.*

- `8b80090e` chore(release): 0.1.7 — Audit Remediation + Unlock the Workflow (#48)
- `db7aecbe` feat(release): 0.1.8 — Cross-Platform OS Compatibility
  (Linux/macOS/Windows) (#49)
- `9693121b` chore(release): bump version 0.1.7 -> 0.1.8 + CHANGELOG (#50)
- `91bbaeb9` fix(platform): 0.1.8 rc-2 — Windows graduation (hard-gated tri-platform
  CI) (#51)
- `6b637427` feat(release): v0.1.14 — Deterministic Lifecycle Kernel (chokepoints,
  bind-driven injection, zero-false-block) (#56) (tag commit)

## [0.1.5] — 2026-06-07

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.1.4..v0.1.5` (189
commits, `218d8303`..`29f8e3ed`, 2026-06-06 to 2026-06-07). Representative subjects
below, not exhaustive — the full range is git-checkable. The range includes commits
self-labelled with internal spec-release numbers ("v0.2.0", "0.2.1") that predate the
real published `0.2.x` versions below — the same internal-vs-published numbering split
this project later retired (v0.4.2 ADR R2); no category breakdown invented from an
unread diff.*

- `44757d83` feat: v0.2.0 agentic development lifecycle + soul & correctness fold
  (#39)
- `361019a7` feat(v0.2.1): open release + WS-1 vision canonization + WS-4 doctor
  fidelity
- `3e5ea863` feat(gate): T-R1-01 runtime→session ptr file env-free resolution
- `792052ae` feat(cli): reconcile hotfix flow with the alpha/rc model (T-ENG-07)
- `29f8e3ed` fix(codex): harden runtime projection compatibility (tag commit)

## [0.1.2] — 2026-05-28

*Retroactive section (T-043-48/FR31, SPEC R5) — `git log v0.1.1..v0.1.2` (1 commit,
`1f0687bd`); no invention.*

- `1f0687bd` chore(release): 0.1.2 — ad blocker fix, /health endpoint, context-gate
  fix, agent-friendly README (#15)

## [0.9.0] — 2026-08-15

Release v0.12.0 "backlog-tooling-single-source". Two pre-approved entries delivered
(`backlog-tooling-reconciliation`, `backlog-md-physical-consolidation`); archived at
`specs/_archive/releases/v0.12.0/`. Pre-PR code review returned APPROVE with two
MEDIUMs, both resolved before ship (fence-aware parsing; corrected closure evidence).

### Added
- **`specs/backlog/BACKLOG.md` is now the physical single source of the backlog**:
  an `## ACTIVE` section (one strict-schema subsection per live item — Title, Opened,
  Status, Description, Provenance, optional Intents) and an `## LEDGER` section (one
  line per closed item with its terminal disposition token). Consolidated from 31 live
  per-entry files + `candidates.md` with a countable never-delete proof: 82 slugs in,
  82 slugs out, both set differences empty.
- **`features/backlog/document.py`** — the pure single-source parser (`load_document`,
  `ActiveItem`, `LedgerRow`); diagnostic, never-throwing; absent document = empty
  model; **fence-aware section splitting** (a fenced `##` heading inside a subsection
  is content, never structure; an unclosed fence at EOF surfaces a diagnostic, never a
  silently shrunken model).
- **`backlog new` authors an ACTIVE subsection** into BACKLOG.md (byte-diff-safe
  insertion, slug uniqueness across ACTIVE ∪ LEDGER) instead of scaffolding a file.

### Changed
- **`backlog doctor` validates BACKLOG.md** — the four BL-* codes ride the document
  model: BL-SCHEMA, BL-DUP (plus ACTIVE/LEDGER duplicate slugs), BL-CONFLICT, and a
  re-defined BL-STALE (three ORed staleness conditions).
- **Governance re-target**: SPEC-DOC-031 now walks ACTIVE subsections; SPEC-DOC-035 is
  the loose-file single-source invariant (nothing loose in `specs/backlog/` beyond
  BACKLOG.md and README.md, excluding `_archive/` and `remote-bugs/`).
- **The `dd-backlog-definition` and `dd-release-definition` skills state the mechanism
  that runs**: `**Consumes:**` is SPEC provenance; consumption = purge-on-pick at the
  SPEC commit + the closure disposition sweep, backstopped by BL-STALE and SPEC-DOC-031.
- Fresh-scaffold backlog stubs author a BACKLOG.md skeleton (the old
  `candidates.md`/`ideas.md` stubs tripped the new single-source invariant); the
  skeleton is test-pinned to the `backlog new` writer and round-trips `load_document`.

### Removed
- **The dead removal/consumption write side**: `removal_lifecycle.py`, `removal.py`,
  `ledger_writer.py`, `consumes.py` and their container builder — zero production
  callers since the workflow engine's removal, and a rewrite-down contract that
  contradicted the never-delete law. `ledger.py`'s `read_consumed` survives as the
  live BL-STALE input. `check_backlog_schema` (SPEC-DOC-012, and with it
  SPEC-DOC-022/023) retired with the per-entry shape.

## [0.8.0] — 2026-08-15

Release v0.11.0 "scan-v2" — prior-published-term amnesty and push-gate hardening.
Nine backlog entries delivered (#19 #20 #22 #23 #25 #26 #27 #28 #29); archived at
`specs/_archive/releases/v0.11.0/`. Pre-PR code review returned APPROVE with three
MEDIUMs, all remediated before ship (amnesty predicate anchored to value equality;
term sources materialized once; evidence claims pinned by test).

### Added
- **Prior-published-term amnesty** (`prior-published-term-amnesty`, P1): a term already
  present in the remote-reachable version of the SAME path no longer refuses the push —
  the blob is new, the term is not. The suppression predicate re-runs the same layer's
  anchored matcher against the prior text and requires matched-value equality (never
  substring containment — a prior superstring cannot amnesty a new shorter value). The
  same term in a new path and a new term in an edited path still refuse. No
  sanctioned-terms list exists anywhere (the A4.1-class contract test is unmodified);
  the amnesty derives solely from published git state. No amnesty in the
  `--not --remotes` fallback shape, and oversized blobs are never amnestied — both
  deliberately fail-closed, both test-pinned.
- **Self-scan sentinel extended to `tests/**`** behind a shrink-only 29-row baseline
  (14 home-abs-path, 9 email-address, 5 ipv4-literal, 1 secret-token), plus the missing
  `integration` marker on the sentinel module.
- **`core/redaction.py`** — the masking primitive extracted stdlib-pure into `core`,
  consumed by both `cli/redact.py` and the gate renderers.

### Changed
- **Oversized blobs (>5 MB) are now partially scanned** — first 5 MB, remainder never
  fetched — and honestly reported: `skipped_binary_count` keeps only genuinely
  undecodable blobs, while each oversized blob gets a structured note naming path and
  size ("NOT fully scanned — verify by hand"). The old note mislabelled oversized text
  as "binary … not text-decodable" (CWE-778).
- **Foreign-name scan layer is registry-derived**: union of registry names, registry repo
  slugs and `repos/` directory names, minus the pushing repo's own identities — a DEAD or
  relocated context keeps protecting its name.
- **Gate refusals and notes mask private-name-bearing path segments** (CWE-532 residual
  closed; the redaction surface now covers the refusal renderer).
- **`cat-file --batch` conversation is chunk-bounded** (500 shas per chunk, constant
  resident set — 10× more blobs grows peak RSS ~22%); real-content measurement: fallback
  9,095 blobs / 130.29 MB at 0.423 s/MB, 285.5 MiB peak RSS.

### Fixed
- **Pre-push stdin shas are validated** (40/64-hex + all-zero sentinel) and count as
  malformed lines when option-shaped — closing the silent-no-op class
  (`--glob=…` yielded a successful empty rev-list; CWE-88/CWE-20). `--` end-of-options
  and a second-layer `local_sha` shape check added at every git argv interpolation site.
- **Batch-stream desync and unparsable size fields abort as `GitObjectReadError`**
  (typed, fail-closed) instead of escaping as raw `ValueError` or continuing into
  garbage (CWE-755). A path that was a directory at the remote base yields no prior
  text (non-blob prior objects are discarded, never decode-attempted).

## [0.7.1] — 2026-08-15

Hotfix (Arm B, `hotfix/0.7.1`). No release ceremony.

### Fixed
- **`pyproject.toml`'s `[tool.mypy]` comment no longer claims `incremental = false`
  alone keeps `.mypy_cache/` out of the repo tree** (bug
  `mypy-strict-cache-dir-created-without-cache-dir-env-override`, LOW). False under
  mypy 2.1.0: the cache dir (`CACHEDIR.TAG` + a version subdir) is written at its
  resolved `cache_dir` regardless of `incremental`, so a bare local
  `mypy --strict dadaia_workspace/` polluted the checkout. No portable, crash-proof
  `cache_dir` value exists (`$MYPY_CONFIG_FILE_DIR/..` assumes this checkout's depth
  under a dadaia workspace root, and an unwritable resolved target crashes mypy with
  an INTERNAL ERROR — verified). The comment and `.github/PULL_REQUEST_TEMPLATE.md`'s
  mypy checklist line now require the `MYPY_CACHE_DIR` redirect mypy itself supports —
  the same one `ci.yml` already uses, and what `dadaia ci preflight` already does
  automatically. New integration/slow test
  `tests/integration/test_mypy_local_invocation_hygiene.py` runs the PR template's
  literal documented command against an isolated copy of the real `[tool.mypy]`
  config and asserts no pollution.
- **Context/session-resolution unit tests no longer depend on an ambient
  `WORKSPACE_ROOT`** (bug `specs-resolver-context-tests-flaky-under-xdist-full-suite`,
  LOW). `core.specs_resolver._authority_workspace_root()` honours `WORKSPACE_ROOT`
  unconditionally (by design, the hook-transport channel) — ahead of, and regardless
  of, any `monkeypatch.chdir()` a test performs. Every context-resolution test file's
  isolation fixture scrubbed only the harness session-id and `DADAIA_CONTEXT`/
  `DADAIA_SESSION_ID` vars, never `WORKSPACE_ROOT` (`tests/unit/test_container.py`'s
  three `resolve_context` seam tests scrubbed nothing at all), so an ambient
  `WORKSPACE_ROOT` — inherited from the shell that launched pytest, or left behind by
  a concurrent `dadaia context bind`/`context show` sharing the real
  `.dadaia/sessions/` tree during a full-suite `-n auto` run — silently overrode every
  synthetic `tmp_path` workspace under test. Same flake class already fixed for
  `panel-e2e-readiness-flaky-under-xdist-load` /
  `panel-command-readiness-flaky-under-xdist-load`, this time isolation hardening at
  the fixture level rather than a timing bound. Centralized the isolation set
  (`CONTEXT_RESOLUTION_ENV_VARS` / `scrub_context_resolution_env`) in
  `tests/fixtures/harness_env.py` and wired it into `test_specs_resolver_resolve_context.py`,
  `test_specs_resolution.py`, `test_container.py`, `test_context_show_reflects_bind.py`,
  and `test_codex_thread_id_bind.py`.

## [0.7.0] — 2026-08-15

Release v0.10.0 (`dd-lifecycle-skills-family`).

### Added
- **The `dd-` lifecycle skill family** — seven skills, one per SDD stage, zero
  overlap, measurable style budgets: `dd-backlog-definition` (backlog curation,
  the BACKLOG.md ACTIVE/LEDGER schema, the disposition-token vocabulary, and the
  operator-gated intake protocol), `dd-release-definition`, `dd-release-implement`
  (owns the gate-cadence table), `dd-release-closure`, `dd-audit-project` (full
  merge of drift-detection), `dd-bug-registration`, `dd-bug-fix` (Arm B
  end-to-end). Three former skills renamed/merged in place; four net-new.
- **Contract test for the Codex D-CX-7 skill-reference gate** proving the `dd-`
  prefix family is validated (the rename would otherwise have degraded the check
  to a silent no-op).

### Changed
- **Always-on law dehydrated**: stage protocol moved out of `DADAIA.md` into the
  stage skills (backlog schema, hotfix flow, bug registration, watch-CI
  checkpoint); the law keeps only always-on content and points at the family.
- **Operator-gated backlog intake** (operator ADR, 2026-08-15): only the operator
  creates demand; agents route residuals to a PM intake report for operator
  adjudication; all personas and orchestration surfaces updated.
- **`ai-engineer`'s declared write surface corrected** to the real law-source
  paths (`public/data/*.md`, scaffold/template AGENTS files) — the previous
  allowlist named a non-existent directory.

## [0.6.0] — 2026-08-14

Release v0.9.0 (`push-range-denylist-scan`).

### Added
- **Push-range denylist scan at the pre-push gate**: every non-deletion ref (tags
  included) has its newly published objects scanned against three additive term
  layers — operator denylist (when present), packaged structural baseline
  (now v4, with carve-outs for RFC-2606 reserved-TLD emails, the product's own
  synthetic `workspace.local` identity, and stdlib `Path.home` call forms), and
  foreign `repos/` slugs (word-boundary, case-insensitive, self-slug excluded).
  Object reads run through a single batched `git cat-file` conversation with a
  per-blob size cap. Fail-closed on git failure; binary/oversized blobs skipped
  and counted; masked, satisfiable refusal that never echoes the matched term or
  line; `git push --no-verify` remains the single traceable bypass.
- **`--redact` output mode** on `dadaia doctor`, `dadaia context list` and
  `dadaia context show` (table and `--json`): foreign context names and repo
  slugs become stable ordinal placeholders; default output byte-for-byte
  unchanged.
- **Redaction-at-authoring doctrine** in the QA agent surface: diagnostic output
  transcribed into authored documents is captured with `--redact` or masked.

### Changed
- Packaging author email switched to the GitHub noreply form (operator decision
  during the release's own pre-PR review, whose scan refused the prior form).

## [0.5.2] — 2026-08-14

Hotfix (Arm B, `hotfix/v0.5.2`). No release ceremony.

### Fixed
- **`dadaia context alive` no longer sweeps pre-existing unrelated dirty tracked files
  into its scaffold commit** (bug `context-alive-sweeps-unrelated-worktree-changes`,
  MEDIUM). The `chore(scaffold): dadaia context alive specs baseline` commit called
  `GitClient.commit_all`, whose staging (`git add -u` + untracked sweep) is a blanket
  operation over the whole working tree — any pre-existing operator WIP on tracked files
  (e.g. a dirty `docker-compose.yml`/`supervisord.conf`) got silently folded into the
  tool-authored commit with no consent, and `git status` came back clean afterwards.
  `alive()` now tracks exactly which repo-relative paths the scaffold step itself
  created/modified (`specs/**` newly written, the individual files a merge into a
  pre-existing `specs/` actually added, `AGENTS.md`, `tests/AGENTS.md`) and stages only
  those via a new explicit-path `GitClient.commit_paths` — never `-A`/`-u` over a shared
  tree. Pre-existing unrelated worktree modifications now stay dirty and uncommitted.
  Closes the `architecture-resilience` audit finding F-10 lineage (superseded by this
  bug).

## [0.5.1] — 2026-08-14

Hotfix (Arm B, `hotfix/v0.5.1`). No release ceremony.

### Fixed
- **`ensure_workspace_venv` no longer inherits a degraded base-interpreter resolution
  for a freshly created workspace venv** (bug
  `init-venv-bootstrap-inherits-degraded-base-python`, HIGH). stdlib `venv.create()`
  resolved a NEW venv's base interpreter through `sys._base_executable` of the calling
  process; on a `--copies` venv (this workspace's own `.dadaia/.venv`), CPython's
  getpath.c re-derives that value via a landmark search for the OS-level *unversioned*
  `python3` name inside the recorded `home` directory — not the version-pinned
  `executable` its own `pyvenv.cfg` records. On a host where `/usr/bin/python3`
  symlinks to an older interpreter than the one actually running, every child venv
  silently degraded and `dadaia init` failed opaquely with "requires a different
  Python". `ensure_workspace_venv` now resolves an interpreter explicitly (its own
  `_base_executable` if it satisfies Requires-Python, else the running venv's own
  `pyvenv.cfg` `executable`, else a version-pinned `pythonX.Y` on PATH), verifies it by
  executing it, and creates the child venv via subprocess instead of the implicit
  `venv.create()`. A new pre-install post-condition also rejects an
  interpreter-mismatched venv (fresh or pre-existing/doctor-repaired) with an
  actionable message naming both versions, before ever reaching pip's bare error.

## [Unreleased] — spec release v0.7.0

Test stewardship. Lands in the same unreleased `0.5.0` package version as the spec releases
below — one dev-only dependency, no production dependency, no Python version and no
packaging contract change.

### Added
- **`dadaia-test-stewardship`, the single operational home of the test lifecycle.** A new
  universal skill carrying the intent taxonomy (CONTRACT / SENTINEL / SCAFFOLD /
  QUARANTINE, declared in the module docstring — never as a pytest marker, since the marker
  namespace already binds `contract` to a layer), the admission filter, the size tiers with
  their timeout table and the LARGE owner rule, demotion-at-closure, the deletion criteria
  with the tombstone ban and the separation of powers, the flake/quarantine pipeline,
  artifact hygiene, the health metrics with a trigger-based audit, and a parameter table
  carried as **declared adjustable defaults** so a consumer re-parameterizes without forking
  the doctrine. Projected to the canonical `.agents/skills/` home plus `.claude/skills/`;
  read natively by Codex and Kimi Code, so no per-harness derivation and no registry entry.
- **`## 8. Disciplina de Testes` in the scaffold constitution** and the new public template
  `templates/tests-AGENTS.md`, so the doctrine reaches a scaffolded workspace at law level
  and as a scoped rule file. The template is parameterized (`<ANGLE-BRACKET>` placeholders
  for the tier timeouts, the LARGE cap and the wall-clock baseline) and carries zero
  workspace-specific literals. No existing constitution section was renumbered.
- **Consumer repos receive `tests/AGENTS.md` at `alive()`** — copied only when `<repo>/tests/`
  is a real directory (a symlinked `tests/` is refused) and no `tests/AGENTS.md` exists. The
  copy never creates the directory and never overwrites an operator file.
- **Per-test timeouts by tier** via the new dev dependency `pytest-timeout`: unit 10 s,
  contract 30 s, integration 60 s, e2e 120 s, applied at collection and never overriding an
  explicit `@pytest.mark.timeout`. A test that needs more time is mis-tiered — the tier is
  what gets fixed.
- **Two markers, `flaky` and `quarantine`**, moved across all six marker surfaces in one
  change. A `quarantine` mark without `bug="<bug-slug>"` **refuses collection**, with the
  actionable message printed to stderr before the raise so it survives an xdist worker
  crash; a contract test pins `pyproject.toml`'s marker set against `conftest.py`'s so the
  surfaces cannot drift apart silently.
- **The panel E2E retry became loud.** A Playwright JSON reporter writes outside the repo
  tree and a CI step fails the job on any `passed`-after-retry result unless the test is
  registered as quarantined, naming the offending spec. The step is fail-closed: a missing,
  empty, malformed or non-numeric report exits 1. Demonstrated once on the branch with a
  deliberately flaky throwaway spec, removed in the same task.

### Changed
- **`DADAIA.md` §6 states the test lifecycle once**: intent and size declared at birth (an
  undeclared test is SCAFFOLD and expires); demotion is a step of release closure; the
  implementer never prunes to go green — pruning is a `qa-engineer` verdict with `file:line`
  evidence, executed by `software-engineer`; tombstone tests and expired SCAFFOLD are slop;
  test-artifact capture is failure-gated. Plus two sentences elsewhere: the never-delete law
  is **scoped to bugs and backlog only** (tests are prunable under the criteria), and a
  quarantine carve-out inside *Push green* — a green run with quarantined tests is green, an
  **unregistered pass-on-retry is a failure**. The law names no number and no marker; those
  live in the skill and in the repo. Always-on cost +221 tokens against a +400 cap.
- **One coverage stance, four sites.** The 80 % floor on `unit or contract` is a CI gate and
  a by-product metric — never an acceptance target, never a reason to write a test, never a
  score anchor. `drift-detection`'s Dimension E is rewritten off line-coverage anchors onto
  detection quality (intent declared, demotion performed, flake within ceiling, quarantine
  within cap and unexpired, LARGE owned). The gate itself is byte-unchanged.
- **Every gating selector excludes the quarantine lane** — six in `ci.yml`, four in
  `release.yml`, and the pre-push preflight's base arguments — so a quarantined test runs
  only under an explicit `-m quarantine` diagnosis invocation. `--durations=25` on the unit
  and unit+contract coverage jobs, and every pytest job carries a `timeout-minutes` ceiling
  ratcheted against the frozen baselines, so a budget change is a reviewable diff.
- **`qa-engineer` is verdict-only on curation** and its `write_allowlist` narrows from
  `tests/**` to `tests/e2e/**` plus the `alpha-N` review file, reports and handoffs, ending
  a standing contradiction between its frontmatter and its body. `software-engineer`
  **executes** curation verdicts, quoting the evidence in the commit message.
  `dadaia-release-closure` gained the demotion + disposition block, so demotion-at-closure
  finally has somewhere to land; `tests/README.md` collapsed to `## Commands` plus one
  pointer, ending its duplication of `tests/AGENTS.md`.

### Removed
- The dead `--ignore=tests/performance` in the CI preflight and the unit assertion pinning
  it — the directory no longer exists.

### Fixed
- Memory told the truth again: the stale "~2,100 collected tests" is now the measured
  2,123 collected / 55 LARGE, and `pytest-xdist` / `pytest-randomly` are documented in the
  tech stack, having been in use through `-n auto` without ever being listed.

## [Unreleased] — spec release v0.6.0

Gitflow standardization. Lands in the same unreleased `0.5.0` package version as the spec
releases below — this release changes no dependency, no Python version and no packaging
contract.

### Added
- **`dadaia-gitflow`, the single operational home of the git contract.** A new universal
  skill (89 lines) carrying the four-branch table, a seven-row stage table mapping every
  lifecycle stage to its branch, commit cadence, merge target and push trigger, the two
  merge milestones with their mandatory post-merge sequence, the hotfix PATCH-mint rule, and
  an explicit split between what is mechanically enforced and what is discipline. Projected
  to the canonical `.agents/skills/` home plus `.claude/skills/`; read natively by Codex and
  Kimi Code, so no per-harness derivation and no registry entry.
- **`pr-source-guard`**, a required check on `main`: any pull request targeting `main` whose
  head is not exactly `develop` fails and is mechanically unmergeable. The fork-controlled
  head ref is bound through `env:` and compared as a quoted literal, never interpolated into
  a shell string.

### Changed
- **`DADAIA.md` §5/§6 state one git contract.** Four branch patterns and no fifth — `main`,
  `develop`, `feature/{M.m.p}`, `hotfix/{M.m.p}` with PATCH ≥ 1; `develop` is the only
  pushable branch, feature and hotfix branches are local-only, and `main` advances only via
  a PR from `develop`. Stage placement, the two-milestone merge cadence
  (definition-trio `Approved` and ship, each followed by a diff-based security review of
  `origin/develop..develop` and a push of `develop`) and the finalization order
  memory → CLOSURE → archive are stated once at law level; every other skill and agent
  references the skill instead of restating it. Always-on cost +389 tokens against a +400
  cap.
- **BREAKING — the pre-push chokepoint enforces branch policy.** Any pushed ref other than
  `refs/heads/develop` is refused, branch names are validated against the four patterns, a
  refspec aiming local `develop` at another remote ref is refused, a local ref that is not a
  branch head gets its own diagnosis, and an unparseable stdin line now fails **closed**
  (the one traceable bypass, `git push --no-verify`, is named in the message). Tag pushes and
  branch deletions keep their carve-out, so publishing is unaffected. *Consumer workspaces
  with no `develop` branch, or with `release/*`-style branch names, will get hard push
  refusals after upgrading; bootstrap a `develop` branch first.*
- **The push-gate security verdict is keyed to the develop delta** — an APPROVED
  `security-reviewer` handoff covering `origin/develop..develop` — instead of a bare per-ref
  sha match. `security-reviewer` admits exactly one push-gate scan target, the diff; a
  full-tree scan survives only in the audit lane.
- CI push triggers are `main` and `develop` only. The `feature/**` and `hotfix/v*` triggers
  and the push-triggered `hotfix-branch-name` job are retired — those branches are
  local-only, and the PATCH ≥ 1 pattern now lives in the chokepoint validator, at the
  boundary that actually exists.

### Removed
- **The hotfix *release* ceremony is revoked.** A bug fix is Arm B in full, run on
  `hotfix/{M.m.p}`; at merge into `develop` the same commit bumps `pyproject.toml` and adds
  the `CHANGELOG.md` entry. No hotfix SPEC, PLAN, TASKS or CLOSURE, and no
  `specs/releases/<id>/` directory. The record is the bug ledger's `resolved` event plus
  that CHANGELOG entry. `product-engineer` states the revocation explicitly so the ceremony
  is not restored as a perceived regression; removal of the now-dead verb and templates is
  queued in the backlog.
- The operational restatements of the branch model across four skills and seven agents —
  relocated to `dadaia-gitflow`, proven by a relocation grep run independently by the author
  and by QA.

### Fixed
- The four dangling `release-governance` citations (two skills, two package modules) now
  cite `DADAIA.md` §5 or `dadaia-gitflow`.
- The scaffold constitution gained `## 11. Checkpoints de Revisão` and
  `## 13. Propriedade da Memória`, so every `constitution §N` citation across the shipped
  agents resolves.
- `scaffold/releases/README.md` states the canon release-directory regex
  `^v\d+\.\d+\.\d+$` — the previous expression rejected `v0.6.0` itself — and its `ACTIVE.md`
  block matches the v2 schema including the optional `segment:` line.
- `ai-engineer` inventories the real `public/scripts/` contents (5 files, 3 shell) instead
  of claiming `pre-push-ci-gate.sh` is the only asset there.

## [Unreleased] — spec release v0.5.0

Lands in the same unreleased `0.5.0` package version as spec release v0.3.0 below.

### Removed
- **The four competing context-resolution ladders and the bind-epoch marker
  subsystem.** `core.specs_resolver.resolve_context()` is now the single authority
  implementing the `DADAIA.md` §3 rung law verbatim (rung 0 caller input / explicit write
  target, rung 1 `DADAIA_CONTEXT`, rung 2 this session's own live record keyed by the
  harness-native session id, rung 3 the repo containing the cwd). The CLI seam, the SDD
  gate, `container` and the ctx-inject hook all consume it. Deleted with the ladders: all
  three marker-attribution algorithms, the `session_identity` marker writers/readers,
  `sdd_post_gate._adopt_attributed_bind`, `.dadaia/states/bind_epoch/`, and
  `cli._specs_resolution.current_ancestry_pids` — 132 occurrences across 18 files → 0.
  `core/specs_resolver.py` went 369 → 202 lines; the production package is net −194 lines
  across the release.
- The `DADAIA_SESSION_ID` **resolution** channel (it survives only as a session identity
  for the CLI/hook heartbeat), the dead `DADAIA_AGENT_RUNTIME` alias (zero writers), the
  hardcoded self-hosting-slug rung, the env pop/restore workaround, and the `cwd/specs`
  fallback in `resolve_specs_dir`. Resolution now reads one environment variable:
  `DADAIA_CONTEXT`.

### Changed
- **Context-memory injection triggers on the session record's `bound_at`** instead of a
  marker mtime. One intended behavior difference: a **same-context re-bind now
  re-injects**, so a mode or release change reaches a live session.
- **Kimi Code binds through `DADAIA_CONTEXT` exported at harness launch** (rung 1) — the
  harness exposes no session-id environment variable. `dadaia context bind` now prints a
  loud warning when it can neither key a harness-native record nor see `DADAIA_CONTEXT`,
  so a binding can never become a silent no-op.
- `DADAIA.md` §3 amended for precision and re-projected; the skills and
  `CONSUMER_VALIDATION_RECIPE.md` teach the three rungs, the plain-shell path and the kimi
  launch-env profile.
- The import-linter contract `bind-resolution-seam-is-a-single-home` rewritten for the new
  seam: exactly three sanctioned direct importers (`cli._specs_resolution`, `container`,
  `hooks`), still zero `ignore_imports`. Hooks import the authority directly by law — no
  hook imports `container`, pinned by a new attesting import-surface test (hook write-path
  latency 2.25 s → 0.46 s).

### Fixed
- **`dadaia specs doctor` is satisfiable again.** A bug-ledger coherence violation is now
  reported only while no later compensating `reported` event exists for the same `bug_id` —
  the append-only store's own vocabulary heals its history, while per-event enforcement is
  unchanged and a fresh uncompensated violation still ERRORs. Two legal appends healed the
  one historical row; the doctor exits 0 on the self-hosting context for the first time.
- Install-ledger relpaths are validated in `LedgerEntry.__post_init__` — empty, absolute,
  `..`-bearing, backslashed and non-normalized POSIX forms are rejected at the one
  construction authority, covering both the prune loop and the foreign-projection scan
  (CWE-22 class).
- `DoctorLine.render()` escapes control characters, so no producer can forge a second
  physical doctor line (CWE-117).
- The `entities-derivation` verifier emits a typed `ENT-DERIVE-1` error line for
  malformed-but-valid JSON shapes instead of letting `AttributeError`/`TypeError` escape.
- The kimi telemetry reader contains `sessionDir` lexically against the index parent before
  `stat`, degrading through its existing `OSError` branch; ships with the reader's first
  test file.
- A new `remove_legacy_bind_epoch_state` install migration sweeps orphan
  `.dadaia/states/bind_epoch/` markers left by earlier releases (retained one release).

## [0.5.0] — Unreleased (spec release v0.3.0)

### Removed
- **Removed the dadaia-workflows engine entirely.** The four `dadaia lifecycle`
  Python workflows (backlog-definition, release-definition, implementation-reviews,
  audit), the Layer-2 worker runtimes (codex/pi/claude-sdk/fake adapters,
  headless adapter base), workflow model policy + profiles, lifecycle fragments and
  personas assets, the lifecycle run store, workflow handoff models/doctors, the
  panel Workflows and Model-policy tabs, the `dadaia reports workflow-*` verbs, the
  certification `workflow-*` checks, `features/ai_surface`, and every related test
  (~52k LOC total). The SDD flow (Arm A) is now agent-dispatched and
  document-governed — SPEC/PLAN/TASKS + ACTIVE.md + the deterministic gate and git
  chokepoints are unchanged. Rationale: the bug-ledger audit measured 200/416 bugs
  (48%) in this subsystem with a 96% additive-fix ratio and 0.48-day median
  family recurrence; deleted surface goes quiet, patched surface does not.
- `dadaia-capabilities-v1` schema replaced by **`dadaia-capabilities-v2`** (breaking):
  the required `workflows` key and the certification `deterministic_fake_workflows` /
  `live_harness_canaries_required_for_release` constants are gone.

### Changed
- **`public_assets` install de-flagged**: `install()` now resolves its arguments once
  into an immutable `InstallPlan` and runs an ordered, flag-free step pipeline
  (`OverwritePolicy` replaces `force: bool` internally; `scope`/`only` select steps).
  Public port signatures and install output are byte-identical.

## [0.1.24] — Unreleased

*Unpublished-internal (T-043-48/FR31, SPEC A31.3): no `0.1.24` was ever published to
PyPI — verified against `https://pypi.org/pypi/dadaia-workspace/json` (13 published
versions, `0.1.0` through `0.4.1`). Kept exactly as written; heading neither removed
nor renamed.*

### Removed
- **Removed OpenCode support entirely (both agentic layers).** The OpenCode entry
  harness, the `OPENCODE_RUN` Layer-2 worker kind and its adapter, the `.opencode/`
  projection target, `opencode.json`, the OpenCode gate plugin, and all OpenCode
  references across code, tests, docs, and the AI surface are gone. The supported
  harness set is now exactly **Claude Code, Codex, and PI**.

## [0.1.7] — 2026-06-13

*Unpublished-internal (T-043-48/FR31, SPEC A31.3): no `0.1.7` was ever published to
PyPI — verified against `https://pypi.org/pypi/dadaia-workspace/json` (13 published
versions, `0.1.0` through `0.4.1`; the real published lineage runs `0.1.6` directly to
`0.2.0`). A `v0.1.7` git tag exists (`fb03d1ad`, 2026-06-13) but no corresponding
PyPI upload was ever made. The prose below's "the single published version after
`0.1.5`" claim is therefore superseded by this annotation, not corrected in place —
kept exactly as written; heading neither removed nor renamed.*

Consolidated release: the single published version after `0.1.5`. It folds in all
work from the never-tagged `0.1.6`–`0.1.10` development line — cross-platform
support, the process-execution layering law, spec/memory fidelity, the full
workspace-audit remediation, and panel/scaffolder/git security hardening — shipped
under one version through the release-candidate gate rather than as a string of
per-fix releases.

### Added
- **Cross-platform support (Linux / macOS / Windows).** `core/platform.py`
  platform-detection seam (sole `sys.platform` call site) + a port/adapter boundary
  for OS-sensitive domains: file locks (fcntl / msvcrt), telemetry refresh lock, file
  permissions (chmod / `icacls`), process probe, and signals/shutdown. New
  `dadaia_workspace/hooks/` Python governance package replaces the bash hooks so SDD
  governance is enforced on stock Windows (no Git Bash required). 3-tier resilience
  contract (fail-loud security / degrade-with-log / unsupported-at-construction).
  `import-linter` contracts enforce the layering law in CI.
- Phased 3-OS CI matrix: an importability-smoke job (Windows + macOS) plus
  Windows/macOS unit and contract legs (Ubuntu remains the hard gate).

### Changed
- **Model strategy unified on the registry single source** (`core/model_registry`):
  `MODEL_MAP` / `PRICING_TABLE` are derived views; public doctor validates agent
  `model:` frontmatter + key-set sync. Deep-tier personas (product-engineer,
  qa-engineer, ai-engineer, software-architect, project-auditor) and the
  dispatch-tier personas (software-engineer, security-reviewer, code-reviewer) all
  run `claude-opus-4-8`.
- Process-execution layering law completed: `features/` modules no longer import
  `subprocess` directly. New `ProcessRunner` Protocol
  (`core/protocols/process_runner.py`) with production adapter
  (`infrastructure/subprocess_runner.py`), consumed via DI by `import_`,
  `ci_preflight`, `specs/doctor`, and `server_registry`; `import-linter` contract
  `features-no-subprocess` enforces it. `container.py` platform branching reads the
  `PLATFORM` capability singleton.
- Bash hook quartet retired; Python hooks are the sole gate surface (PreToolUse
  scoped to write tools; Bash-tool writes documented out of the determinism envelope
  with doctor backstops).
- AI surface (AGENTS.md, rules, skills, personas) rewritten to describe real
  enforcement vs discipline (14 contradictions fixed); memory + constitution §8
  rewritten to the merged kernel. Agent persona parity pass: `[SCOPE ERROR]` redirect
  block in all 9 core personas; report-emission prose deduplicated to
  `workspace-protocol §4`; vestigial `opencode_model` frontmatter keys removed.
- `Operating System :: OS Independent` classifier corrected to
  `Operating System :: POSIX :: Linux` until the 3-OS CI matrix graduates to a hard
  gate.
- All text I/O specifies `encoding="utf-8"` (Windows cp1252 corruption fix); JSON
  stores route through a single `_atomic_write_text` chokepoint using `os.replace`.
  venv executable paths resolved via the platform seam (`Scripts/python.exe` on
  Windows).
- Test architecture: harness-env fixture contract (hook behavior tests run as real
  subprocesses; `DADAIA_*` setenv + hook-import ratchets at zero baseline), two-actor
  concurrency e2e asserting on lock-file history, drift-ratifying tests killed,
  consistency-contract + lifecycle-asymmetry policies.

### Fixed
- SDD gate classifier re-rooted context-relatively: ADDITIVE/MEMORY/FROZEN classes
  now live inside `repos/<slug>/` (unmatched in-repo ⇒ MUTATING, never UNGATED);
  symlinks canonicalized before classification. Kills the
  lease-theft-by-additive-write CRITICAL.
- Lease liveness = TTL + PID veto: holder records a long-lived harness pid
  (payload/getppid); TTL-stale + alive ⇒ yield (no takeover), dead ⇒ takeover; renew
  runs inside the same O_EXCL CAS (race fixed); heartbeat renews on every PostToolUse
  from the harness-native session id (Claude `*` matcher, Codex match-all).
- Session identity consolidated into a single owner module (`session_identity`); bind
  `--mode` optional (default read), persisted in the session record + context
  incumbent pointer; gate mode resolution env → record → live-incumbent →
  IMPLEMENTATION; READ binds are non-acquiring.
- `dadaia ci preflight` no longer self-pollutes (ruff `--no-cache`, mypy cache
  redirected, pollution guard = session snapshot diff) — the pre-push gate passes
  end-to-end; pre-push hook probes the workspace venv (`$DADAIA_BIN` → walk-up →
  poetry → repo venv, fail-closed).
- specs doctor ledger invariants (SPEC-DOC-024..029): phase↔markers,
  CLOSURE-before-archive, unique release ids, naming canon, constitution ref
  resolution, lease↔session coherence.
- Spec/memory fidelity: all 34 confirmed findings of the drift audit resolved —
  memory atoms document the real doctor check codes, the Python-hook SDD gate, the
  hard-gated 3-OS CI matrix, the full CLI/protocol inventory, and a roster without the
  phantom `researcher` agent.
- The CLI is now importable on Windows: the unconditional top-level `import fcntl` in
  the locking and telemetry modules (which crashed every `dadaia` invocation at
  import) is removed and delegated to platform adapters.
- Windows security no-ops closed: the panel auth token is owner-only via `icacls` or
  the panel refuses to start (CWE-732); `/proc` scans and `os.getuid` degrade safely
  off-Linux.

### Security
- Panel HTTP handler: enforce Bearer auth on workspace-sensitive routes that were
  previously served by the unauthenticated dispatch loop — `/reports/<path>`,
  `/api/panel-status`, `/api/contexts`, `/memory/<slug>/<path>`,
  `/memory-view/<slug>/<path>` — whenever the panel is NOT loopback-bound (defense in
  depth; loopback keeps the zero-friction local default). (F-01/F-02/F-04)
- Scaffolder renders templates with a Jinja2 `SandboxedEnvironment`, blocking template
  access to Python internals. (F-03)
- `GitSubprocessClient.clone` refuses unsafe URLs (`ext::` transport and
  option-injection via a leading `-`) before invoking git. (F-05)
- Panel loopback auth bypass removed (tokenless sensitive API ⇒ 401 even on
  127.0.0.1; tokenized-URL handoff, token file modes re-tightened to 0o600).
- `context dead` refuses untracked files without `--commit`; `--commit` runs a
  structural secret scan (incl. cert/key file suffixes) before any push.
- public-privacy gate fails closed: packaged baseline structural denylist scans even
  without an operator denylist.

## [0.1.4] — 2026-06-03

### Added
- Executable pytest taxonomy (`unit`/`contract`/`integration`/`e2e`/`slow`/`tmp` markers), a `tests/contract/**` public-contract layer, and a `tests/tmp/**` quarantine excluded from default collection (`test-suite-architecture`).

### Changed
- Coverage instrumentation removed from default pytest `addopts` (fast local default); coverage now enforced only by an explicit CI job. CI split into per-layer jobs (lint, typecheck, unit-fast, contract-coverage, integration, e2e-python, e2e-panel).

### Security
- Removed the last hardcoded private identifiers from shipped source: the public-privacy denylist no longer embeds operator-specific values. Terms are now loaded at runtime from outside the published package (`$DADAIA_PRIVACY_DENYLIST` or `<repo_root>/.dadaia/states/privacy_denylist.json`); the library ships with an empty default (dev-guardrail rule #4).
- Purged residual private identifiers from the full git history and genericized changelog entries that previously enumerated them.

## [0.1.3] — 2026-06-03

*Unpublished-internal (T-043-48/FR31, SPEC A31.3): no `0.1.3` was ever published to
PyPI — verified against `https://pypi.org/pypi/dadaia-workspace/json` (13 published
versions, `0.1.0` through `0.4.1`). Kept exactly as written; heading neither removed
nor renamed.*

### Security
- Removed two private academy modules (12 files) from the published wheel — they contained private-infrastructure operational docs.
- Purged private project identifiers (admin IP, hostname, and internal project/infrastructure slugs) from library source, tests, and fixtures; replaced with generic placeholders throughout.
- Removed hardcoded personal absolute paths (`/home/<user>/…`) from tests and fixtures.
- Re-seeded `sessions_seeded.sqlite` telemetry fixture to strip private session data.
- Genericized a private example in `core/workspace_resolver.py` docstring (shipped source).
- Neutralized canonical assets for open-source consumers: `public/data/AGENTS.md` language default changed to language-neutral; removed leaked operator-infra examples from the `dadaia-grill-me` skill.
- Trimmed bloated canonical rules to concise imperative form: `dadaia-workspace-dev-guardrail` 134→63 lines, `tmp-file-guardrail` 79→47 lines, `plugin-scope` 35→17 lines (removed dangling `ADR-X7` reference).
- Verified: built wheel + sdist contain zero private-identifier leaks; full test suite green (2404 passed, 88.69% coverage).

### Added
- Markdown-memory source (`memory-markdown-source-v1`): product memory is now `.md` atoms with YAML frontmatter; panel renders via `mistune`; deleted renderer/schemas/HTML templates from the old YAML/HTML memory approach.
- Panel Kanban tab: task-state board (`[ ]`/`[-]`/`[x]`) with `/api/kanban` endpoint; handoff verdict gate enforced at panel level (`panel-kanban-v1`).
- Spec-context tree-v2: `ALIVE`/`DEAD` context states, new verbs (`bind`/`unbind`), per-release session locks with `acquire`/`release` semantics (`spec-context-tree-v2`).
- Per-release TOCTOU-hardened session locks: `Impl-XOR-Review` lock enforcement with stale-lock detection and temp-race fixes (`r2-lock-toctou-hardening-v1`).
- `ctx-inject v2`: `context use` → `bind` rename; `primary_context.json` retired from hook; `ctx-inject.sh` updated to v2 context resolution.
- `dadaia public stage` sanitization: defaults for new workspaces scrubbed of private agentic config.

### Changed
- `specs/` carved out of the public repository: marked untracked + added to `.gitignore`; private infra paths and project slugs that had leaked via the specs tree are now excluded from the wheel and sdist.
- `public/data/AGENTS.md` language default is now language-neutral (was "Portuguese (BR) by default").
- GitHub Actions SHA pins corrected: malformed `actions/download-artifact` SHA in `release.yml` fixed; all action pins refreshed.

### Fixed
- `release.yml`: corrected malformed `actions/download-artifact` SHA pin that broke the trusted-publishing release job.

### Removed
- Two private academy modules removed from the `dadaia_workspace/` package tree (private infra docs; 12 files).

## [0.1.1] — 2026-05-23

### Added
- 21-agent universal topology: ai-engineer, software-engineer-python, software-engineer-node, data-engineer, data-analyst, data-architect (6 new personas since 0.1.0); all agents carry TOML projections for Codex.
- Codex orchestration parity: `_install_codex_agents()` generates `.codex/agents/*.toml` per agent with model mapping (Claude→Codex identifiers); `_install_codex_rules()` projects only frontmatter-bearing rules; `CodexAgentDispatcher` with parallel best-effort dispatch; doctor checks D-CX-1..5 for Codex drift.
- Handoff schema v1.1: `scope`, `metrics`, `findings[].detail_md`, `findings[].fix_recommendation` fields; CLI hard-error on missing `findings[]`; `dadaia reports lint` subcommand for orphan/oversized/missing-fields detection.
- Bug reporting infrastructure: `bug_reporter.py`, `.dadaia/bugs/reported.json` persistent store, CLI exception handler via `_safe_app()`, doctor persistence via `report_doctor_finding()`, open-bug surface during `dadaia specs` release creation.
- Doctor `[warn] git-dirty` check: detects uncommitted edits in `public/` working tree (blind spot for the doctor diff).
- Workspace panel r5: 7-tab canonical order (Projects, Agents, Workflows, Sessions, Reports, Academy, Settings), Projects tab redesign, Reports tab, Academy tab (infrastructure), logo redesign, dark-mode token coverage.
- DEV workspace self-reference section in `dadaia-workspace-dev-guardrail.md` (4 invariants for the editable-install loop).
- Spec-refinement workflow v0.3.0: `research_evidence` stage (researcher) added before `discovery`; `spec_write` stage post-synthesis.
- `dadaia public doctor`: `[not-applicable]` status for logical type mismatches (e.g. workflows in Codex runtime); codex rules filter (behavioral prose rules excluded).
- Runtime codex adapter skills (`runtime/codex/design-ctx/SKILL.md`, `runtime/codex/frontend-ctx/SKILL.md`) for plugin-scoped Codex surface.
- Shared skills: `frontend-design`, `frontend-implementation-quality`, `design-report-quality-gate`, `design-reference-research`, `ux-ui-review`.

### Fixed
- CLAUDE.md is now a 1-line stub delegating to AGENTS.md (T-41); no longer a source copy — reduces noise in consumer repos.
- 19 pre-existing test failures resolved: schema v1.1 fixture gaps, stale model identifiers in test fixtures (`claude-sonnet-4-5`→`claude-sonnet-4-6`), T-41 CLAUDE.md stub invariant, stale EXPECTED_SKILLS set, `commands/` staging dir removal, behavioral-prose rule excluded from `.codex/rules/` projection, workflow v0.3.0 stage ordering in e2e test.
- 4 `dadaia context deactivate` bugs: git subprocess upstream tracking, service layer error handling.
- Init legacy resolver replaced with `resolve_workspace_root_for_init`; no longer errors on un-initialized workspaces.
- CSP `script-src` unsafe-inline replaced with SHA-256 hash in panel server.
- SQLite dead tables dropped via migration 6; telemetry service hardened.
- Exit code 3 on uninitialized workspace for `dadaia reports validate` (workspace resolver moved inside try).

### Changed
- All agents default to `claude-sonnet-4-6` (ADR-X4); ai-engineer moved from Opus to Sonnet; researcher uses `claude-haiku-4-5-20251001`.
- `AGENTS.md` is the canonical guardrail file; CLAUDE.md is a 1-line pointer (Option C / T-41).
- Skills split: 16 universal skills after removing game-*, devops-gitflow-governance, devops-deploy-strategies, architect-*, github-actions-pipelines, security-audit-protocol.

## [0.1.0] — 2026-05-14

### Added
- `dadaia` CLI: `init`, `context {create, list, show, activate, deactivate, promote, delete, use}`, `repos`, `public {stage, install, doctor}`, `doctor`, `academy`, `export`, `import`, `orchestrate {list, show, run, status, resume}`.
- Spec Context Project model (v4.0): multi-active contexts, single `is_primary` flag, JSON-backed state.
- Universal agentic assets: 6 agents (`product-engineer`, `software-architect`, `software-engineer`, `qa-engineer`, `devops-engineer`, `game-developer`), 17 skills, 4 commands, 2 rules.
- Cross-tool parity for Claude Code, OpenCode, Codex, and `.agents/`.
- Workspace portability: `dadaia export` / `dadaia import` with branch tracking.
- Multi-Agent Orchestration v0.1 — `workflows/` first-class asset type, durable run state (`manifest.json` + `events.jsonl`), 4 dispatchers (Claude/CLI/OpenCode/Codex), 2 seed workflows (`spec-refinement`, `tdd-cycle`).
- `input_contract` block in every agent frontmatter (Handoff Schema v1).
- `[partial]`/`[unsupported]` doctor status classification per runtime.
- CI workflow (`.github/workflows/ci.yml`) with lint, typecheck, test, pr-title jobs.
- Release workflow (`.github/workflows/release.yml`) with OIDC trusted publishing to PyPI.
- SDD Gate v2 (`sdd-spec-gate.sh`): gates edits to `repos/<primary_slug>/` (active Spec Context), requires `[-]` IN PROGRESS task marker in TASKS.md, meta-edit bypass for spec files (TASKS.md, PLAN.md, SPEC.md), fail-open on any internal error.
- Task State Contract (RF-CONV-006): 3-marker convention `[ ]`/`[-]`/`[x]` with `dadaia-task-manager` skill propagated to all 6 agents.
- Coverage gate: `--cov-fail-under=80`; current coverage 82%+ across unit + integration tests.

### Fixed
- BUG-002: `ctx-inject.sh` and `sdd-spec-gate.sh` now resolve `WORKSPACE_ROOT` via their own script path; no longer depend on git rev-parse or `$HOME`.
- BUG-003: `dadaia import` now rewrites absolute workspace paths in `.claude/settings.json`, `.codex/hooks.json`, and `.opencode/opencode.json` after extraction (`patch_json_paths` phase).
