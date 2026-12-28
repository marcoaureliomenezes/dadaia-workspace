---
slug: ARCHITECTURE
title: Architecture Memory
tldr: The measured architecture principles, the tech stack in one line per technology, and the layer ring with its feature package map.
summary: Canonical memory — statements, laws and diagrams of the system's structure and stack, each naming its code evidence.
tags: [architecture, layers, dependency-rules, tech-stack, sdd]
---

## Principles

### P-01 · We keep the dependency ring: core imports nothing internal, infrastructure imports only core, no layer imports upward; a feature imports the concrete infrastructure class it alone consumes.
Measured by: `lint-imports --config setup.cfg --no-cache` — contracts `core-no-upper-layers` and `infrastructure-no-upper-layers` (zero ignored imports).
Rationale: the ledger shows zero adapter substitutions ever fixed a bug; the port requirement only grew the container funnel.

### P-02 · We never spawn a subprocess from a feature; process execution goes through the one infrastructure adapter, `infrastructure/subprocess_runner.py`.
Measured by: `lint-imports --config setup.cfg --no-cache` — contract `features-no-subprocess` (direct imports only, zero ignored edges).
Rationale: one process seam keeps execution observable, fakeable and bounded.

### P-03 · We keep `core` free of OS primitives (`fcntl`, `signal`, `subprocess`, `msvcrt`); every host fact is decided by the skill kernel's `_platform.py`, and `core/platform.py` is the package's one door to it.
Measured by: `lint-imports --config setup.cfg --no-cache` — contract `core-no-os-primitives`.
Rationale: a POSIX-only primitive in the bottom ring breaks every importer on Windows.

### P-04 · We make `core` the bottom ring: it imports no `features`, `infrastructure`, `cli` or `hooks`.
Measured by: `lint-imports --config setup.cfg --no-cache` — contract `core-no-upper-layers` (zero ignored imports).
Rationale: the ring everything imports must import nothing, or the graph has a cycle.

### P-05 · We let `infrastructure` depend on `core` only — never on `features`, `cli` or `hooks`.
Measured by: `lint-imports --config setup.cfg --no-cache` — contract `infrastructure-no-upper-layers` (zero ignored imports).
Rationale: an adapter that knows a use case is no longer an adapter.

### P-07 · We keep features mutually independent: they compose through the container, never through sibling imports; a helper two features need lives in each.
Measured by: `lint-imports --config setup.cfg --no-cache` — contract `features-no-cross-feature`, whose `modules = dadaia_workspace.features.*` covers every features package.
Rationale: a hand-kept `modules =` list hid three real sibling edges from the check.

### P-09 · We resolve the whole Invocation — workspace root, session, context, specs dir, the session's Bind — once per process in `core.invocation.resolve`, imported directly only by `cli._specs_resolution`, `container` and `hooks`.
Measured by: `lint-imports --config setup.cfg --no-cache` — contract `bind-resolution-seam-is-a-single-home` (zero ignored imports, none ever accepted); `pytest tests/core/test_invocation.py`.
Rationale: every context bug came from a second resolution path answering differently.

### P-10 · We cap every suppressed layering edge and ratchet the cap only downward; an edge is added with its reason and the cap moved in the same commit.
Measured by: `poetry run python scripts/guards/run.py` prints `PASS ignore-cap` — `scripts/guards/slop.py`'s `IGNORE_EDGES` is the cap's one numeric home.
Rationale: a pinned exception list turns every new suppression into a reviewable diff.

### P-11 · We keep `core` file-I/O pure outside an authorized set of modules (`_CORE_IO_STEMS` of the purity test); new file I/O enters `core` only by joining that set on purpose.
Measured by: `pytest 'tests/core/test_atomic_write__core_file_io_purity.py::test_each_question_has_one_owner[core-file-io-purity]'` (AST walk; every authorized stem must exist).
Rationale: joining the set is legal; arriving there unnoticed is not.

### P-12 · We never import the composition root from a hook; hooks reach the resolution authority directly because they are one-shot processes on the write hot path.
Measured by: `pytest tests/core/test_atomic_write__core_file_io_purity.py -k never_imports_the_container` (`test_importing_a_hook_never_imports_the_container` over five hook modules, and `test_gate_resolution_path_never_imports_the_container` over the executed gate path, each with `container` absent from `sys.modules`).
Rationale: the composition graph costs seconds of import time per gated tool call.

### P-13 · We keep the architecture diagrams derived from live code: the features package map names exactly the live feature packages.
Measured by: `poetry run python scripts/guards/run.py` prints `PASS features-map-matches-architecture` — `scripts/guards/repo.py`'s `features_map_matches_architecture`, one violation per package the map and the tracked tree disagree on.
Rationale: a diagram nobody checks is the first artifact to lie.

### P-14 · We keep the release-state reader pure: `core/release_state.py` parses and serializes already-read text and performs no file I/O.
Measured by: `pytest 'tests/core/test_atomic_write__core_file_io_purity.py::test_each_question_has_one_owner[release-state-module-never-writes]'`.
Rationale: a reader that can write is a reader that can rewrite history.

### P-15 · We close the release-state envelope: `release-state-v1` carries `additionalProperties: false` at every level, a closed log-entry shape, and no harness `session_id`.
Measured by: `pytest tests/core/test_handoff_index__handoff_schema_contract.py`.
Rationale: an open envelope accumulates fields until no consumer can fold it.

### P-17 · We keep the agentic-law registry structurally complete: every shipped skill and scoped `AGENTS.md` source maps to one law section, every section has an owner, persona grants exclude non-invokable skills, source and projection references resolve, and law citations name live paths, commands and body targets.
Measured by: `pytest tests/infrastructure/test_entity_doctor.py`.
Rationale: structural ownership and resolvable relationships keep agentic law reachable and enforceable without duplicating its content.

### P-30 · The version, the CHANGELOG section and the tag of a release come from release-please over Conventional Commits, and promote is merging its release PR.
Measured by: `poetry run python scripts/guards/run.py` prints `PASS release-workflow-canon` (the release workflow, the release-please manifest and config, the CHANGELOG's top section equal to the manifest, and the `pyproject.toml` version equal to the label of the build under development, or to the manifest once the release ships).
Rationale: a hand-minted version is one more writer of one fact; the commit history already holds it.

### P-31 · We hold every repo INSIDE the workspace under `repos/<slug>/`, each its own git repository with its own `specs/`; the workspace is never a monorepo, one repo is the degenerate case of many, and bootstrap is one command (`init <dir> --harness <name> [--repo <url>]`).
Measured by: `pytest tests/e2e/test_one_line_bootstrap.py tests/core/test_workspace_resolver.py`.
Rationale: the law, the harness projections, the zones and the venv live outside every repo; a per-repo or monorepo tool cannot govern ten projects with one law.

### P-32 · We reconcile product memory from the window's code diff once per concluded release — delete, update, then add — recorded as one `kind: memory` entry naming every drifted atom.
Measured by: `poetry run python scripts/guards/run.py` prints `PASS memory-canonical-shape`; `dadaia doctor` — `specs`-section rule `LINT-1` (history lines).
Rationale: three closures touched every product atom and left fifteen contradicted by the code; an append protocol stacks, a diff-driven one deletes first.

## Tech Stack

- Python `^3.12`, built by Poetry Core; console entrypoints `dadaia` and `dadaia-workspace` are one callable, and the version lives in `pyproject.toml` alone.
- Runtime dependencies: Typer, Rich, jsonschema, packaging (PEP 440 version ordering); the package declares no optional extra, and frontmatter is parsed by the kernel's stdlib parser.
- Everything else is the standard library; there is no database — every state is a JSON or JSONL file.
- Claude Code, Codex, Kimi Code, Cursor, Devin CLI and GitHub Copilot are operator-installed external CLIs, never Python dependencies; the workspace runs no agent-execution runtime.
- Quality toolchain: pytest (`pytest-cov`, `pytest-xdist`, `pytest-randomly`, `pytest-timeout`, Hypothesis), PyYAML (the frontmatter parser's differential reference), Ruff, mypy `--strict`, import-linter; all in the dev group.
- Secret scanning: gitleaks, a CI action in `secret-scan.yml`, never a Python dependency.
- Packaging: wheel and sdist ship the `dadaia_workspace` package with `public/` inside it and no bytecode.
- Canonical commands, from the workspace root:

```bash
.dadaia/.venv/bin/dadaia --version
.dadaia/.venv/bin/python -m pytest
.dadaia/.venv/bin/dadaia doctor
.dadaia/.venv/bin/dadaia public doctor
.dadaia/.venv/bin/dadaia certify --json
```

## Structure

```mermaid
flowchart TB
    hooks["hooks (one-shot processes)"] --> core
    cli["cli"] --> container["container.py"]
    container --> features
    features --> infrastructure
    infrastructure --> core["core (bottom ring)"]
    features --> core
```

- `container.py` is composition wiring only: every definition keeps a production consumer, and a single-consumer adapter is imported directly by its feature.
- No `core/protocols/` package exists: no seam carries two production adapters, so every adapter is imported by its one consumer; a `typing.Protocol` lives only as a structural type inside the module that consumes it.
- The import-linter contracts are the `[importlinter:contract:*]` sections of `setup.cfg`; `features-no-subprocess` and `features-no-cross-feature` have no suppressed edge (P-10).
- Hooks import `core.invocation` directly and build the `Invocation` once per process (P-12); `sdd_post_gate` touches `last_seen_at` and writes nothing else.
- The package/skill seam (ADR 0246): every shared fact has one owner, a skill script; the cross-cutting ones (refusal, git runner, zero-object-id predicate, JSONL and the reinstall act per shipped-file class, atomic writer, frontmatter parser and key span, clock, finding constructor and check-verb body, the OS boundary `_platform.py` with the CLI words, workspace test and root walk, privacy matcher) live in `public/skills/dd-bug-resolution/scripts/`, the kernel, and each ledger schema in its writer skill's `<skill>/scripts/schemas/`. `core/skill_owner.load_owner` loads an owner by absolute path as one module object, and no copy is staged or projected.
- `core/atomic_write.py`, `core/clock.py`, `core/frontmatter.py`, `core/platform.py` and `core/redaction.py` are typed doors over their kernel owners and import only `core.skill_owner` among the package's modules (ADR 0246).
- `features/migrate` stamps `specs_pattern_version: 14` (`core/specs_version.CANONICAL_SPECS_VERSION`) or refuses; a tree below v6 is foreign, and `specs init --replace-foreign` moves it to `specs-bkp/` before the canon is scaffolded.

### `dadaia_workspace/features` — package map (10 packages)

```mermaid
flowchart TB
    subgraph features["dadaia_workspace/features"]
      pkgs["capabilities · certification · chokepoints · export · migrate · public · reconcile · spec_context · specs · workspace"]
    end
    container["container.py"] --> features
    features --> core["core"]
```

<!-- dadaia:fixed slop-code -->
### Slop — code (fixed)
- A docstring or comment follows the root `AGENTS.md` map §1 docstring sentence; a comment explains a non-obvious why.
- Code is born with a real caller in the same change; without a caller it does not exist.
- A fix replaces the old path; it never wraps it and never opens a second path.
- A port exists only with two production adapters; a parameter exists only when it is read.
- Detection: `dd-code-review` SLOP.md S1, S2, S4, S5.
<!-- /dadaia:fixed slop-code -->
