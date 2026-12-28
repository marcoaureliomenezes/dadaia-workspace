---
slug: consumer-agent-support
title: Consumer validation gate
tldr: A consumer-side agent running the developer's recipe on the installed candidate wheel is the release gate; approval needs zero FAIL, every EXCEPTION listed.
summary: The release gate is a consumer-side validation agent running the developer's validation recipe against the installed candidate wheel in throwaway workspaces; dadaia certify runs the deterministic journey in a disposable workspace and is necessary, never sufficient.
tags: [consumer-validation, release-gate, sdd]
sources:
  - scripts/CONSUMER_VALIDATION_RECIPE.md
  - dadaia_workspace/features/certification/**
  - dadaia_workspace/infrastructure/certification_process.py
  - dadaia_workspace/cli/commands/certify.py
---

## The gate

- A candidate wheel is certified by a consumer-side validation agent that runs the installed wheel outside this repository. Each check ends PASS, FAIL or EXCEPTION (the environment lacks a prerequisite the wheel does not own); APPROVED needs zero FAIL, each EXCEPTION is listed in the verdict line, and each FAIL is registered in the bug ledger ([[bug-ledger]]).
- `scripts/CONSUMER_VALIDATION_RECIPE.md`, the developer's validation recipe (never shipped in the wheel), holds two lists, both required: the deterministic `F-` checks, `dadaia certify` among them, and the real-use `R-` checks — among them a new backlog entry the doctor accepts, a doctor-clean fresh tree, a legacy placeholder atom the doctor reports and neither `--fix` nor `specs upgrade` rewrites, the bug record round-trip, the Kimi Code harness end to end, producers passing their own validators, the agent-model roster running on its mapped models, a hostile filesystem at bootstrap, no verb traceback on any failure, and an unrepairable environment limit never reported as repairable.
- A round runs in throwaway `dadaia init` workspaces, never the production one, through supported interfaces only: the CLI, the projected skill scripts and the hook entrypoints, with every cited verb and flag checked against live `--help`. It sweeps the whole list, probes a failed check's defect class on every sibling surface, and keeps command, exit code and output as evidence.

## `dadaia certify`

- `dadaia certify [--json] [--keep]` runs the deterministic public-feature journey in a disposable workspace under `.dadaia/tmp/certification/<id>/` (under a new system temp directory when no workspace is found), deleted at the end unless `--keep`, with its own home (`HOME`, and `USERPROFILE` on Windows) and the session and context variables cleared, and reports one check per step; its empty-remote step walks the onboarding levels — `context create --main-repo <bare remote>`, `specs init --context`, `context baseline`; its `context-bind` step binds as an operator terminal, `DADAIA_SESSION_ID` alone, the caller-owned path no hook judges; the bare remote is created with `core.longpaths=true`, so the journey also passes past Windows' path limit.
- One live probe per registered harness ends the run: the harness's own CLI answers `--version`, and Codex also answers one read-only prompt. A CLI that is absent, or a Codex account that cannot use it, is `SKIP`; only a `FAIL` makes the run exit 1.
- A failed certify check is a release blocker, yet a green certify never approves a release by itself ([[pypi-distribution]]).

## Dependencies

[[workspace-init]], [[ARCHITECTURE]], [[spec-context-project]], [[sdd-gate-v3]], [[workspace-doctor]], [[capabilities]], [[bug-ledger]], [[pypi-distribution]].
