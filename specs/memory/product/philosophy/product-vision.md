---
slug: product-vision
title: One workspace, many repositories, one law
tldr: One workspace keeps project repositories inside it and governance outside; each context spans one main repository and any associated repositories.
summary: Agents start at one workspace root and work on contexts of repositories through git worktrees; documents carry the lifecycle, and a merge needs a verdict bound to its diff and the repository's own verify command.
tags: [vision, paradigm, principles]
sources:
  - dadaia_workspace/public/data/AGENTS.md
  - dadaia_workspace/core/harness_registry.py
  - dadaia_workspace/core/invocation.py
  - dadaia_workspace/features/spec_context/gate_policy.py
  - dadaia_workspace/hooks/ctx_inject.py
  - dadaia_workspace/public/skills/dd-gitflow-default/scripts/_worktree_end.py
  - dadaia_workspace/cli/commands/help.py
---

## Paradigm

- An agent session starts at the workspace root; one launched elsewhere loads no persona and no hook, so it stands in for no role. Under Claude Code and Codex, `context bind` and every write verb of `verdict.py` and `worktree.py` refuse it ([[context-management]]).
- Product repositories live under `repos/<slug>/`; governance, projections, skills and runtime state live outside them.
- A context is one main repository, where `specs/` lives, plus associated repositories. A workspace holds many contexts and a context may span many repositories; this is not a monorepo ([[context-management]]).
- Repository changes land from canonical worktrees. An agent writes only `specs/audits/` directly in a repository checkout; `context create` clones the checkout, and `specs init` brings its `specs/` to the canon there ([[worktrees]]).
- The same authored law reaches every registered harness through native files or projections ([[agentic-entities]]).

## Product principles

- Context is explicit: a bind scopes the session to one context's repository set and injects its constitution, its tech stack and its product photo page; atoms are read on demand.
- Documents are the lifecycle: backlog, approved definition, release state and record stores carry progress; no workflow engine advances them ([[release-lifecycle]]).
- A review verdict is written by the reviewer's own tool and binds to the judged sha and diff; a merge that needs one refuses any other diff ([[agent-comms]]).
- Runtime state, reports, handoffs and projections stay in their canonical homes, never in a repository; tool caches do so only where the harness carries an environment ([[agentic-entities]]).
- A repository declares one tracked `verify:` command. The merge of a job, candidate, hotfix or change tree runs it and refuses a repository that declares none; a backlog lane's merge runs none ([[worktrees]]).
- A change tree's merge also refuses a commit that mixes tests and source, with no second repository command.
- Product memory is reconciled from the code once per release; the CLI reference is generated from the live command tree.

## Dependencies

[[spec-context-project]], [[public-asset-distribution]].
