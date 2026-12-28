---
slug: agent-orchestration
title: agent-orchestration
tldr: Five dd- personas are leaf workers dispatched by the main thread; SDD documents, worktrees and handoffs carry the work, never an orchestration runtime.
summary: Who does what, how a job is dispatched and reviewed, what reaches the operator, and which model and write privilege each persona gets.
tags: [orchestration, agents, dispatch, sdd]
sources:
  - dadaia_workspace/public/agents/**
  - dadaia_workspace/core/model_registry.py
  - dadaia_workspace/public/skills/dd-manager-orchestration/**
---

## Roster and authority

| Persona | Owns |
|---|---|
| `dd-product-engineer` | backlog, candidate SPEC, closure summary, and the product-memory pass of each release |
| `dd-sw-engineer-sr` | PLAN, new behaviour, design choices, root causes and the RED test of a new contract |
| `dd-sw-engineer-jr` | a job whose every result the SPEC's acceptance criteria fully state; escalates any open design choice to the main thread |
| `dd-researcher` | read-only research; every finding a `path:line` or a URL; writes no file |
| `dd-code-reviewer` | independent three-axis review and the architecture, security, QA, product, audit and AI-surface lenses |

- A persona reports out-of-scope work with `[SCOPE ERROR]`; the main thread re-routes it.
- Only the operator accepts an ADR. Role agents never write `accepted` or `ruling`.
- The reviewer is verdict-only: its one record is its verdict, written through `verdict.py` and bound to the diff it read ([[agent-comms]]).

## Dispatch and evidence

- The main thread picks the persona per job at dispatch: `dd-sw-engineer-sr`, unless the SPEC's acceptance criteria fully state every result, then `dd-sw-engineer-jr`; where a candidate holds job files their `who` cells decide; research goes to `dd-researcher`.
- The rework of a REJECTED `jr` job goes to `dd-sw-engineer-sr`.
- An implementation dispatch needs the live release in `IMPLEMENTATION` and the work in the SPEC or a job's result; a parallel job writes only the files its `W:` names. An agent that finds one missing stops with an `[SDD BLOCKED]` block naming it.
- A defect fix on a closed `wt-rc` ([[bug-ledger]]) and a `wt-change` tree need none of these ([[worktrees]]).
- The job is the dispatch unit: one fresh agent each, its whole scope in the first prompt; a changed scope is a new dispatch. A task is a commit, and a behavior's `test(` commit precedes its code.
- Before every hand-back an implementer runs the self-check of `dd-release-implementation`: the repo's `verify:` line, the test directories the change reaches and a read of its own diff. It hands back with no process of its own running; once the hand-back is checked, the main thread stops every agent of that job still running.
- A candidate's jobs run in sequence in its `wt-rc`; only jobs the approved PLAN marks parallel, with disjoint exact write sets, run concurrently, each in its own `wt-main`. One writer works in a tree at a time. Git exposes races; no agent acquires a lock.
- A dispatch that would name an atom with a `DELETE` or `UPDATE` line in `release.py drift` names the code path that atom describes instead.
- No runtime advances the lifecycle: the phase moves only when a `release.py` verb is run. `_RELEASE.json`, the approved SPEC and PLAN, worktrees, commits and handoffs are the evidence ([[release-lifecycle]]).
- Only the main thread opens and merges canonical worktrees. A leaf works inside the path it receives and hands back to the main thread; a report that feeds another agent is a validated handoff ([[agent-comms]]).
- A product-code job gets one reviewer, a fresh agent, and the next job starts while it reads. The one check before that dispatch is `dadaia ci push-gate-check --onto <base>`, the denylist scan. The verdict's reason names the tests the reviewer ran itself; the merge runs `verify:` once ([[worktrees]]).
- The fix of a security or secret defect gets a second, independent review of the same range, and merges only when both approve.
- The first review of a fix sweeps the fixed pattern across the context's repos and states the grep with its hit count; a net-positive fix states its reason, else it is a finding.
- `REJECTED` takes a HIGH or CRITICAL finding of behaviour, security or privacy, test strength or SPEC divergence, or a `wt-change` range outside its bar; ritual, a field, a label or wording never rejects.
- A verdict records no LOW or INFO finding, and its reason opens with the commit range read. A wording error in a ledger record that changes no fact, classification, `expected`, `caused_by` or label is at most LOW.

## Questions and decisions

- The grill asks its open questions in one batch, only where no defensible default exists, with the stage reference that fits: before a backlog entry, before a candidate SPEC, when a decision may be an ADR, and after the PLAN.
- Seven kinds of stop reach the operator: the grill, a candidate's approval, a costly decision of the classes that open an ADR, publication, a production act, a test removal and a gate change. The main thread decides the rest and notes each as a `decided:` `note` in `_RELEASE.json`.
- The three-line status (where we are, what waits for him, what was decided for him) is given at session start, at each stop that waits for him and when he asks ([[release-lifecycle]]).

## Models and privilege

- Persona sources contain no model id and a dispatch passes none. `public install` gives each persona a tier alias (`fable`, `opus`, `sonnet`, `haiku`) and an effort from one template: `balanced` by default, `max-quality` or `economy`. Claude resolves the alias; the Codex view gets a mapped model id, and the Copilot view names no model.
- `public install --template <id>` and `init --template <id>` select the template, kept in `.dadaia/states/agent_model_policy.json` for later installs; an unknown id is refused ([[public-asset-distribution]], [[workspace-init]]).
- A persona's `read_only` field is true or false; any other value fails the install. A read-only persona has the file-edit tools disallowed but keeps `Bash`; any other accepts edits. The Codex and Copilot views carry no such limit, so there read-only is discipline ([[public-asset-distribution]]).

## Dependencies

[[agentic-entities]], [[agent-comms]], [[release-lifecycle]], [[worktrees]], [[audits-canon]], [[public-asset-distribution]], [[workspace-init]], [[bug-ledger]].
