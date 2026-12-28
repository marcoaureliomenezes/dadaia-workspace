---
slug: agent-orchestration
title: agent-orchestration
tldr: Five dd- personas are leaf workers dispatched by the main thread; SDD documents, worktrees and handoffs carry the work, never an orchestration runtime.
summary: The role boundary, job-level dispatch with the persona picked per job, evidence flow and install-time model and privilege resolution for the product, senior and junior engineering, research and review personas.
tags: [orchestration, agents, dispatch, sdd]
sources:
  - dadaia_workspace/public/agents/**
  - dadaia_workspace/core/model_registry.py
  - dadaia_workspace/public/skills/dd-manager-orchestration/**
---

## Roster and authority

The main thread is the operator's session and the only dispatcher. It owns intake, the grill, routing, gates and operator decisions. The five projected personas are leaf workers:

| Persona | Owns |
|---|---|
| `dd-product-engineer` | backlog, candidate SPEC, closure summary, and the product-memory pass of each release |
| `dd-sw-engineer-sr` | PLAN, new behaviour, design choices, root causes and the RED test of a new contract |
| `dd-sw-engineer-jr` | a job whose every result the SPEC's acceptance criteria fully state; escalates any open design choice to the main thread |
| `dd-researcher` | read-only research; every finding a `path:line` or a URL; writes no file |
| `dd-code-reviewer` | independent three-axis review and the architecture, security, QA, product, audit and AI-surface lenses |

- A persona reports out-of-scope work with `[SCOPE ERROR]`; the main thread re-routes it.
- Only the operator accepts an ADR. Role agents never write `accepted` or `ruling`.
- The reviewer is verdict-only and writes its own sha-bound handoff through `verdict.py`.

## Dispatch and evidence

- The main thread picks the persona per job at dispatch: `dd-sw-engineer-sr`, unless the SPEC's acceptance criteria fully state every result, then `dd-sw-engineer-jr`; where a candidate holds job files their `who` cells decide; research goes to `dd-researcher`.
- The rework of a REJECTED `jr` job goes to `dd-sw-engineer-sr`.
- An implementation dispatch needs the precondition `specs/AGENTS.md` states under Before implementing: the live release in `IMPLEMENTATION` and the work in the SPEC or a job's result, with a parallel job's `W:` naming every file it touches; a block-list fix on a closed `wt-rc` for code only that rc holds ([[bug-ledger]]) and a `wt-change` lane need none of these ([[worktrees]]).
- The job is the implementation dispatch unit, one fresh agent each, its whole scope in the first prompt; a changed scope is a new dispatch; a task is a commit, and a behavior's `test(` commit precedes its code ([[worktrees]]).
- Before every hand-back an implementer runs one self-check, stated once in `dd-release-implementation`, a skill both engineer personas carry: the repo's `verify:` line, the test directories the change reaches, and a read of its own diff for removed assertions, newly skipped tests, hand-typed fix-line labels, platform literals in assertions and the consumers of each changed public name; it hands back with no process of its own still running. When a job's hand-back is checked, the main thread stops every agent of that job still running.
- A candidate's jobs run in sequence in its `wt-rc`; only jobs the approved PLAN marks parallel, with disjoint exact write sets, run concurrently, each in its own `wt-main`. One writer works in a tree at a time. Git exposes races; no agent acquires a lock.
- A dispatch that would name an atom on the worklist of `release.py drift` names the code path that atom describes instead.
- No runtime advances the lifecycle. `_RELEASE.json`, approved definition documents, worktrees, commits and handoffs are the evidence ([[release-lifecycle]]).
- Only the main thread opens and merges canonical worktrees. A leaf works inside the path it receives and hands back to the main thread; a report that feeds another agent is a validated handoff ([[agent-comms]]).
- A `wt-main`, `wt-rc`, backlog, hotfix or change tree lands only after the reviewer's `APPROVED` verdict binds to its exact diff, a ledger-only backlog diff excepted ([[worktrees]]); the merges of task trees already open are unreviewed and enforce git hygiene plus RED/implementation separation.
- A product-code job gets one reviewer, a fresh agent, and the next job starts while it reads. The one check before that dispatch is `dadaia ci push-gate-check --onto <base>`, the denylist scan. The reviewer's reason reports the tests it ran itself (the revert-RED check); the merge runs `verify:` once ([[worktrees]]).
- The fix of a security or secret defect gets a second, independent review of the same range, and merges only when both approve.
- The first review of a fix sweeps the fixed pattern across the context's repos and states the grep with its hit count; a net-positive fix states its reason, else it is a finding. `REJECTED` takes a HIGH or CRITICAL finding of behaviour, security or privacy, test strength or SPEC divergence (a `wt-change` range outside its bar is one); ritual, a field, a label or wording never rejects. A verdict records no LOW or INFO finding, and its reason opens with the commit range read. A wording error in a ledger record that changes no fact, classification, `expected`, `caused_by` or label is at most LOW.

## Questions and decisions

- The grill asks its open questions in one batch, only where no defensible default exists, with the stage reference that fits: before a backlog entry, before a candidate SPEC, when a decision may be an ADR, and after the PLAN.
- Seven kinds of stop reach the operator: the grill, a candidate's approval, a costly decision of the classes that open an ADR, publication, a production act, a test removal and a gate change. The main thread decides the rest and notes each as a `decided:` `note` in `_RELEASE.json`.
- The three-line status (where we are, what waits for him, what was decided for him) is given at session start, at each stop that waits for him and when he asks ([[release-lifecycle]]).

## Models and privilege

- Persona sources contain no model id and a dispatch passes none. `public install` renders each persona's tier alias (`fable`, `opus`, `sonnet`, `haiku`) and effort from one template of the `dadaia_workspace/core/model_registry.py` table — `balanced` by default, else the one `.dadaia/states/agent_model_policy.json` applies; Claude resolves the alias itself and `TIER_CODEX` maps it to the Codex id.
- `public install --template <id>` and `init --template <id>` select the template; an unknown id is refused ([[public-asset-distribution]], [[workspace-init]]).
- Install renders each persona's `read_only` field into the one rendered persona set: a read-only persona has the file-edit tools disallowed, any other accepts edits, and a value that is not a boolean fails the install; the Codex and Copilot views carry no such line. Harness serialization changes, but the role boundary does not ([[agentic-entities]], [[public-asset-distribution]]).

## Dependencies

[[agentic-entities]], [[agent-comms]], [[release-lifecycle]], [[worktrees]], [[audits-canon]], [[public-asset-distribution]], [[workspace-init]], [[bug-ledger]].
