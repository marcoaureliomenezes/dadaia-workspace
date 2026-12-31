---
slug: pypi-distribution
title: pypi-distribution
tldr: The PyPI package on one version axis, two console-script names, the OIDC pipeline, the wheel contract and the derived docs.
summary: dadaia-workspace publishes to PyPI under OIDC trusted publishing from the release-please workflow; release-please owns the version, the CHANGELOG and the tag, the manifest carries the published floor, pyproject the label of the build under development, and every test, eval and smoke run validates only that build.
tags: [distribution, pypi, release, packaging]
sources:
  - .github/workflows/**
  - release-please-config.json
  - dadaia_workspace/cli/main.py
  - dadaia_workspace/__main__.py
  - pyproject.toml
  - scripts/**
---

## Pipeline

- `pip install dadaia-workspace` installs the library and one CLI under two names, `dadaia` and `dadaia-workspace`, so `uvx dadaia-workspace init <dir> --harness <name> --repo <url>` runs without an install; `python -m dadaia_workspace` is the same CLI.
- `.github/workflows/release.yml` runs on every push to `main` and maintains one release PR; merging it writes the CHANGELOG section, creates the tag and starts the publish jobs ([[release-lifecycle]]). A manual dispatch on `main` naming an existing `vM.m.p` tag runs the publish jobs again for that tag; any other tag is refused.
- Nothing is published until the `ci.yml` checks pass, the wheel is built from the tag, a human approves the `release-gate` environment and `smoke-test` passes on the built wheel. The upload runs in the `pypi` environment under OIDC trusted publishing, with no long-lived token.
- `smoke-test` walks the three onboarding levels from the built wheel: `uvx --from <wheel> dadaia-workspace init --repo <file:// bare repo>`, `specs init --context`, then `doctor --context`.
- `e2e-python` runs the onboarding journey on every push to a watched branch, on every PR into `main` or `develop` and before publish: `uvx --from <built wheel>` over `file://` bare repos, with a failed then corrected create, a second project that has an associated repo and the quickstart's three shell blocks as printed. There an absent `uvx` fails instead of skipping.
- That journey starts from a workspace a published version made, frozen as an archive under `tests/fixtures/`. `init` takes it over, a second `init` upgrades it, and the `SPECS-BEHIND` fix the doctor prints, run as printed, brings its project current in one commit ([[workspace-doctor]]).
- `python scripts/ci.py [<job>…]` runs the steps of `ci.yml`'s Linux jobs, the two that judge a PR's title and source branch aside. It prints `PASS`/`FAIL <step>: <command>` per step and exits 1 on any failure, 2 on an unknown job ([[QUALITY]]).
- The tracked `verify:` line, the gate a merge runs once ([[worktrees]]), is `python scripts/ci.py job`: lint, typecheck, the guards `no-model-api-in-ci` and `workflow-never-rules`, the small tier and `doctor --specs-dir specs`. The other gates of [[QUALITY]] run in CI only.
- The Windows and macOS legs — importability, the small tier and the coverage run — run on pull requests only; neither a push nor the run before publish judges those systems.
- `scripts/ci.py --changed` runs only the tests `scripts/impact.py` selects: a test is reached when it imports a changed module, directly or through others, and a changed skill script reaches its mirrored `tests/public/skills/dd_<skill>/` folder.
- `scripts/mutate.py --base <ref>` mutates only the lines a diff adds, at most three mutants per line, and prints each mutant's fate with its killing tests, the score and the diff's line and branch coverage; `--home` adds the kill matrix. It is an optional review readout, never a gate.
- `.github/workflows/eval.yml` is the one workflow that calls a model: by dispatch only, one secret per leg, each leg's results scanned before their upload ([[agent-evals]]). What the `no-model-api-in-ci` guard refuses: [[QUALITY]] P-33.
- Poetry is CI and release tooling, never a dependency: every workflow job that needs it installs it as one `pipx install poetry==<version>` pin, and the `poetry-below-the-floor` guard refuses a pin below the CVE floor.
- The guards refuse a text-mode subprocess call without an `encoding` in `dadaia_workspace/` and `scripts/`, and lint refuses a text open without one: the host's locale would decode it. No workflow sets a UTF-8 mode, so the Windows and macOS legs run on each host's own encoding.
- Coverage data lands in a temp directory outside the checkout, removed when pytest exits, and covers the hooks' subprocesses.

## One version axis, two positions

- `.release-please-manifest.json` holds the last published number, the floor the next bump starts from, and the CHANGELOG's top section equals it.
- `pyproject.toml` `version` labels the code under development, `<release>rc<N>` for the live release's newest candidate, and holds the published number once that release ships. The guards refuse any other value and name the expected one.
- The release PR carries the number proposed next: the `release-as` of `release-please-config.json` while the file holds one, else the next bump from the Conventional Commits since the floor.
- Tests, evals and the release install only the current build: the `published-dadaia-workspace-install` guard refuses a pin, tag, range or bare name of a published `dadaia-workspace` under `.github`, `tests`, `evals` and `scripts`. `uvx dadaia-workspace init` and `--from <path>` stay legal, and third-party dependencies still resolve from PyPI.
- A `v<version>` tag exists only for a number release-please released. Withholding the `release-gate` approval leaves the tag and the CHANGELOG section without an upload, and the next release takes a new number.
- `CHANGELOG.md` is written by release-please; a hand-written legacy section is never renamed, renumbered or deleted.

## Wheel content contract

- The wheel ships `dadaia_workspace/` with the full `public/` tree, so `dadaia init` needs no asset download; the workspace venv's dependencies still resolve from PyPI ([[public-asset-distribution]]).
- The runtime dependencies are Typer, Rich, jsonschema and packaging; PyYAML, `pytest-cov` and every test tool sit in the dev group only, so neither the wheel nor `public install` carries them.
- The wheel does not ship the consumer-validation recipe: it lives in `scripts/CONSUMER_VALIDATION_RECIPE.md`, the developer's matrix run against every candidate wheel before deploy ([[consumer-agent-support]]). Those candidate wheels are throwaway and never mint a published version.
- A venv bootstrap installs the running distribution (editable from a checkout, else its re-packed wheel); `DADAIA_BOOTSTRAP_PACKAGE=<wheel>` makes it install a named candidate wheel instead.

## Discovery surfaces

- One tagline: `pyproject.toml`'s `description`, `README.md`'s first paragraph and `llms.txt`'s `> ` line are the same sentence. The README is the PyPI long description, so every link in it is absolute.
- PyPI shows five links: `Homepage` (the author's project page), `Repository`, `Documentation` (the repository's `docs/` folder on `main`; no separate site is published), `Changelog` and `Issues`. Every keyword names something the README says.
- Every command's `--help` states behaviour in the reader's words — no requirement, task, audit or ADR id — and every example line spells the absolute venv CLI. `docs/cli.md` is generated from the same commands.
- The `Development Status` classifier stays `3 - Alpha` until a released wheel passes the consumer-validation recipe ([[consumer-agent-support]]).
- The channels are PyPI, the GitHub repository page, `docs/`, `llms.txt` as the agent index and `llms-full.txt`: the full text of every repository page `llms.txt` links, in its order, the changelog excepted, written only by `scripts/llms_full.py`. Authored documents are reconciled from product memory.

## Dependencies

[[QUALITY]], [[release-lifecycle]], [[public-asset-distribution]], [[cross-platform-portability]], [[consumer-agent-support]], [[worktrees]], [[agent-evals]], [[workspace-doctor]].
