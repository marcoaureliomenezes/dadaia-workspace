# Distribution

Where dadaia-workspace is published and what each channel carries.

## Channels

| channel | artifact | how it is published |
|---|---|---|
| PyPI | the wheel; `README.md` is the long description and `pyproject.toml` the metadata | `.github/workflows/release.yml`: merging the release PR creates the tag, and the publish jobs, gated on `release_created` and on the operator's `release-gate` approval, upload under OIDC trusted publishing; one run of the library's own agent evals on the final sha before a release, read at the publication question |
| GitHub repository | the repository description, topics and homepage | set from the same tagline and keywords as `pyproject.toml` |
| Repository root | `llms.txt` — an index whose every line links to a derived document, the law, the CLI reference or the product photo page; `llms-full.txt` — the full text of every repository page `llms.txt` links, in its order, the changelog excepted | `llms.txt` committed and reconciled from product memory; `llms-full.txt` generated, never hand-edited, from the pages `llms.txt` links |
| Docs | the repository's `docs/` folder on `main`, with no build toolchain or site | every page reconciled from product memory |

## The PyPI metadata contract

Every field PyPI renders has exactly one home:

- **The number** — `.release-please-manifest.json` carries the last published number,
  the floor release-please bumps from; `pyproject.toml`'s `version` labels the build under
  development, `<release>rc<N>` for the live release's newest candidate until that release
  ships; the number proposed next lives in the open release PR, the one
  `release-please-config.json` pins with `release-as`, else the next bump. The
  CHANGELOG's top section equals the manifest. Tests, evals and the release smoke install only the current build,
  never a published `dadaia-workspace`.
  A `v<version>` tag exists only for a number release-please released.
- **The summary** — `pyproject.toml`'s `description`, the tagline, byte-equal to the
  README's first non-badge paragraph and to `llms.txt`'s `> ` line, pinned by
  `tests/contract/test_docs_derived_from_memory.py`.
- **The long description** — `README.md` itself (`readme = "README.md"`), derived like
  every other document; every README link is absolute, so it resolves on the PyPI page.
- **The links** — `[tool.poetry.urls]`: `Homepage` (the author's project page), `Repository`,
  `Documentation` (the repository's `docs/` folder), `Changelog` and `Issues`.
- **The keywords** — every keyword names something the README says.
- **The classifiers** — the `Development Status` stays `3 - Alpha` until a released
  wheel passes the consumer-validation recipe.

## What the wheel carries

The wheel ships `dadaia_workspace/` with the full `public/` tree (`.dadaia/.venv/bin/dadaia init` still
resolves the workspace venv's dependencies from PyPI). It does not ship the
developer's consumer-validation matrix, which runs against every candidate wheel before a
deploy. It installs one CLI under two console-script
names, `dadaia` and `dadaia-workspace`. Consumer-validation candidate wheels are
throwaway and never mint a published version; a venv bootstrap installs the running
distribution itself, and `DADAIA_BOOTSTRAP_PACKAGE=<wheel>` makes it install a named
candidate wheel instead. Withholding the
`release-gate` approval leaves the tag and the `CHANGELOG.md` section without an
upload, and the number is never reused.
