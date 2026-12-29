# specs/memory/AGENTS.md — Memory Rules

Scope: `specs/memory/**`; broader SDD rules are in the sibling `specs/AGENTS.md`.

Memory is current product truth: what the product is now, never how it got there.

- Product memory is `dd-product-engineer`'s.
- A change that makes a sentence of an atom or of the photo page false corrects that sentence in the same diff, read with the job.
- Stale memory found later becomes a bug.

## 1. The two tiers

| Tier | Files | Changes how |
|---|---|---|
| Canonical memory | `ARCHITECTURE.md`, `QUALITY.md` | any section may be rewritten to state what the code is, naming its code evidence, with no ADR; a `### P-NN` principle keeps its `Measured by:` check |
| Product memory | `product/index.md`, `product/<area>/<slug>.md` | one pass per concluded release, by `dd-product-engineer`, written from what merged since the previous pass |


## 2. Canonical memory

- `ARCHITECTURE.md`: `## Principles`, `## Tech Stack`, `## Structure`. `QUALITY.md`: `## Principles`, `## Test architecture`, `## Gates`. Fixed `<!-- dadaia:fixed … -->` blocks keep their place.
- `## Tech Stack` is one line per technology, 8 to 15 lines — a soft ceiling a large stack may exceed, never with prose.
- A principle needs an existing mechanical check that fails when violated: `### P-NN · We …` / `Measured by:` (a doctor code, contract test, lint contract or CI job) / `Rationale:` one line. An unmeasurable rule is not a principle.
- Moving or deleting a statement is recorded row by row in the commit body's coverage table: old section -> new home, or `deleted: <reason>`.

## 3. Product memory — reconciled, never appended

- `product/index.md` is the photo page, at most 200 lines, hand-written by the pass: what the product is; one line per capability with its entry point and atom path; the tech names; known limits; standing product decisions. Every session loads it; atoms are read on demand.
- A product decision in force that an agent must respect is one line, with its reason, on the photo page, written in the turn the operator rules. `constitution.md` holds his decisions on how the project is run. One decision has one home.
- While a release stays open, the pass runs on the operator's order.
- Each atom item states one behaviour, limit or boundary as the feature's user sees it; an internal code name appears only when the user types or edits it (a verb, a flag, a file).
- What another law file states is a link in an atom, and an architecture principle belongs in canonical memory.
- Every atom declares `sources:` — the repo path globs of the code it describes.
- The pass: `dd-release-implementation`'s `MEMORY-UPDATE.md`.

## 4. Tree, format, validation

- `MEMORY_PY` = `python3 .agents/skills/dd-spec-navigator/scripts/memory.py`.
- `MEMORY_PY check --specs <specs-dir>` (`LEDGER-MEMORY-SCHEMA`) fails when an atom does not read; `MEMORY_PY drift --since <sha> --specs <specs-dir>` prints the memory worklist over a window.
- Frontmatter `memory-frontmatter-v1`, applied by `LINT-1`: `slug`, `title`, `tldr`, `summary`, `tags` on every atom, `sources` on every product atom; a stray field is a hard error.
- Body: curated headings only; `[[slug]]` wikilinks resolve by slug, never a path; no history heading, and no history line — a date or a release, candidate, task or FR id anywhere, or a history phrase in a product atom, is a `LINT-1` history-line error.
- Fix findings at the source atom.

Generated from this release's scaffold image. Project teams may customize this file; `.dadaia/.venv/bin/dadaia doctor` reports drift instead of overwriting it.
