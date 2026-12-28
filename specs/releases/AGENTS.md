# specs/releases/ — Release Rules

Scope: this file governs only `specs/releases/`.

- `RELEASE_PY` below is `python3 .agents/skills/dd-release-implementation/scripts/release.py` — the writer of every `_RELEASE.json` field; only `summary` and a `note` are hand-written (`dd-release-implementation`'s `RELEASE-EVENTS.md`).
- `phase` and each milestone move only by a `RELEASE_PY` verb (`--help` lists them).

- Exactly ONE live release directory, ever: a bare SemVer id, created only by `RELEASE_PY new <id> --specs <specs-dir>`,
  which writes the next `rc-<N>/SPEC.md` + `_RELEASE.json` (DEFINITION) in one transaction and refuses a second one.
- The release has OPEN scope: it grows by CANDIDATES, each born by `RELEASE_PY new <id> --specs <specs-dir>` in its own `rc-<N>/`.
- Canonical release state: `_RELEASE.json` — one mutable document (`phase`/milestones) plus an append-only `log`.

## 1. Structure

- `<release-id>/` — the live release: only `_RELEASE.json` at its root, one `rc-<N>/` per
  candidate; `specs/AGENTS.md` §1 is the canonical candidate-artifact set. The live candidate
  is the last milestone's, the next one in `DEFINITION`, the highest `rc-<N>/` before any milestone;
  every lower one is history and retains the shape it closed with.
  A flat candidate set at the root is off-canon (TREE-8).
- `_archive/**` is history: read-only history.

## 2. Authoring rules

- One `**Origin:**` line per SPEC, the first counting: `operator-demand`, or `backlog:<ids>; bugs:<ids>; findings:<ids>`, each kind at most once, a finding id in full (`<audit-id>-F<nnn>`); `RELEASE_PY check --specs <specs-dir>` judges it and traces each id back.
- SDD lifecycle order PER CANDIDATE: grill -> SPEC (Draft) -> PLAN, when the candidate needs one -> one operator approval per candidate -> implementation -> closure (`dd-gitflow-default` step 8) -> promote at publication (step 10).
- Full arc, gate cadence, the step-by-step ladder: `dd-release-implementation`'s `RC-FLOW.md`.
- A candidate is closed: created, implemented, or cancelled into the next; never amended (shape 8 records approval only); a new AC goes to the next rc.
- A candidate is defined in its own `rc-<N>/`, authored in its `wt-rc` tree (`worktrees/AGENTS.md` §1): rc N+1 is drafted there while rc N implements and enters by `RELEASE_PY new <id> --specs <specs-dir>` at rc N's CLOSURE;
  one rc implements at a time.
- A release names its scope in one sentence when it opens, a `note`; it has no size cap, and the main thread proposes closing it when that sentence is delivered.
- The memory pass runs once per concluded release (`specs/memory/AGENTS.md`); where the project cannot publish, it runs on the operator's order.
- The operator picks from the backlog and may leave an ordered queue at any approval, a `note`; when a candidate merges, the main thread defines the next of the queue up to his approval and lists it under what waits for him (`dd-manager-orchestration`, heading "What reaches the operator").
- Recommended size, never a gate: SPEC.md within 24 KiB.
- Release ids are bare SemVer (`^\d+\.\d+\.\d+$`).

## 3. Jobs — the auditable trace

- Read the SPEC, and the PLAN when there is one, before implementing; the approval precondition's home is `specs/AGENTS.md`. Jobs and their results: `dd-release-definition` §5.
- A parallel job's `W:` is exact: every file it touches, with derived files it re-records; the commit body names each file and why.
- A candidate that holds `rc-<N>/tasks/job<n>.md` files works by them until it closes.

## 4. _RELEASE.json

- The active release's phase is its `phase` field — read directly.
- Who sets which milestone, and the exact shape per field: `dd-release-implementation`'s `RELEASE-EVENTS.md`.

## 5. Promote

- Promote is the integration → principal merge (`dd-gitflow-default`, step 10); `RELEASE_PY ship --specs <specs-dir>` records it: `shipped`, one `delivered` histo line, the whole release directory moved to `_archive/<id>/`, never deleted.
- Version, CHANGELOG and tag belong to the project's own release pipeline; no verb and no agent mints a version.
