---
slug: capabilities
title: capabilities
tldr: "dadaia capabilities [--json] prints the installed contract: distribution and specs pattern versions, status tokens, the live verbs and harnesses."
summary: "A read-only verb an agent runs first in a new or upgraded session: a dadaia-capabilities-v3 JSON payload naming the installed distribution version, the canonical specs pattern version and status tokens, the context states, commands and selection contract, the Layer-1 harnesses, every command group with its subcommands and the certification schema id; the table view is a digest of the same payload."
tags: [capabilities, contract, provider, onboarding]
sources:
  - dadaia_workspace/features/capabilities/**
  - dadaia_workspace/cli/commands/capabilities.py
---

## Behavior

- `dadaia capabilities --json` prints one sorted-key JSON object, `schema_version` `dadaia-capabilities-v3` (`dadaia_workspace/public/schemas/dadaia-capabilities-v3.schema.json`); without `--json` it prints a short table (provider, specs pattern version, context commands, the machine-output hint).
- `provider.distribution_version` is the installed `dadaia-workspace` version, `0+source` when the package metadata is absent. It is the value an upgrade passes to `dadaia reconcile --expect-version`, which refuses any other installed version.
- `specs.pattern_version` is the canonical specs pattern version and `specs.status_tokens` the canonical `**Status:**` tokens, both the values the doctor enforces ([[workspace-doctor]], [[specs-migration]]).
- `specs.commands` lists the bare names of the `specs` subcommands, such as `init`.
- `contexts` carries `states` (`alive`, `dead`), `commands` (the bare name of every `context` subcommand) and `selection_contract` `explicit-or-caller-owned-bind` ([[context-management]]).
- `harnesses.layer_1` lists the registered entry harnesses, the values `dadaia init --harness` takes.
- `surfaces` maps every top-level command to its subcommand names — `{group: [subcommands]}`, a leaf command mapping to an empty list.
- `certification` holds only the schema id `dadaia-certification-v1`, the one `dadaia certify --json` prints ([[consumer-agent-support]]); no schema file ships for it.
- `consumer_requirements` states the consumer's obligations: exact provider version, reconcile after upgrade, load scoped context after bind, keep diagnostics whole.

## Boundaries

- Verbs come from the live command tree and harnesses from the harness registry, so neither names what the installation does not ship; the states, the selection contract, the consumer requirements and the certification id are fixed values.
- Only two command levels are listed: the verbs of `context repo` and of `worktree` are absent. Each group's `--help` carries them and the flags.
- The verb reads nothing from the workspace and writes nothing.

## Dependencies

[[consumer-agent-support]], [[workspace-doctor]], [[specs-migration]], [[pypi-distribution]], [[context-management]].
