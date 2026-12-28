# PILLAR-SPECS — spec compliance

Disclosed sibling of `SKILL.md`, pillar 2. Input: `git log` over every commit in the audit window.
Also input: `.dadaia/.venv/bin/dadaia doctor --context <ctx> --json` at HEAD.

## Commit-shape conformance

1. Walk every commit in the window with `git log --format='%H%x09%s' --stat`.
2. Classify each by its subject-line pattern and staged-path set against the §3a shapes.
3. The shapes are defined once, at `dd-gitflow-default` §3a — this pillar reads that table, never restates it.
4. Flag a commit matching none of the shapes, or matching a message pattern while staging paths outside its set.
5. Severity: registration/backlog/ADR isolation violations are MEDIUM.
6. Report conformance per shape, never as one aggregate pass/fail — a finding must say which shape failed.

## Canon compliance

```bash
.dadaia/.venv/bin/dadaia doctor --context <ctx> --json
```

1. `--json` gives the structured sections and findings.
2. Each finding reads `<CODE> <verdict> <message>`; the message carries its own remediation.
3. Every non-zero-severity issue inside the window becomes a `FINDINGS-FORMAT.md` record with `pillar: "specs"`.
4. Record a WARN that `--fix` can repair mechanically as a finding too — this pillar measures, it never fixes.

## `_RELEASE.json` milestone completeness

1. For every release whose `_RELEASE.json` the window's commits touch, confirm the three canonical milestones.
2. The three milestones and the fields each writes: `dd-release-implementation/RELEASE-EVENTS.md` §Milestones.
3. Confirm each carries the fields that table gives it.
4. Flag a release with a `shipped` milestone but a missing earlier one — the chain has a gap.
5. For an archived release, check the same from `releases/_archive/<v>/_RELEASE.json`.

## SPEC provenance and the one exit

1. For each release's SPEC in the window, confirm `**Origin:** backlog:` names the backlog entry/entries it picked.
2. Confirm each picked entry left `active[]` exactly once, at that release's closure, as one `backlog_histo.jsonl` record.
3. Flag a consumed entry with no histo record, or with two — the one-exit contract is unmet.

## Jobs — the checks the code leaves to the audit

Input: the graph table of every PLAN the window touches and the job commits behind it (`dd-release-definition` §5 teaches the rules).

1. Jobs marked parallel with overlapping `W:` sets are MEDIUM.
2. Every path changed by a parallel job is in its `W:` set; a breach is MEDIUM.
3. Each AC names its test level (unit, integration, E2E, or no test with its reason); one that names none is LOW.
4. Post-approval changes: an approved SPEC or PLAN is never amended (`specs/releases/AGENTS.md` §2); an edit after `**Status:** Approved` is MEDIUM.

## Slop readout

Input: the ratchet modules and the window `from-sha..HEAD`. Output: the "Slop readout" table in `AUDIT.md`
(ratchet, baseline, HEAD, trend, verdict). Definition and signals: `dd-code-review`'s `SLOP.md`.

1. Run the repo's own ratchet checks; record each count beside its ceiling.
2. Trend each ratchet over the window: the count at the from-sha against HEAD, read-only: `git archive <from-sha>` under `.dadaia/tmp/<agent>/<YYYYMMDD>/` or `git show <sha>:<path>` — never a worktree or a stash.
3. Read the density of every SPEC in the window: bytes, words, codes per 1,000 words, numbered families outside FR/AC/`J<n>.T<k>`.
4. Read the GC: the findings of `.dadaia/.venv/bin/dadaia doctor --context <ctx>` at HEAD, and `archive/` tags whose branch survives.
5. Sample the ten commits with the most additions; apply `SLOP.md` S1-S5 to each diff — the audit proves the review worked, it never redoes it.
6. Fixed hunt, every audit: for each decision the window's diff touches, search code and law for a second answer — a restated rule, a second symbol; each is an S10 finding, HIGH.
7. One `FINDINGS-FORMAT.md` record per ratchet that rose or signal hit; ratchet rose HIGH, S4/S5 in a sample HIGH, S10 HIGH.

## Findings

- Every check above emits `pillar: "specs"` records via `FINDINGS-FORMAT.md`'s shape.
