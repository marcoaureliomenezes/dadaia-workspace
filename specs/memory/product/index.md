---
slug: index
title: Product photo
tldr: What dadaia-workspace is now, on one page every session loads.
summary: The photo page of the product, hand-written by the memory pass.
tags:
  - product
  - index
---

# dadaia-workspace

## What it is

- A Python library that installs and governs one folder, the workspace, where AI coding agents build software in many repositories under one law.
- Repositories live in `repos/<slug>/`; the law, the skills, the personas, the hooks and the runtime state live outside them, so a product repository carries no agent wiring.
- The unit of work is the context: one main repository, where `specs/` lives, plus associated repositories. A session binds to one context and writes only its repositories, inside git worktrees.
- Documents carry the work: backlog, SPEC, PLAN, release state, bug ledger and memory are files in `specs/`. No engine advances them, and no lock guards them.
- Its users are an operator, who demands, approves and publishes, and the agents the operator's session dispatches.

## Capabilities

`dadaia` is the workspace's own CLI, `.dadaia/.venv/bin/dadaia`; a `.py` script lives in `.agents/skills/<skill>/scripts/`; each link is an atom under `specs/memory/product/`.

### The paradigm

- Product vision: principles, the human and the agent path. Entry: the root `AGENTS.md` map. Atom: [product-vision](philosophy/product-vision.md)
- The context as the unit: one `specs/` tree, one main repository, many associated ones. Entry: `dadaia context show <ctx> --json`. Atom: [spec-context-project](philosophy/spec-context-project.md)

### The workspace

- Create, upgrade and guide a workspace to its next onboarding step. Entry: `uvx dadaia-workspace init <dir> --harness <name>`. Atom: [workspace-init](platform/workspace-init.md)
- Register, clone, bind, publish and retire contexts; inject the bound context into the session. Entry: `dadaia context <verb>`. Atom: [context-management](platform/context-management.md)
- Bring a repository's `specs/` to the canon, or an older tree and registry up to date. Entry: `dadaia specs init`, `dadaia specs upgrade`, `dadaia migrate`. Atom: [specs-migration](platform/specs-migration.md)
- Check the workspace, one `specs/` tree and its ledgers; hold slop and expire old files. Entry: `dadaia doctor [--fix]`. Atom: [workspace-doctor](platform/workspace-doctor.md)
- Move a workspace to another folder or machine, unpushed work included. Entry: `dadaia export [--hard]`, `init --from <artifact>`. Atom: [context-portability](platform/context-portability.md)
- Say what this installation supports, for an agent to read first. Entry: `dadaia capabilities --json`. Atom: [capabilities](platform/capabilities.md)
- Reserve dev-server ports so sessions do not collide. Entry: `dd-cli-library`, `registry.py`. Atom: [server-registry](platform/server-registry.md)
- Run alike on Linux, macOS and Windows through one module that decides every host fact. Entry: `dd-bug-resolution`, `_platform.py`. Atom: [cross-platform-portability](platform/cross-platform-portability.md)
- Validate a candidate wheel as a consumer would. Entry: `dadaia certify`, `scripts/CONSUMER_VALIDATION_RECIPE.md`. Atom: [consumer-agent-support](platform/consumer-agent-support.md)

### The development flow

- Backlog: a stack of short entries the operator picks from. Entry: `dd-backlog-definition`, `backlog.py`. Atom: [backlog-ledger](sdd/backlog-ledger.md)
- Release: closed-scope candidates, their phases, the closure and the ship record. Entry: `dd-release-implementation`, `release.py`. Atom: [release-lifecycle](sdd/release-lifecycle.md)
- Worktrees: one tree per candidate, lanes for backlog, fixes and small changes, each merged after its gate. Entry: `dadaia worktree <verb>`. Atom: [worktrees](sdd/worktrees.md)
- Bugs: one record per defect that stays open; every other defect lives in its fix commit. Entry: `dd-bug-resolution`, `bugs.py`. Atom: [bug-ledger](sdd/bug-ledger.md)
- Gates: the write policy before a tool runs, and the branch and secret checks at push. Entry: the harness hooks, `dadaia ci push-gate-check`. Atom: [sdd-gate-v3](sdd/sdd-gate-v3.md)
- Audits of bugs, specs and memory on request, and the decision records. Entry: `dd-audit-project`, `audit.py`; `specs/ADRs/decisions.jsonl`. Atom: [audits-canon](sdd/audits-canon.md)

### The agents

- Five personas the main thread dispatches: product, senior and junior engineering, research, review. Entry: `dd-manager-orchestration`. Atom: [agent-orchestration](agents/agent-orchestration.md)
- Handoffs and review verdicts, as validated JSON. Entry: `dd-handoff-emitter`, `verdict.py`; `dadaia reports validate`. Atom: [agent-comms](agents/agent-comms.md)
- One registry of personas, behaviors and rules, and a map giving each skill and scoped law an owner. Entry: `dadaia_workspace/public/entities/registry.json`. Atom: [agentic-entities](agents/agentic-entities.md)

### The harnesses

One harness is chosen at `init`; `dadaia harness add <name>` adds another.

- `claude`: sub-agent dispatch, all hooks, the verdict act judged. Atom: [harness-claude-code](harness/harness-claude-code.md)
- `codex`: hooks, command policy, persona TOML. Atom: [harness-codex](harness/harness-codex.md)
- `kimi-code`: nothing projected into the workspace; hooks in the user's Kimi home. Atom: [harness-kimi-code](harness/harness-kimi-code.md)
- `cursor`: gate on every tool, injection at session start. Atom: [harness-cursor](harness/harness-cursor.md)
- `devin`: one hooks file; the rest is read natively. Atom: [harness-devin](harness/harness-devin.md)
- `copilot`: persona files and two hook files under `.github/`. Atom: [harness-copilot](harness/harness-copilot.md)

### Distribution

- Project the packaged law, skills, personas and hooks into the workspace, and report what drifted. Entry: `dadaia public install`, `dadaia public doctor`. Atom: [public-asset-distribution](distribution/public-asset-distribution.md)
- Publish the package to PyPI from the release pull request. Entry: `.github/workflows/release.yml`. Atom: [pypi-distribution](distribution/pypi-distribution.md)
- Grade an agent on three real tasks against the candidate wheel. Entry: `.github/workflows/eval.yml`, by dispatch. Atom: [agent-evals](distribution/agent-evals.md)

## Tech

- Python 3.12, Poetry Core, Typer, Rich, jsonschema, packaging; everything else is the standard library.
- State is JSON and JSONL files plus git; there is no database and no server.
- Skill scripts are standard-library Python; hooks are Python modules behind shell wrappers.
- Development: pytest, Hypothesis, Ruff, mypy, import-linter, gitleaks, GitHub Actions, release-please. Stack and layers: `specs/memory/ARCHITECTURE.md`; tests and gates: `specs/memory/QUALITY.md`.

## Known limits

- The gate judges file-tool writes and one shell act. A file written by a shell command is not judged, and a commit, merge or branch move made with raw git meets no gate before the push or `dadaia worktree merge`.
- The gate fails open: a missing workspace venv, a timeout or an unreadable payload lets the write through.
- Only the gate of Claude Code refuses a review verdict written by anyone but the reviewer; on every other harness that rule is law, not a check.
- Races between sessions show in git; nothing prevents them.
- Claude Code and Codex give a session id by themselves. In the others the operator exports `DADAIA_SESSION_ID` or `DADAIA_CONTEXT` before launch, and Cursor and Copilot receive the context only at session start.
- No check proves that the Codex hooks fire in a real session, and Codex runs none in a project it does not trust.
- The evals measure Claude Code alone.
- Law that no program checks: the size bar of a change lane, one writer per tree, test commits kept apart from code inside a candidate, the publication question.
- The doctor finds a dead command or path in memory, never a false sentence; only the memory pass and the reviewer do.
- `init` and an upgrade need the network, to resolve dependencies from PyPI.
- An export does not carry a repository that has no remote; the soft artifact carries no unpushed work.
- Six harnesses are registered; any other, OpenCode included, gets no projection and no hook.
- The package is classified Alpha until a released wheel passes the consumer validation recipe.

## Product decisions

Each is in force until the operator rules otherwise; the number is its record in `specs/ADRs/decisions.jsonl`.

- The lightest solution that works wins, and a new gate names the heavier one it deletes: several gates cost every task and had no recorded catch (0287).
- One workspace holds the repositories; it is never a monorepo: one law then governs many projects (0015).
- A user's repository owes the library its own declared lines and local git, never a remote, a CI, a pull-request host or a toolchain: the library must work where none exists (0214, 0283).
- Records are written on request: a bug record only for a defect that stays open, a decision record only when the operator asks or for five costly classes, an audit only when he asks (0287).
- A candidate is worked in one tree, a task is a commit, and one fresh agent takes a whole job: a task of a few minutes paid its own tree, dispatch, merge and gate run (0287).
- Memory is reconciled once per release, and a change corrects the sentence it makes false: a pass at every closure had no recorded catch (0287).
- No test and no existing assert leaves a suite without the operator's order: deleted tests left blind spots that no guard covered (0249).
- Only the operator accepts a decision and authorizes a publication: an agent that could accept one could undo his ruling (0151).
- An open bug ships only when the operator authorizes that exact record: the risk is his to take (0233).
- Development, tests and evals run only the build under development, never a published one: testing the last version proves nothing about this one (0274).
- Only `.github/workflows/eval.yml` calls a model, by dispatch and on Claude Code; one run is read before a publication: a model call on a pull request exposes a paid key (0217, 0285, 0287).
- A host fact is decided in one module and nowhere else: Windows bugs shipped while such facts were scattered (0220, 0265).
- The CLI touches the workspace's runtime state; what touches only `specs/` is a small script inside the skill that owns it (0018).
- No line or byte count gates a change: size is a signal the reviewer reads (0142, 0143).
- `init` and `context create` bind no session; only `context bind` does, so a session never works in a context it did not name (0038).
- A foreign `specs/` tree is moved to `specs-bkp/` after consent, never overwritten (0029).
- The doctor moves slop into a held folder and deletes only at its expiry, so a wrong move can be undone (0074).
- `context dead` refuses a dirty checkout instead of committing for the operator: unfinished work is his to place (0172, 0247).
