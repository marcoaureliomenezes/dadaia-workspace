# repos/dadaia-workspace — the library source tree

Hand-authored, repo-scoped. Not a projection: nothing here is regenerated.

- This repo is the **library** that scaffolds dadaia-workspace instances; the tree
  around it (`../../.dadaia/`, `../../.claude/`, root `AGENTS.md`) is the
  **instance**, projected from `dadaia_workspace/public/`.
- The always-on law is the workspace's root map, two levels up: read `../../AGENTS.md`.
- Change law or any AI-entity file at its source under `dadaia_workspace/public/`,
  then re-project from the workspace root with `.dadaia/.venv/bin/dadaia` (Windows
  `.dadaia/.venv/Scripts/dadaia.exe`): `public install`, `public doctor`.
- A library change is unfinished until the instance reflects it; never hand-edit a
  projected instance file to fake the result.
- Any failure of a workspace operation here is a defect of this library, handled
  per `specs/bugs/AGENTS.md`.

The job gate runs this tracked command once as argv (never a shell) from the worktree root,
with the workspace venv first on `PATH`:

verify: python scripts/ci.py job

The two CI-secret guards run in the job gate; the other guards, contract coverage, integration and e2e run in this repository's CI only.

- The developer's pipeline — `.github/`, `scripts/ci.py`, `scripts/guards/`, `tests/`, Dependabot/SAST, mutation and test-audit — is private to this repository and never ships. What ships (`dadaia_workspace/public/**`, the projected law, the skill scripts) requires of a user's repo only its own `verify:` lines and local git: never a remote, CI, `gh`, a PR host or a language toolchain. `tests/infrastructure/test_privacy_check.py`'s `test_public_law_names_no_private_pipeline` is the mechanical half.
- A review of a diff here may carry `python scripts/mutate.py --base <work branch>` (score, survivors, kill matrix) and the diff's branch coverage from that run as optional evidence, never required. Neither is a gate: no test reads either as pass or fail; the script and its `pytest-cov` use stay out of the built wheel.

- Versioning here: release-please owns the version, tag and CHANGELOG; the work branch
  is named for the live release (`_RELEASE.json`).
- The rc's define commit `chore(release): rc-<N> is labelled <release>rc<N>` sets `pyproject.toml` to
  `<release>rc<N>`; `scripts/guards/repo.py`'s version-label guard enforces it.
- Tests never pip-install into a venv (exhausts disk) and never use `time.sleep`/`threading.Barrier` in unit tests.
- Dev tools (pytest, ruff, mypy, lint-imports) come from the `dev` group, installed into
  the workspace venv from this repo's root: `VIRTUAL_ENV=../../.dadaia/.venv poetry install --no-root --with dev`.
