# specs/backlog/ — Backlog Rules

Scope: this file governs only `specs/backlog/`.

- `BACKLOG_PY` is `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py`; its `--help` lists the verbs; live-entry curation is §2.
- The backlog is a stack the operator picks from: an entry is his demand, or the one line a review or an implementation names; none is scope until he picks it. `dd-product-engineer` curates `active[]`.
- A live bypass of a gate is a defect, never a backlog entry.
- The backlog is a single JSON document: `specs/backlog/BACKLOG.json`, `{schema: "backlog-v1", active: [...]}`.
- Full schema: `.agents/skills/dd-backlog-definition/scripts/schemas/backlog-v1.schema.json`.
- A closed item's history lives beside the document, in `specs/backlog/_archive/backlog_histo.jsonl`.

## 1. The document, plus its histo

- Fields: the schema. One record per slug, ever — a duplicate exit is structurally impossible.

## 2. Authoring rules

- An entry is a title, a description of at most three lines, its date (`opened`) and its source (`provenance`); `<slug>` matches `$defs.slug` of backlog-v1.
- The research that supports an idea lives in `specs/backlog/research/<slug>.md`, never in the entry.
- A new entry has `status: idea`; a later lowercase live token (`candidate`, …) is a hand edit, which `BACKLOG_PY check --specs <specs-dir>` validates.
- An entry leaves only by `BACKLOG_PY exit <slug> --disposition … --specs <specs-dir>`, which removes the `active[]` object and appends its one histo record.

## 3. Terminal disposition tokens

- An entry exits with one disposition of the vocabulary `BACKLOG_PY exit --help` lists: a delivery or supersession carries the release id in `release`, a rejection a one-line `reason`, a `to-bug` the id of its `BUGS.jsonl` record in `reason` — registration and exit share one `backlog` worktree.
- A postponed item stays in `active[]` with its status unchanged — it never exits.

## 4. Relationship to releases

- The pick is the SPEC's `**Origin:** backlog:<ids>` line; no status is written at pick time.
- `exit --disposition delivered --release <id>` is refused unless that SPEC's Origin names the slug.
- It exits once, at closure's disposition sweep, into `_archive/backlog_histo.jsonl`.
