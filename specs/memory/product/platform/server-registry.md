---
slug: server-registry
title: server-registry
tldr: Dev-server port registry with TTL and PID tracking, so sessions that register their ports do not collide; one stdlib skill script, no CLI verb.
summary: python3 .agents/skills/dd-cli-library/scripts/registry.py keeps .dadaia/states/server_registry.json — per-project ports with TTL and PID, deterministic next-port allocation, idempotent register, release, stale sweep and a read-only scan of unregistered OS listeners.
tags: [server, registry, ports, ttl]
sources:
  - dadaia_workspace/public/skills/dd-cli-library/scripts/registry.py
  - dadaia_workspace/public/skills/dd-bug-resolution/scripts/_ledger.py
  - dadaia_workspace/public/skills/dd-bug-resolution/scripts/_platform.py
  - dadaia_workspace/public/skills/dd-bug-resolution/scripts/_refusal.py
  - dadaia_workspace/public/skills/dd-bug-resolution/scripts/_root.py
  - dadaia_workspace/features/workspace/service.py
---

## Behavior

- Every verb is `python3 .agents/skills/dd-cli-library/scripts/registry.py <verb>`: `list`, `next`, `register`, `release`, `clean`, `scan`, standard library only; exit 0 on success, 1 on a refused verb, which prints one `[error]` line and one `fix:` line.
- `list [--project <name>] [--status active|stale|all] [--json]` shows entries, active by default.
- `next --project <name> [--min-port N] [--max-port N] [--json]` returns the project's live port if it holds one, else a base port hashed from the project name in 3000-3999, else the first free port; a full range exits 1 naming `clean`.
- `register --port N --project <name> [--url] [--pid] [--ttl <hours, default 8>] [--description]` drops stale entries first and exits 1 naming the owner when another project holds the port; any explicit port is accepted.
- Registering a port the project already holds succeeds and changes nothing: the first TTL, PID and URL stay.
- `release --port N` and/or `--project <name>` removes matching entries; a port that is unregistered or owned by another project exits 1.
- `clean [--dry-run]` removes entries whose TTL elapsed or whose PID is gone, on every host.
- `scan [--json]` is read-only: it lists the TCP listeners on ports from 1024 up that no entry covers, with their command line and cwd, and marks `lan_exposed` for wildcard binds. A listener whose owning PID is unknown is left out, and without `/proc` or `ss` the list is empty.

## Boundaries

- `next` and `register` read only the registry, never the host's listeners: a port held by a process nobody registered is still offered; `scan` shows it where it can.

## Runtime state

- `.dadaia/states/server_registry.json` holds a version, the default port range and the entries; [[workspace-init]] seeds it empty.
- The script finds it from the cwd in the nearest workspace above, skipping a root `DADAIA_FENCED_ROOTS` names; `--registry <path>` overrides, and is the fix when no workspace is above.
- A file that is not UTF-8 is refused with the fix to delete it; the next run then starts an empty registry.

## Dependencies

[[workspace-init]], [[public-asset-distribution]].
