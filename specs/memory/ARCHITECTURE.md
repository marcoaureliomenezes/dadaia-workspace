---
slug: ARCHITECTURE
title: Architecture Memory
tldr: The measured architecture principles, the tech stack in one line per technology, and the layer ring with its feature package map.
summary: Which layer may import which, where processes, host facts, resolution and shared facts live, and what the package is built with.
tags: [architecture, layers, dependency-rules, tech-stack, sdd]
---

## Principles

A named contract is a section of `setup.cfg`, run by `lint-imports --config setup.cfg --no-cache`; a named guard is a check of `python scripts/guards/run.py`.

### P-01 · We keep the dependency ring: `core` imports no other layer, `infrastructure` imports only `core`, and nothing imports upward; a feature or a CLI verb may import a concrete infrastructure class directly.
Measured by: contracts `core-no-upper-layers` and `infrastructure-no-upper-layers`.
Rationale: an upward import closes a cycle.

### P-02 · We never import `subprocess` in a feature: a feature starts a process only through an `infrastructure` adapter or a skill-script owner. The check reads direct imports only, so it misses a spawn through `os.system` or `core.platform.run`.
Measured by: contract `features-no-subprocess`.
Rationale: a process behind an adapter can be bounded and faked.

### P-03 · We keep `core` free of OS primitives (`fcntl`, `signal`, `subprocess`, `msvcrt`): the skill kernel's `_platform.py` decides every host fact, and `core/platform.py` is the package's one door to it.
Measured by: contract `core-no-os-primitives`.
Rationale: a POSIX-only import in `core` breaks every importer on Windows.

### P-07 · We keep features independent: no feature imports another. The container or a CLI verb composes them, and a helper two features need lives in a lower layer.
Measured by: contract `features-no-cross-feature`, which covers every `dadaia_workspace.features` package.
Rationale: a feature must change without breaking its siblings.

### P-09 · We resolve workspace root, session, bind, context and specs dir in one module, `core/invocation.py`: CLI verbs reach it through `cli/_specs_resolution.py`, hooks import it directly, features and `infrastructure` never do. The check does not judge the `core` modules that import it.
Measured by: contract `bind-resolution-seam-is-a-single-home`; `pytest tests/core/test_invocation.py`.
Rationale: two resolution paths can answer differently for one session.

### P-10 · We suppress no layering edge: the cap on `ignore_imports` entries is 0, and an entry lands only with its reason and the new cap in the same commit.
Measured by: guard `ignore-cap`; the cap is `IGNORE_EDGES` in `scripts/guards/slop.py`.
Rationale: a pinned count puts every exception in the diff.

### P-11 · We keep `core` free of file I/O outside the modules listed in `_CORE_IO_STEMS`; a module joins that list on purpose.
Measured by: `pytest 'tests/core/test_atomic_write__core_file_io_purity.py::test_each_question_has_one_owner[core-file-io-purity]'`.
Rationale: file I/O that enters `core` unnoticed couples every layer to the disk.

### P-12 · We never import `container.py` from a hook.
Measured by: `pytest tests/core/test_atomic_write__core_file_io_purity.py -k never_imports_the_container`.
Rationale: a hook is one process per tool call and would pay the whole import graph each time.

### P-13 · We keep the features package map below equal to the live feature packages; no check covers the layer diagram.
Measured by: guard `features-map-matches-architecture`.
Rationale: an unchecked map goes stale.

### P-14 · We keep the release-state reader pure: `core/release_state.py` parses and serializes text it is given and touches no file.
Measured by: `pytest 'tests/core/test_atomic_write__core_file_io_purity.py::test_each_question_has_one_owner[release-state-module-never-writes]'`.
Rationale: a reader that cannot write cannot rewrite the record.

### P-15 · We close the release state: `release-state-v1` refuses an unknown field at the top level, in each milestone and in each log entry.
Measured by: `pytest tests/core/test_handoff_index__handoff_schema_contract.py`.
Rationale: an open record collects fields nobody reads.

### P-17 · We keep the shipped law complete: every skill and scoped `AGENTS.md` belongs to one section of the root map, every section has an owner, no persona lists a skill closed to model invocation, and every path, `dadaia` verb and skill pointer the law cites exists.
Measured by: `pytest tests/infrastructure/test_entity_doctor.py`.
Rationale: law nobody owns or can follow is not enforced.

### P-30 · We take a release's version, CHANGELOG section and tag from release-please over Conventional Commits, and publish by merging its release PR; until the release ships, `pyproject.toml` carries the live candidate's label.
Measured by: guard `release-workflow-canon`.
Rationale: the commit history already holds the version.

### P-31 · We hold every repo inside the workspace under `repos/<slug>/`, each its own git repository, with `specs/` in the context's main repo. The law, the harness projections, the zones and the venv live outside every repo, and one command bootstraps it all: `init <dir> --harness <name> [--repo <url>]`.
Measured by: `pytest tests/e2e/test_one_line_bootstrap.py tests/core/test_workspace_resolver.py`.
Rationale: one law then governs every project.

## Tech Stack

- Python `^3.12`, built by Poetry Core; `dadaia` and `dadaia-workspace` are the same command, and the version lives in `pyproject.toml`, never in the code.
- Runtime dependencies: Typer, Rich, jsonschema, packaging; no optional extra.
- Everything else is the standard library; there is no database: every state file and ledger is JSON or JSONL.
- Claude Code, Codex, Kimi Code, Cursor, Devin CLI and GitHub Copilot are CLIs the operator installs, never Python dependencies; only `dadaia certify` runs them, as probes.
- Development tools, all in the `dev` group: pytest (`pytest-cov`, `pytest-xdist`, `pytest-randomly`, `pytest-timeout`), Hypothesis, PyYAML, Ruff, mypy `--strict`, import-linter.
- Secret scanning in CI: gitleaks (`secret-scan.yml`), never a Python dependency.
- Packaging: wheel and sdist ship `dadaia_workspace` with `public/` inside it and no bytecode.
- Commands, the last one from this repo's root and the others from the workspace root:

```bash
.dadaia/.venv/bin/dadaia --version
.dadaia/.venv/bin/dadaia doctor
.dadaia/.venv/bin/dadaia public doctor
.dadaia/.venv/bin/dadaia certify --json
python scripts/ci.py job
```

## Structure

```mermaid
flowchart TB
    cli["cli"] --> container["container.py"]
    cli --> features
    cli --> infrastructure
    cli --> core
    container --> features
    container --> infrastructure
    container --> core
    hooks["hooks (one process per event)"] --> features
    hooks --> infrastructure
    hooks --> core
    features --> infrastructure
    features --> core
    infrastructure --> core["core (bottom ring)"]
```

- `container.py` only composes: every definition in it has a production consumer.
- There is no port layer: every adapter is a concrete class, and a `typing.Protocol` is only a structural type inside the module that uses it.
- `sdd_post_gate` renews `last_seen_at` in the session record and writes nothing else; `ctx_inject` renews it too.
- A fact the package and the skill scripts share has one owner, a skill script, which the package loads in place through `core/skill_owner.load_owner`. The cross-cutting owners form the kernel, `public/skills/dd-bug-resolution/scripts/`: refusals and fix lines, git, JSONL, atomic write, frontmatter, clock, findings, name grammars, host facts, root walk, privacy matching.
- A ledger's schema sits in `public/skills/<skill>/scripts/schemas/` of the skill that writes it; the decision, handoff and memory schemas sit in `public/schemas/`.
- `core/atomic_write.py`, `core/clock.py`, `core/frontmatter.py`, `core/platform.py` and `core/redaction.py` are typed doors over their kernel owners; of the package they import only `core.skill_owner`.

### `dadaia_workspace/features` — package map (10 packages)

```mermaid
flowchart TB
    pkgs["capabilities · certification · chokepoints · export · migrate · public · reconcile · spec_context · specs · workspace"]
```

<!-- dadaia:fixed slop-code -->
### Slop — code (fixed)
- A docstring or comment follows the root `AGENTS.md` map §1 docstring sentence; a comment explains a non-obvious why.
- Code is born with a real caller in the same change; without a caller it does not exist.
- A fix replaces the old path; it never wraps it and never opens a second path.
- A port exists only with two production adapters; a parameter exists only when it is read.
- Detection: `dd-code-review` SLOP.md S1, S2, S4, S5.
<!-- /dadaia:fixed slop-code -->
