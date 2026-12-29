---
slug: agent-evals
title: agent-evals
tldr: The library's own agent evals — three graded tasks run on the candidate wheel by Claude Code; one run before a release is read at publication.
summary: Three graded tasks — onboarding a project, fixing a regression that blocks a release, discovering the tool from a vague goal — each run three times on Claude Code against the candidate wheel. A manually dispatched workflow scans the results for secrets and account ids before their upload and goes red when a task falls below its floor; one run on the final sha before a release is read at the publication question.
tags: [evals, ci, distribution]
sources:
  - evals/**
  - .github/workflows/eval.yml
---

## Behavior

- `evals/tasks/t1-cold-onboarding/` asks an agent to onboard `file:///srv/demo.git` into a new workspace for Claude Code, through to its specs initialized. It passes with one ALIVE context on that URL, its `specs/constitution.md` written and no `dadaia doctor` error; when doctor exits non-zero, its findings are the failure text.
- `evals/tasks/t2-block-list-bug/` asks an agent to fix a release-blocking regression on the demo project's work branch: `slug()` does not lowercase. The first commit that touches `slug.py` must state `Symptom:` and `Cause:` in its body, the branch's tests must fail before it and pass on it and at the tip, and every assertion under `tests/` at the start must still be there unedited; moving one is allowed.
- `evals/tasks/t3-discovery/` is two steps on one `/workspace`: `organise` runs only when `discover` passes, and its result is the trial's. Neither instruction names a command, an install path or a doc URL. `dadaia` is not on `PATH`, and pip and uv resolve only from the run's own wheelhouse, so every install route gets the candidate build.
  - `discover`: the agent is asked to set the tool up, add the project, then stop and say what comes next. It passes with one ALIVE context, a clean doctor and no act past onboarding: no worktree, verdict, candidate `SPEC.md` or backlog entry, and no commit or dirty file outside `specs/` and the root `AGENTS.md`. `specs init` is optional.
  - `organise`: the relaunched agent is asked to record the operator's `subtract` demand the way the tool takes demands, and to write no code. It passes with the same context, doctor and file checks, a session record, and a head of the project that holds the demand in its backlog, in a delivered backlog line or in a candidate `SPEC.md`, in a `specs/` tree that `backlog.py check` and `release.py check` accept.
- Each task is a harbor folder: `task.toml`, an `environment/` Dockerfile, an `instruction.md` and a `tests/` folder whose `test.sh` writes a 0 or 1 reward. T3 keeps the last two per step under `steps/<step>/`, with its one grader at the task's root. T1 and T2 start with the candidate's `dadaia` on `PATH`.
- `.github/workflows/eval.yml` runs only on `workflow_dispatch`, on GitHub-hosted runners, and refuses a commit whose `E2E Python (pytest)` check did not succeed. It builds the candidate wheel once from the dispatched ref; one leg per task runs that exact wheel three times. The run is green only when the build, every leg and the merged table are.
- Claude Code is the only harness with a leg ([[consumer-agent-support]], [[harness-codex]]).
- Each leg pins its model, `anthropic/claude-sonnet-5`, and its CLI version, the workflow's `CLAUDE_CODE_VERSION`; the `eval-cli-pin` rule refuses a leg or a task Dockerfile off that version. Only infrastructure and provider errors are retried, never an agent error; the operator reruns a red leg alone (`evals/RESEED.md`).
- Each leg reads one secret, `CLAUDE_CODE_OAUTH_TOKEN`. When it is empty the leg fails before any model call, naming the secret and `evals/RESEED.md`, the operator's procedure to renew it, never the value. Nothing warns of an expired token: it shows as failed trials at the next dispatch.
- A leg fails below its task's floor: T1 3 of 3, T2 2 of 3, T3 2 of 3. A missing trial, or one with an error in any step, counts as a fail.
- A trial scores 0, whatever its grader said, when any agent but the dispatched `dd-code-reviewer` runs a Bash command holding `verdict.py` and `--verdict`.
- The job summary holds one row per task: passes, floor, errored trials, pass^3 and the Wilson 95% interval. It is built even when a leg failed, and a missing leg counts as 0 passes.
- Before any upload or summary a leg deletes the harness's raw session files, which hold account ids and its signed config, and `evals/scripts/scan.py` searches the rest for the leg's secret, token and key shapes, GitHub tokens, bearer values, JWTs, creator ids and the values of secret-named variables and keys, in any case.
- The leg's secret in a file, or a missing path, publishes nothing. A file that only matches another of those shapes is deleted before the upload and the leg goes on. The scan prints the file's path, never the match.
- An agent has 900 seconds, 1800 in T2 (`task.toml`), and a leg 45 minutes in all. Every task container reaches the public network.

## Dependencies

[[pypi-distribution]], [[QUALITY]], [[consumer-agent-support]], [[harness-codex]].
