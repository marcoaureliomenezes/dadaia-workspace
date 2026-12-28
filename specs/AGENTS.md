# specs/AGENTS.md — Spec Context Rules

Scope: this file governs only the `specs/` tree of one Spec Context Project.

- Every path here is MUTATING, `memory/` included; how a write lands: the root `AGENTS.md` map §3.

## 1. Canon and status

- `Approved`, `In review`, `Draft` are the canonical status tokens — keep them as-is, in any language; `release.py phase` matches `**Status:** Approved` literally.
- The tree holds only these members; `.dadaia/.venv/bin/dadaia doctor` flags anything else, and no stray root archive directory or dotfile is canon.

| Area | Members |
|---|---|
| root | `AGENTS.md constitution.md memory/ releases/ backlog/ bugs/ audits/ ADRs/` |
| `memory/` | `AGENTS.md ARCHITECTURE.md QUALITY.md product/` |
| `memory/product/` | `index.md <area>/<slug>.md` |
| `releases/` | `AGENTS.md _archive/ <M.m.p>/` |
| `releases/_archive/` | `releases_histo.jsonl <M.m.p>/**` |
| `releases/<M.m.p>/` | `_RELEASE.json rc-<N>/` |
| `releases/<M.m.p>/rc-<N>/` | `SPEC.md PLAN.md` |
| `backlog/` | `AGENTS.md BACKLOG.json _archive/backlog_histo.jsonl research/<slug>.md` |
| `bugs/` | `AGENTS.md BUGS.jsonl _archive/bugs_histo.jsonl` |
| `audits/` | `AGENTS.md _archive/audits_histo.jsonl <YYYYMMDD-slug>/` |
| `audits/<YYYYMMDD-slug>/` | `AUDIT.md FINDINGS.jsonl` |
| `ADRs/` | `AGENTS.md decisions.jsonl` |

## 2. Load order

- Ground the session with `dd-spec-navigator` — context, memory bootstrap, live release state, then the current candidate's SPEC and, when it has one, its PLAN.
- `_archive/` and `backlog/` are history and intake; neither is an approval.

## 3. Before implementing

- The live release's `_RELEASE.json` `phase` reads `IMPLEMENTATION`: `release.py phase` enters it only when the candidate's SPEC, and its PLAN when it has one, carry `**Status:** Approved`.
- The work is in the SPEC's acceptance, or a result of its job; a job the PLAN marks parallel writes only its `W:`.
- Any item missing: stop and emit the §7 `[SDD BLOCKED]` block naming it. A defect fix on a closed `wt-rc` (`specs/bugs/AGENTS.md`, Resolution) and a `wt-change` tree (`worktrees/AGENTS.md`) need none of these.

## 4. Artifact authority

| Path | Writer |
|---|---|
| `constitution.md` | operator, or `dd-product-engineer` under approved governance work; amended in one commit that quotes the operator's words, in the turn he rules; no ADR |
| `releases/<id>/_RELEASE.json` | `python3 .agents/skills/dd-release-implementation/scripts/release.py`; `log` entries per `dd-release-implementation`'s `RELEASE-EVENTS.md` table |
| `releases/<id>/rc-<N>/{SPEC,PLAN}.md` (read-only after its closure; archived whole at promote) | `dd-product-engineer` (SPEC), `dd-sw-engineer-sr` (PLAN) |
| `memory/**` | `dd-product-engineer`; phases and tiers: `memory/AGENTS.md` §1 |
| `backlog/**` | `dd-product-engineer`; entries exit by `backlog.py exit` (`dd-backlog-definition`) |
| `bugs/**` | `dd-product-engineer`, `dd-sw-engineer-sr`, by verbs only; when a record is due: `bugs/AGENTS.md` |
| `audits/**` | the main thread, from the reviewer's audit-lens report; how a finding moves: `audits/AGENTS.md` |

## 7. Escalation

```text
[SDD BLOCKED]
Context: <context>
Release: <release-id>
Artifact: <path>
Reason: <one sentence>
Needed decision: <one concrete question or action>
```

Project teams may customize this file; `.dadaia/.venv/bin/dadaia doctor` reports drift instead of overwriting it.
