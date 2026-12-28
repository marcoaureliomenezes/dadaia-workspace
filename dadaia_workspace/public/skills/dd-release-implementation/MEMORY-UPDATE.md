# MEMORY-UPDATE — dd-release-implementation (RC-FLOW step 4 detail)

Disclosed reference reached at `SKILL.md` step 7 — `dd-product-engineer` runs it once per concluded release, before publication, or on the operator's order while the release stays open. Its tree, which holds its `memory` record too: the `wt-rc` reconcile commits (`RC-FLOW.md` step 4) inside a candidate, a `wt-change-<slug>` tree outside one, or, only when the pass writes `specs/` alone, a `wt-backlog-<slug>` lane. Memory is reconciled from the code diff, never appended to.

## Protocol — delete, update, add

1. In a `wt-rc`, the pass follows `phase CLOSURE` and is the reconcile's last step (`RC-FLOW.md` step 4).
2. `python3 .agents/skills/dd-release-implementation/scripts/release.py drift --specs <specs-dir>` — exit 1 means there is work; its output is the authoritative worklist, over the window `RELEASE-EVENTS.md` states.
3. For each listed atom, read `git diff <since>..HEAD -- <matched paths>` in full, then edit the atom in this order and no other:
   - DELETE every claim the code no longer supports — a verb, a file, a behavior, a number.
   - UPDATE every claim whose behavior changed; the tldr and summary are claims too.
   - ADD what is new, only after the two passes above.
4. For each uncovered unit, write one atom (`product/<area>/<slug>.md`, frontmatter with `sources` globbing the unit) and name it in `--changed`; for a feature that died, delete its atom and its wikilinks.
5. History lines are `LINT-1` errors (`specs/memory/AGENTS.md` §Tree, format, validation) — say what the product does, never when it started.
6. Rewrite the photo page `product/index.md` (`specs/memory/AGENTS.md` §Product memory), then run `python3 .agents/skills/dd-spec-navigator/scripts/memory.py check --specs <specs-dir>`.
7. In the same tree, before its merge: reconcile the repo's derived docs from every changed atom.
8. Commit the atoms, then `python3 .agents/skills/dd-release-implementation/scripts/release.py memory --reviewed <slugs> --changed <slugs> --specs <specs-dir>` — it derives the window and records `since`/`until` itself; `reviewed` names the entries read and left as they were, `changed` those rewritten or created.
9. `.dadaia/.venv/bin/dadaia doctor`: `LEDGER-RELEASE-SCHEMA` (the memory record), `MEM-DRIFT-2` and `LINT-1` (history lines included) clean; the tree's merge waits until they are.

## Canonical memory

- `ARCHITECTURE.md` and `QUALITY.md` change only as the memory law says (`specs/memory/AGENTS.md` §The two tiers).

## Product memory is a folder of atoms

- `product/<area>/<slug>.md`: one atom per feature — what it does for its user, its boundaries, its current behavior, its runtime state, its dependencies as `[[slug]]` links; no implementation tour, no principle.

*Done when:* the memory pass is complete: the latest `kind: memory` entry covers every authoritative worklist entry, `.dadaia/.venv/bin/dadaia doctor` is clean, and each changed atom lands with its reconciled derived docs in the same merge.
