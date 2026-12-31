---
slug: index
title: dadaia-workspace
tldr: A Python library that installs and governs one workspace folder where AI coding agents build software in many repositories under one law.
summary: What the product is, each capability with its entry point and its atom, the tech, the known limits and the product decisions in force.
tags: [product, index]
---

# dadaia-workspace

## What it is

- A Python library that installs and governs one folder, the workspace, where AI coding agents build software in many repositories under one law.
- Repositories live in `repos/<slug>/`; the law, the skills, the personas, the harness hooks and the runtime state live outside them. A product repository carries its `specs/`, its own `AGENTS.md` and a git `pre-push` hook, never agent wiring.
- The unit of work is the context: one main repository, where `specs/` lives, plus associated repositories. A session binds to one context; its file-tool writes to a repository land in a git worktree, and only `specs/audits/` is written directly.
- Documents carry the work: backlog, SPEC, PLAN, release state, bug ledger and memory are files in `specs/`. An agent advances them by hand or by a skill script's verb; nothing advances them by itself, and no lock guards them.
- Its users are an operator, who demands, approves and publishes, and the agents the operator's session dispatches.

## Capabilities

`dadaia` is the workspace's own CLI, `.dadaia/.venv/bin/dadaia`; a `.py` script lives in `.agents/skills/<skill>/scripts/`; each link is an atom under `specs/memory/product/`.

### The paradigm

- Product vision: the paradigm and the product principles. Entry: the root `AGENTS.md` map. Atom: [product-vision](philosophy/product-vision.md)
- The context as the unit: one `specs/` tree, one main repository, many associated ones. Entry: `dadaia context show <ctx> --json`. Atom: [spec-context-project](philosophy/spec-context-project.md)

### The workspace

- Create or upgrade a workspace, and name its next onboarding step. Entry: `uvx dadaia-workspace init <dir> --harness <name>`. Atom: [workspace-init](platform/workspace-init.md)
- Register, clone, bind, publish and retire contexts; inject the bound context into the session. Entry: `dadaia context <verb>`. Atom: [context-management](platform/context-management.md)
- Bring a repository's `specs/` to the canon and commit it on the work branch, or an older tree and registry up to date. Entry: `dadaia specs init`, `dadaia specs upgrade`, `dadaia migrate`. Atom: [specs-migration](platform/specs-migration.md)
- Check the workspace, one `specs/` tree and its ledgers; hold slop, expire old files and repair what is safe. Entry: `dadaia doctor [--fix]`. Atom: [workspace-doctor](platform/workspace-doctor.md)
- List every project whose `specs/` is behind, each with the command that updates it. Entry: `dadaia doctor` (`SPECS-BEHIND`). Atom: [workspace-doctor](platform/workspace-doctor.md)
- Take a harness out, keeping every file and setting of the operator. Entry: `dadaia harness remove <name>`. Atom: [workspace-init](platform/workspace-init.md)
- Carry contexts and harnesses to another folder or machine; `--hard` adds the unpushed commits of the paused trees and of the open lanes and candidate tree. Entry: `dadaia export [--hard]`, `init --from <artifact>`. Atom: [context-portability](platform/context-portability.md)
- Say what this installation supports, for an agent to read first. Entry: `dadaia capabilities --json`. Atom: [capabilities](platform/capabilities.md)
- Reserve dev-server ports, so sessions that register them do not collide. Entry: `dd-cli-library`, `registry.py`. Atom: [server-registry](platform/server-registry.md)
- Run alike on Linux, macOS and Windows through one module that decides every host fact. Entry: `dd-bug-resolution`, `_platform.py`. Atom: [cross-platform-portability](platform/cross-platform-portability.md)
- Validate a candidate wheel as a consumer would. Entry: `dadaia certify`, `scripts/CONSUMER_VALIDATION_RECIPE.md`. Atom: [consumer-agent-support](platform/consumer-agent-support.md)

### The development flow

- Backlog: a stack of short entries the operator picks from. Entry: `dd-backlog-definition`, `backlog.py`. Atom: [backlog-ledger](sdd/backlog-ledger.md)
- Release: closed-scope candidates, their phases, the closure, the memory record and the ship. Entry: `dd-release-implementation`, `release.py`. Atom: [release-lifecycle](sdd/release-lifecycle.md)
- Worktrees: one tree per candidate, one per parallel job, lanes for the backlog and for fixes and small changes, each merged after its checks. Entry: `dadaia worktree <verb>`. Atom: [worktrees](sdd/worktrees.md)
- Bugs: one record per defect that stays open; every other defect lives in its fix commit. Entry: `dd-bug-resolution`, `bugs.py`. Atom: [bug-ledger](sdd/bug-ledger.md)
- Gates: the write policy before a tool runs, and the branch and secret checks at push. Entry: the harness hooks, `dadaia ci push-gate-check`. Atom: [sdd-gate-v3](sdd/sdd-gate-v3.md)
- Audits of bugs, specs and memory on request, and the decision records. Entry: `dd-audit-project`, `audit.py`; `specs/ADRs/decisions.jsonl`. Atom: [audits-canon](sdd/audits-canon.md)

### The agents

- Five personas the main thread dispatches: product, senior and junior engineering, research, review. Entry: `dd-manager-orchestration`. Atom: [agent-orchestration](agents/agent-orchestration.md)
- Handoffs and review verdicts, as validated JSON. Entry: `dd-handoff-emitter`, `verdict.py`; `dadaia reports validate`. Atom: [agent-comms](agents/agent-comms.md)
- One registry of personas, behaviors and rules, and a map giving each skill and scoped law an owner. Entry: `dadaia_workspace/public/entities/registry.json`. Atom: [agentic-entities](agents/agentic-entities.md)

### The harnesses

`init` takes one harness, and `init --from` those of the artifact; `dadaia harness add <name>` adds another. All read the root map and `.agents/skills/`.

- `claude`: sub-agent dispatch; the gate on file edits and on the shell act that writes a verdict. Atom: [harness-claude-code](harness/harness-claude-code.md)
- `codex`: the gate on file edits, a command policy, persona TOML. Atom: [harness-codex](harness/harness-codex.md)
- `kimi-code`: no file of its own in the workspace; its hooks sit in the user's Kimi home. Atom: [harness-kimi-code](harness/harness-kimi-code.md)
- `cursor`: the gate on every tool, injection at session start. Atom: [harness-cursor](harness/harness-cursor.md)
- `devin`: one hooks file; the rest is read natively. Atom: [harness-devin](harness/harness-devin.md)
- `copilot`: persona files and two hook files under `.github/`. Atom: [harness-copilot](harness/harness-copilot.md)

### Distribution

- Project the packaged law, skills, personas and hooks into the workspace, and report what drifted. Entry: `dadaia public install`, `dadaia public doctor`. Atom: [public-asset-distribution](distribution/public-asset-distribution.md)
- Publish the package to PyPI from the release pull request. Entry: `.github/workflows/release.yml`. Atom: [pypi-distribution](distribution/pypi-distribution.md)
- Grade an agent on three real tasks against the candidate wheel. Entry: `.github/workflows/eval.yml`, by dispatch. Atom: [agent-evals](distribution/agent-evals.md)

## Tech

- Python 3.12, Typer, Rich, jsonschema, packaging; everything else is the standard library, the skill scripts whole.
- State is JSON and JSONL files plus git; there is no database and no server.
- Stack, layers and development tools: `specs/memory/ARCHITECTURE.md`; tests and gates: `specs/memory/QUALITY.md`.

## Known limits

- The gate judges file-tool writes and one shell act. A file written by a shell command is not judged, and a commit, merge or branch move made with raw git meets no gate before the push or `dadaia worktree merge`.
- The gate fails open: a missing workspace venv, a timeout or an unreadable payload lets the write through, and a check that errors is skipped.
- Only the gate of Claude Code refuses a review verdict written by anyone but the reviewer; on every other harness that rule is law, not a check.
- Races between sessions show in git; nothing prevents them.
- Claude Code and Codex give a session id by themselves. In the others the operator exports `DADAIA_SESSION_ID` or `DADAIA_CONTEXT` before launch, and Cursor and Copilot receive the context only at session start.
- No check proves that the Codex hooks fire in a real session, and Codex runs none in a project it does not trust.
- Under Kimi Code, Cursor, Devin and Copilot a tool's cache can land inside a repository, and the doctor does not report it.
- The evals measure Claude Code alone.
- Law that no program checks: the size bar of a change lane, one writer per tree, test commits kept apart from code inside a candidate, the publication question.
- The doctor judges nothing in a `specs/` that is not at the canonical version and reports no error on it, so the doctor step of a merge or a CI passes such a tree.
- The doctor finds a dead command or path in memory, never a false sentence; only the memory pass and the reviewer do.
- `init` and an upgrade need the network, to resolve dependencies from PyPI.
- An export never carries a repository that has no remote. The soft artifact carries no unpushed work; the hard one leaves out job and task trees, `wt/*` branches with no tree and the unpushed commits of a repository's own checkout.
- Six harnesses are registered; any other, OpenCode included, gets no projection and no hook.
- The package is classified Alpha until a released wheel passes the consumer validation recipe.

## Product decisions

Each is in force until the operator rules otherwise; the number is its record in `specs/ADRs/decisions.jsonl`.

- One workspace holds the repositories; it is never a monorepo: one law then governs many projects (0015).
- A user's repository owes the library its own declared lines and local git, never a remote, a CI, a pull-request host or a toolchain: the library must work where none exists (0214, 0283).
- Records are written on request: a bug record only for a defect that stays open, a decision record only when the operator asks or for five costly classes, an audit only when he asks; the fix commit already tells the rest (0287).
- A candidate is worked in one tree, a task is a commit, and one fresh agent takes a whole job: a tree, a dispatch and a gate run cost more than a small task (0287).
- Memory is reconciled once per concluded release, and a change corrects the sentence it makes false: memory stays true without a pass at every closure (0287).
- No test and no existing assert leaves a suite without the operator's order: a deleted test leaves a blind spot no guard covers (0249).
- Only the operator accepts a decision and authorizes a publication: an agent that could accept one could undo his ruling (0151).
- An open bug ships only when the operator authorizes that exact record: the risk is his to take (0233).
- Development, tests and evals run only the build under development, never a published one: testing the last version proves nothing about this one (0274).
- Only `.github/workflows/eval.yml` calls a model, by dispatch and on Claude Code; one run is read before a publication: a model call on a pull request exposes a paid key (0217, 0285, 0287).
- A host fact is decided in one module and nowhere else: a fact decided in two places breaks on the host nobody tried (0220, 0265).
- The CLI touches the runtime state and brings `specs/` to the canon; any other write to `specs/` is a small script inside the skill that owns it: a contract then has one home (0018).
- No line or byte count gates a change, a `SKILL.md` over 500 lines excepted: size is a signal the reviewer reads (0143, 0170).
- `init` and `context create` bind no session; only `context bind` does, so a session never works in a context it did not name (0038).
- A foreign `specs/` tree is moved to `specs-bkp/` only with `--replace-foreign`, never overwritten: it is the user's work (0029).
- The doctor moves slop into a held folder and deletes only at its expiry, so a wrong move can be undone (0074).
- `context dead` refuses a dirty checkout instead of committing for the operator: unfinished work is his to place (0172, 0247).
