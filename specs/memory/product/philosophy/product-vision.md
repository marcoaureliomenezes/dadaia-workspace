---
slug: product-vision
title: product-vision
tldr: One workspace keeps project repositories inside it and governance outside; each context spans one main repository and any associated repositories.
summary: The product paradigm, evidence and coupling principles, and the human and agent paths through one current product truth.
tags: [vision, paradigm, pillars]
sources:
  - AGENTS.md
  - dadaia_workspace/public/data/AGENTS.md
  - specs/constitution.md
---

## Paradigm

- An agent session starts at the workspace root; a session launched elsewhere loads no persona and no hook, so it stands in for no role; on a harness whose registry row names its subagent, Claude Code and Codex, `context bind` and every write verb of `verdict.py` and `worktree.py` refuse it ([[context-management]]). Product repositories live under `repos/<slug>/`; governance, projections, skills and runtime state live outside them.
- A context is one main repository, where `specs/` lives, plus associated repositories. A workspace holds many contexts and a context may span many repositories; this is not a monorepo ([[context-management]]).
- Repository changes land from canonical worktrees. Audits are the one part of `specs/` an agent writes directly in a repository checkout ([[worktrees]]).
- The same authored law reaches every registered harness through native files or projections ([[agentic-entities]]).

## Product principles

- Simplicity and lightness are the first law: the lightest solution that works wins, and a heavier one is chosen only when a lighter one was tried and failed. A requirement applied to every task, job or deletion is a gate, states its measured cost per run, and that cost never exceeds one run of the job's `verify:` gate as it stood before the change without the operator's ruling. The `verify:` line and the merge checks are gates: a change to one states its measured cost against the line it replaces, never against itself, and needs the operator's ruling; no step after the implementer's hand-back reruns a check the merge runs; a heavier gate is never the recommended option. A new gate names the heavier one it deletes.
- Context is explicit: a bind scopes the session to one context's repository set and injects its constitution, its tech stack and its product photo page; atoms are read on demand.
- Documents are the lifecycle: backlog, approved definition, release state and record stores carry progress; no workflow engine advances them.
- Ceremony follows the size of the change: a feature enters through the backlog or an operator demand and lands in a candidate; a change that needs no SPEC, fitting one dispatch and one review, takes a change lane; a defect is fixed in the tree that found it, and a record exists only for one that stays open ([[release-lifecycle]], [[worktrees]], [[bug-ledger]]).
- Mechanical boundaries cover path class, bind scope, root hygiene, the verdict writer and push publication. Each refusal carries one fix line: a runnable command, an `Agent action:` an agent performs (one act may chain up to three steps), or an `Operator action:` only for an act the law reserves to the operator ([[sdd-gate-v3]]).
- Concurrency remains visible through git; no lock hides overlap.
- The agentic scorecard runs on the operator's request, every cell at 9 or more by two independent judges.
- Evidence is produced by the mechanism that judged the artifact and binds to the judged sha.
- Features and fixes spend future options when they add coupling. Delivery alternates with deletion, simplification or decoupling that restores options.
- Mechanisms without a current demand are removed, and runtime state, reports, handoffs, caches and projections stay in their canonical homes.
- A test, or an existing assert, leaves a suite only on the operator's order; a bug fix hardens the contract test in that contract's one home.

## Two entry paths

- A human initializes the workspace, creates or adopts a context, initializes its specs, completes the first memory pass and publishes the project. `doctor` reports the next real-state step and one fix line ([[workspace-init]], [[workspace-doctor]]).
- An agent reads the root map, the scoped law for the area, the relevant memory and the approved release artifacts, then works through the owning ledger scripts and worktree gates.
- A repository declares one tracked `verify:` command. The job, rc, hotfix and change merges run it and refuse a repository that declares none; change merges enforce RED/implementation separation without a second repository command ([[worktrees]]).
- Product memory is reconciled from the code once per release, and the human documents and agent-facing indices from it in the same pass. The CLI reference is generated from the live command tree; text identity is not a product-truth mechanism.

## Dependencies

[[spec-context-project]], [[context-management]], [[sdd-gate-v3]], [[release-lifecycle]], [[worktrees]], [[public-asset-distribution]], [[workspace-init]], [[workspace-doctor]], [[agentic-entities]], [[bug-ledger]].
