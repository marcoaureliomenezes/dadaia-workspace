---
slug: agentic-entities
title: agentic-entities
tldr: One registry names five personas, five deterministic behaviors and two abstract rules; a behavior map assigns each shipped skill and scoped law to an owner.
summary: The harness-neutral entity registry, what every harness must implement of it, the surfaces authored once, and the checks that keep each skill and scoped law owned and each citation alive.
tags: [agents, entities, derivation, governance]
sources:
  - dadaia_workspace/public/entities/**
  - dadaia_workspace/features/spec_context/behavior-map*.json
  - dadaia_workspace/public/data/CONTEXT-MAP.md
  - dadaia_workspace/public/skills/**
  - dadaia_workspace/infrastructure/entity_doctor.py
---

## Registry

- `dadaia_workspace/public/entities/registry.json` is the harness-neutral inventory of five personas, five deterministic behaviors, two abstract rules and the universal surface.
- Persona files and registry personas match one to one, and each file's `name:` equals its file name. The derivation check never reads the registry's `rules` and `universal` entries.
- The five behaviors are root whitelist, SDD gate, context-memory injection, git chokepoints and tool-cache placement ([[sdd-gate-v3]]). The first two run in one pre-tool hook; injection runs at session start, prompt submission and compaction, each where the harness has the event; the git chokepoint is each repository's pre-push hook.
- Tool caches go to `.dadaia/tmp/` only where the harness configuration carries an environment; Kimi Code, Cursor, Devin and Copilot carry none, so a tool run there leaves its cache in the repo, which the doctor does not judge.
- Each harness must run one of a behavior's hook modules, or the behavior's `gaps` names the harness with its reason. An uncovered harness, a gap for an unknown one, a hook module no behavior names or one with no source file is an `ENT-DERIVE-1` drift line; a behavior with no hook module has no coverage to check.
- Every BLOCK emits one fix line: a command, or one act labelled `Agent action:` or `Operator action:`.
- With no workspace venv the harness hooks fail open: each warns and exits 0, and context injection tells the agent the reinstall fix. The pre-push hook refuses the push instead.
- Operator-created entities are outside derivation; the registry governs what the library ships.

## Universal surface

- The root map, the scoped `AGENTS.md` files, the `dd-` skills and the `dd-` personas are authored once in the package and projected into each workspace, where each harness reads them natively or through its own view.
- Every skill that operates in a governed area opens that area's scoped law as its first procedural step.
- `CONTEXT-MAP.md` records each surface, its purpose and, per registered harness, how it loads; a persona row points to its persona file.
- Size is a review signal but for a `SKILL.md`: over 333 lines the doctor warns (`SKILL-MD-LENGTH`), over 500 the library's test fails.
- One authoritative file per rule is authoring law, not a check; slop is defined once, in `dd-code-review/SLOP.md`.

## Structural behavior map

- `behavior-map.json`, beside its schema in `dadaia_workspace/features/spec_context/`, is the library's own data, never staged or projected. A row ties one root-map section to the skill and the scoped law files that carry it out.
- Every shipped skill and scoped law source appears in exactly one row; every mapped law section has an owner. Declared overlaps are explicit, standalone skills are enumerated, and skills disabled for model invocation appear in no persona grant.
- `tests/infrastructure/test_entity_doctor.py` holds the map to its schema and rules, and fails on a dead path, `dadaia` verb or pointer cited by a shipped file.
- `dadaia public doctor` separately checks installed entity derivation and reports projection drift ([[public-asset-distribution]]).

## Dependencies

[[agent-orchestration]], [[public-asset-distribution]], [[sdd-gate-v3]], [[workspace-doctor]], [[ARCHITECTURE]], [[QUALITY]].
