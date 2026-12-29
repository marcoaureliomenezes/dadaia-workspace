---
name: dd-bug-registration
description: >
  Record a defect that stays open: rule out each NOT-a-bug case of specs/bugs/AGENTS.md §1, name the contract line violated and one reproducing command,
  redact, then append. Use when a record is due: the operator asks, a change merges without fixing the defect it found, or it reproduces on the published version.
---

# dd-bug-registration

> Who writes `bugs/**`: `specs/AGENTS.md`, Artifact authority; when a record is due: `specs/bugs/AGENTS.md`, What a bug is. Fixing a defect is dd-bug-resolution's.

## 1. Check

1. Open `specs/bugs/AGENTS.md` (the area's scoped law) and follow it.
2. Name the contract line violated: file and line, `--help` text, or schema key; check each premise of a record against the code before the record is kept, amended or overwritten.
3. Give ONE command that reproduces it, already run, with its exit code and output.
4. Rule out the `specs/bugs/AGENTS.md` §1 NOT-a-bug cases.
5. Severity: CRITICAL a stall or data loss; HIGH a contract broken on the default
   path; MEDIUM off the default path or with a documented workaround; LOW a message
   or cosmetic defect.

## 2. Register

1. Append the record:

   ```bash
   python3 .agents/skills/dd-bug-resolution/scripts/bugs.py append --specs <specs-dir> \
     --bug-id <slug> --reported-by <agent> --title "…" --severity LOW\|MEDIUM\|HIGH\|CRITICAL \
     --component … --context … --symptom … --repro … --expected … --correlates <ids>\|none
   ```
2. `--component` is the path of the failing component; siblings come from the files each recorded bug's fix commit touched, so no surface is typed.
3. `--correlates`: search `specs/bugs/BUGS.jsonl` and `specs/bugs/_archive/bugs_histo.jsonl` for the component path and the symptom, and list every hit; `none` only when both searches are empty.
4. Stage `BUGS.jsonl` and commit it in the tree and message of shape 1 of `dd-gitflow-default` §3a.
5. A bug belongs to the context whose tooling broke: its own `specs/bugs/`, plus an
   upstream report when the broken tool is someone else's.

## 3. Done when

- `python3 .agents/skills/dd-bug-resolution/scripts/bugs.py status --specs <specs-dir>` lists the id and `bugs.py check --specs <specs-dir>` exits 0, its commit staging `BUGS.jsonl`.

## 4. References

- `python3 .agents/skills/dd-bug-resolution/scripts/bugs.py append --help` — the full flag list.
