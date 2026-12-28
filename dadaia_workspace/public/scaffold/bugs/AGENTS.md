# specs/bugs/ — Bug Ledger Rules

Scope: this file governs only `specs/bugs/`.

- This directory holds the bug ledger: `BUGS.jsonl`, one JSON record per recorded bug, appended once.
- Schema: `bug-record-v1` (`.agents/skills/dd-bug-resolution/scripts/schemas/bug-record-v1.schema.json`).
- The ledger's ONE writer and validator — `bugs.py` below — is `python3 .agents/skills/dd-bug-resolution/scripts/bugs.py <verb> --specs <specs-dir>` — the worktree's `specs/` for a write (`dd-bug-registration` §2), `repos/<slug>/specs` for a read.

## 1. What a bug is

- A bug is a merged change that reproducibly breaks a documented contract — `--help`, the workspace law, a schema, a promised exit code.
- A record exists only for a defect that stays open: the operator asks for it; the change that found it merges without fixing it; or someone reproduces it on the published version. No confirmation precedes `bugs.py append`.
- A CRITICAL or HIGH audit finding of data loss or security, and a live bypass of a gate, are defects a change found and left open, never backlog entries.
- NOT a bug: a failure inside an unmerged worktree (rework), your own mistake, wrong usage, an environment limit, a designed validation whose `fix:` line runs, a law ambiguity, a missing feature. Unprinted law or doc text is fixed under commit shape 11, without a record.
- A red check is noise only after it ran again on the same base.
- A law ambiguity goes to `dd-grill-me`; a missing feature goes to the backlog.
- Redact local paths, IPs, hostnames, private names and secrets from every field, and from every command, output and artifact of the arc.

## 2. Resolution

- A defect is fixed in the tree that found it: a `test(` commit that fails for the cause, then the fix, its body carrying `Symptom:`, `Cause:` and, when the introducing commit is known, `Caused-by:`. The reviewer of the fix reads the stated cause. It needs no record and no lane of its own.
- In the middle of a candidate: own code not yet merged is rework; a defect in merged code that blocks the job or sits on its paths is fixed there; a red CI, a security finding and data loss open a `wt-change-<slug>` tree at once (`worktrees/AGENTS.md` §2), then `worktree sync`; the rest is one line in the backlog.
- After `release.py phase CLOSURE --specs <specs-dir>`, a fix to code that exists only on the `wt-rc` lands in that rc only for the block list: (1) the work branch's `verify:` line is red, or merging the change would turn the work branch's CI red; (2) a Stall; (3) the job cannot deliver its AC; (4) a security finding; (5) data loss or corruption. Its `test(` and fix commits name `block: <item>`, under the rc merge's `verify:` and `APPROVED` verdict, with no SPEC amendment; anything else is one line in the backlog.
- Ship refuses an open record unless the operator authorizes that exact id; the authorization is recorded verbatim and the bug remains open for the next candidate. The publication question that asks for it: `dd-gitflow-default`, heading "Steps", step 10.
- A record closes with its fix: `bugs.py resolve`, with the flags `dd-bug-resolution` Phase 6 names; a record's fix is the newest commit HEAD reaches and does not revert, whose message holds a line `fix(bugs): <id> — …` (a group lists its ids) or `refactor(bugs): <id> — …`, and `fix_sha` is its write-once hint.
- Lineage before any fix: `dd-bug-resolution/LINEAGE.md`.
- Commit exactly what the fix touched, never a blanket `-A`; a net-positive diff is judged by `dd-code-review` §6's Architecture lens at review.

## 3. Field classes

- Each field's class is its `x-mutability` in `bug-record-v1`; this law lists no fields.
- `immutable-core`: never rewritten once appended.
- `write-once`: settable once at closure, then immutable.
- `mutable-governance`: rewritten in place, atomic refuse-stale.

## 4. Authoring rules

- Register a new bug with `bugs.py append --specs <specs-dir> --bug-id <slug> --title ... --severity ...` and the remaining required flags.
- Every record change is one governance verb; `bugs.py --help` lists them.
- `status` and `closed_at` change only through the three terminal transitions (`resolve`, `supersede`, `reject`), never through `--set`.

## 5. Duties this ledger carries, and where each lives

- Diagnosing method, lineage first: `dd-bug-resolution` — window, cap, diff-trust rule, stated once there.
- Commit shapes for a registration and a resolution: `dd-gitflow-default`.
- CLI reference for filing: `dd-bug-registration`.
- The rest of Arm B (branch, concurrency, the `resolved` write): `dd-bug-resolution`.
