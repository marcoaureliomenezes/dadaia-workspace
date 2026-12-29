---
slug: consumer-agent-support
title: Consumer validation gate
tldr: dadaia certify runs the public-feature journey in a disposable workspace; the developer's recipe adds the checks a consumer agent runs on the installed wheel.
summary: dadaia certify runs the deterministic public-feature journey in a disposable workspace and probes each registered harness; a green run is necessary, never sufficient, since a release also needs the developer's validation recipe run against the installed candidate wheel.
tags: [consumer-validation, release-gate, sdd]
sources:
  - scripts/CONSUMER_VALIDATION_RECIPE.md
  - dadaia_workspace/features/certification/**
  - dadaia_workspace/infrastructure/certification_process.py
  - dadaia_workspace/cli/commands/certify.py
---

## The gate

- A consumer-side agent runs `scripts/CONSUMER_VALIDATION_RECIPE.md` against the installed candidate wheel. The recipe holds two lists, both required: the deterministic `F-` checks, `dadaia certify` among them, and the real-use `R-` checks. It is the developer's and never ships in the wheel ([[pypi-distribution]]).

## `dadaia certify`

- `dadaia certify [--json] [--keep]` runs the public-feature journey in a disposable workspace and reports one check per step: workspace init, capabilities, reconcile, specs scaffold, the context verbs from create to delete over an empty local remote, handoff validation, and the doctor.
- The disposable workspace sits under `.dadaia/tmp/certification/<id>/`, or under the system temp directory when the command runs outside a workspace; it is deleted at the end unless `--keep`.
- The journey runs with its own home and without the caller's session and context variables, and its commands act on the disposable workspace only.
- One live probe per registered harness ends the run, in the caller's own environment: the harness's own CLI answers `--version`, and Codex also answers one read-only prompt.
- A CLI that is absent, or a Codex account that cannot use it, is `SKIP`; only a `FAIL` makes the run exit 1.
- A probe proves that the CLI answers, never that its hooks fire, and it requires no minimum version.
- `--json` prints one `dadaia-certification-v1` document on stdout; the note naming a system temp directory goes to stderr.
- A failed certify check is a release blocker, yet a green certify never approves a release by itself ([[pypi-distribution]]).

## Dependencies

[[workspace-init]], [[ARCHITECTURE]], [[spec-context-project]], [[sdd-gate-v3]], [[workspace-doctor]], [[capabilities]], [[bug-ledger]], [[pypi-distribution]].
