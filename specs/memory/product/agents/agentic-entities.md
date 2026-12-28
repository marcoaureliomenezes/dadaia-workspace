---
slug: agentic-entities
title: agentic-entities
tldr: One registry names five personas, five deterministic behaviors and two abstract rules; a behavior map assigns each shipped skill and scoped law to an owner.
summary: The harness-neutral entity registry, its projected implementations, the universal authored surface and the structural ownership and citation checks that keep agentic law complete.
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
- Persona source files and registry personas form a bijection. Wired hook entrypoints map to registered behaviors, and projected core rules map to registered rules.
- The five behaviors are root-whitelist, SDD gate, context-memory injection, git chokepoints and workspace-level tool-cache placement. Root-whitelist and SDD gate share the pre-tool entrypoint; context injection covers session start, prompt submission and compaction, each where the harness has the event; the git chokepoint is the pre-push hook of each repository; harnesses with an environment surface point supported tool caches at `.dadaia/tmp/` ([[sdd-gate-v3]]).
- A behavior names only its exceptions: the `dadaia_workspace.*` `modules` a hook lane runs, and `gaps`, the harnesses that cannot implement it with the reason. Coverage derives from the harness records: each harness must run one of a behavior's modules in a hook lane or be listed in its `gaps`, every `gaps` key is a harness record, every lane module is named by some behavior, and every named module resolves to a source file; any break is an `ENT-DERIVE-1` drift line.
- Every BLOCK emits one fix line, its `Agent action:` or `Operator action:` label spelled only by the kernel's `act(kind, text)` ([[cross-platform-portability]]). Hook wrappers fail open when the workspace venv is absent: each warns and exits 0, and the context-injection lanes tell the agent the reinstall fix.
- Operator-created entities are outside derivation; the registry governs what the library ships.

## Universal surface

- The root map, scoped `AGENTS.md` sources, `.agents/skills/dd-*` and `.agents/agents/dd-*.md` are authored once and consumed natively or through harness projections.
- Every skill that operates in a governed area opens that area's scoped law as its first procedural step.
- `CONTEXT-MAP.md` records each surface, purpose and load trigger: one harness row per registered harness record, its own directory the record's, and each persona row pointing to its persona file. Size is a review signal; only the behavior map's skill ceiling is mechanical.
- Each fact of the law has one owner file; every other surface points to it by file and heading or section, and slop is defined once, in `dd-code-review/SLOP.md`.

## Structural behavior map

- `behavior-map.json` and its schema `behavior-map-v1.schema.json` live in `dadaia_workspace/features/spec_context/`, the library's own data, never staged or projected. Rows contain `section`, optional `anchor`, `skill` and `scoped_agents_md`; the map carries no content hashes, recorder or date fields.
- Every shipped skill and scoped law source appears in exactly one row; every mapped law section has an owner. Declared overlaps are explicit, standalone skills are enumerated, and skills disabled for model invocation appear in no persona grant.
- `tests/infrastructure/test_entity_doctor.py` validates the map schema, member coverage, unique mapping, section ownership, overlap declarations, skill ceiling, persona grants, path and CLI citations, body pointers and projected-law references.
- `dadaia public doctor` separately checks installed entity derivation and reports projection drift ([[public-asset-distribution]]).

## Dependencies

[[agent-orchestration]], [[public-asset-distribution]], [[sdd-gate-v3]], [[workspace-doctor]], [[ARCHITECTURE]], [[QUALITY]].
