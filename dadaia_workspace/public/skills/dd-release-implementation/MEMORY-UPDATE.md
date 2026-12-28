# MEMORY-UPDATE — dd-release-implementation (RC-FLOW step 4 detail)

`dd-product-engineer` runs it once per concluded release, before publication, or on the operator's order while the release stays open. Its tree, which holds its `memory` record too: the `wt-rc` reconcile commits (`RC-FLOW.md` step 4) inside a candidate, a `wt-change-<slug>` tree outside one, or, only when the pass writes `specs/` alone, a `wt-backlog-<slug>` lane.

## Protocol — delete, update, add

1. In a `wt-rc`, the pass follows `phase CLOSURE` and is the reconcile's last step (`RC-FLOW.md` step 4).
2. `python3 .agents/skills/dd-release-implementation/scripts/release.py drift --specs <specs-dir>` prints the worklist: every memory file, over the window `RELEASE-EVENTS.md` states.
3. Read every file whole, line by line, against the code it describes, and work its lines in the printed order. For `UPDATE`, read `git diff <since>..HEAD -- <paths>` in full; the tldr and summary are claims too.
4. For `ADD`, write one atom (`product/<area>/<slug>.md`, `sources` globbing the unit); a feature that died loses its atom and wikilinks.
5. Rewrite the photo page `product/index.md`, run `python3 .agents/skills/dd-spec-navigator/scripts/memory.py check --specs <specs-dir>`, and reconcile the repo's derived docs from every changed atom.
6. Commit, then `python3 .agents/skills/dd-release-implementation/scripts/release.py memory --reviewed <slugs> --changed <slugs> --specs <specs-dir>`, naming every file.

*Done when:* the `memory` entry is recorded, `.dadaia/.venv/bin/dadaia doctor` is clean, and each changed atom lands with its derived docs in the same merge.
