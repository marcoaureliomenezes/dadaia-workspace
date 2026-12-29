# specs/ADRs/ — Architecture Decision Record Rules

Scope: this file governs only `specs/ADRs/`.

## 1. Shape

- JSONL, one record per line, `decisions.jsonl`, `decision-record-v1`.
- Fields, `options` and `status` values: the schema; `id` is zero-padded, monotonic, gap-free and never reused.
- A record is written when the operator asks, or when the grill opens one (`dd-grill-me`, `references/adr.md`) for a vendor or outside service, hosting, a data store, authentication and privacy posture, or spend.
- `.dadaia/.venv/bin/dadaia doctor` (`LEDGER-ADR-SCHEMA`) validates every record and the numbering.
- Schema: `.dadaia/agentic/schemas/ADRs/decision-record-v1.schema.json`.

## 2. Acceptance law (operator-only)

- Any agent may append a record with `status: "proposed"` for a decision §1 names.
- One decision per change set; never one per statement that merely exists.
- Only the operator accepts: the main thread writes `accepted` with `ruling: {date, words}` (his verbatim words, in the turn he rules; the question plus the chosen option, never only an answer id); never delegated, and no role agent writes `accepted` or `ruling`.
- `accepted` is then immutable: `context`/`decision`/`consequences` never rewritten again.
- An accepted decision changes only through a new record that quotes the operator's words in `ruling`, naming the earlier `id` in `supersedes` (one id, or comma-separated ids ascending) or `amends`; a superseded record keeps its `id` and line, with `status: superseded`.
- The main thread writes `rejected` on the operator's ruling.

## 3. Commit shapes

- The ADR commit shapes (propose, accept, reject): `dd-gitflow-default` §3a.
