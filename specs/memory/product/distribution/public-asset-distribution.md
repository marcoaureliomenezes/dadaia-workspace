---
slug: public-asset-distribution
title: public-asset-distribution
tldr: Public install stages packaged assets and projects shared law, agents, skills and every registered harness; public doctor reports projection drift.
summary: The install and doctor chain that distributes the agentic surface — deterministic staging, rendered personas, whole-folder skills, registry-derived harness files, specs scaffold, projection pruning and privacy checks.
tags: [public, assets, distribution, projection, privacy]
sources:
  - dadaia_workspace/features/public/**
  - dadaia_workspace/infrastructure/projection.py
  - dadaia_workspace/infrastructure/projection_rules.py
  - dadaia_workspace/infrastructure/public_assets.py
  - dadaia_workspace/infrastructure/public_assets_common.py
  - dadaia_workspace/infrastructure/install_plan.py
  - dadaia_workspace/infrastructure/install_helpers.py
  - dadaia_workspace/infrastructure/agent_transcodes.py
  - dadaia_workspace/infrastructure/runtime_transforms/**
  - dadaia_workspace/infrastructure/privacy_check.py
  - dadaia_workspace/core/harness_registry.py
  - dadaia_workspace/core/models/doctor_report.py
  - dadaia_workspace/core/models/install_ledger.py
  - dadaia_workspace/public/scaffold/**
  - dadaia_workspace/public/templates/**
  - dadaia_workspace/public/scripts/**
  - dadaia_workspace/cli/commands/public.py
---

## The chain

- `dadaia public install` first stages the packaged skills, agents, schemas and data under `.dadaia/agentic/`. It renders the law's zone, root, states and specs tables, and the venv CLI's spelling for the host, from the code, so a table an agent reads is the rule the tool applies. The manifest holds a SHA256 per file and no timestamp: an unchanged package stages identical bytes.
- It then projects the authored set — the root `AGENTS.md` map, scoped `AGENTS.md` files, `.agents/skills/` and `.agents/agents/` — plus each registered harness's agents, hooks and rule files. No separate staging verb exists.
- One harness registry drives every per-harness file: each harness is one record naming its directory, its persona transcode and its hook format, so adding a harness is one data row ([[agentic-entities]]).
- A hook is a wrapper that runs the library with the workspace venv's Python: an sh script, or a `cmd.exe` batch for Kimi on Windows. Each wrapper exports `DADAIA_RUNTIME`, the name of its harness ([[context-management]]), and gives a refusal in the shape that harness reads.
- Every harness gates its pre-tool event; a harness action with no such event would be one `public doctor` `[warn]`, and none is declared.
- Install compares content, not existence: a projection that differs from its render, a hand-edit included, is overwritten without `--force`, which only rewrites the identical ones too. An operator's own keys in a shared settings file are left alone, and a `settings.json` that is not readable JSON is refused, never overwritten.
- `public install` deletes a file it once projected when the library stopped shipping it or its harness left the roster, but only while its content is untouched; a hand-edited one is kept, with a `[warn]` line, and is the operator's from then on. From the shared `.claude/settings.json` only the library's entries leave ([[harness-claude-code]]). `dadaia harness add` deletes nothing.
- A skill is a folder projected whole to `.agents/skills/<name>/`; `.claude/skills/<name>` is a relative symlink to it, or a hash-verified copy where links are unavailable, and the install ledger records which.
- A skill folder ships as authored, with nothing copied into it. A fact several skills share lives once, in `dd-bug-resolution/scripts`, which the other skills' scripts and the package load ([[bug-ledger]]); a ledger script's schema lives beside it, in `<skill>/scripts/schemas/`.
- The five personas take their tier and effort from the template that `.dadaia/states/agent_model_policy.json` names, `balanced` when the file is absent ([[agent-orchestration]]). `public install --template <id>` saves that template before it installs, so it stays saved if the install then fails; an unknown id exits 1 and saves nothing.
- A persona's frontmatter is a strict subset of YAML; one without a closed block, or whose `read_only` is not `true` or `false`, fails the install.
- `public install` refuses the dadaia-workspace source repository root unless `DADAIA_ALLOW_SOURCE_ROOT_PUBLIC_INSTALL=1`.

## Doctor

- `dadaia public doctor` compares the package with staging, then staging with each projection, one status line per file. `[missing]`, `[drift]`, `[extra]` and `[error]` fail the run; `[ok]`, `[unsupported]`, `[not-applicable]` and `[warn]` do not.
- A persona is compared with its rendered form, so an applied template reads `[ok]` and a hand-edit `[drift]`; `[ok] model-resolution: template <id>` names the template.
- An `agent_model_policy.json` holding any key but `schema_version` and `applied_template` (`overrides` included) is a `[drift] agent-model-policy ERROR` line, fixed by `public install --template <id>`.
- A hook wrapper, shim or skill script with its exec bit cleared is a `[drift]` line ending `(not executable)`; with the bit set on a `noexec` mount it is `[unsupported]` (`filesystem mounted noexec`).
- A harness link that is retargeted or dangling, or a fallback copy that diverged, is one `[drift]` line.
- The privacy check scans the package's own `public/` assets, and a library checkout's root `AGENTS.md`, for the workspace's denylist terms and the packaged baseline patterns; a pattern skips only the paths it names, as in the push gate's scan ([[sdd-gate-v3]]). `[ok] public-privacy` appears only on a clean surface, and the test suite runs the check over the shipped assets, so a leak turns CI red.
- `install` and `doctor` cover the harnesses in `.dadaia/states/harness_profile.json` plus the shared authored set; a harness joins by `init --harness` or `dadaia harness add <name>` and leaves by `dadaia harness remove <name>` ([[workspace-init]]).
- A harness directory at the root whose harness is not in that profile is one `[warn]` line of `public doctor`; its files are not compared.
- Any other file in a harness directory belongs to the harness or the operator: `dadaia doctor` never moves it, and reports only a Markdown file in `.codex/rules/` and a `.codex/agents/*.toml` that cites a missing `dd-` skill or persona ([[workspace-doctor]], [[harness-codex]]).

## Scaffold and repo law

- The scaffolded `specs/` tree is the canon — `AGENTS.md`, constitution, canonical and product memory, releases, backlog, bugs, audits and ADRs — stamped at `specs_pattern_version: 14` ([[specs-migration]]).
- The scaffold writes only absent files: an existing file or a symlinked destination is skipped, and a linked directory below `specs/` refuses the whole run before any write ([[specs-migration]]).
- Each scaffolded `AGENTS.md` is the law of its area. `dadaia doctor --fix` (`TREE-5`) restores a missing one and refreshes an older shipped version; one the operator edited is reported, never overwritten ([[workspace-doctor]]).
- A projected `SKILL.md` over 333 lines is a `SKILL-MD-LENGTH` warning in `dadaia doctor`, and a shipped one over 500 fails the library's tests; no test or script pins another file's size.
- A shipped schema, message or law line states its rule, never the release, requirement, task or finding id it came from; a test searches the package's JSON, Python and public Markdown for such an id, the privacy baseline excepted.
- `dadaia specs init` writes the main repo's `AGENTS.md` when it is absent. It explains the `verify:` line every job merge requires and the `tests:` globs a project may add, and declares neither: the project writes them. Once written it changes only through a worktree merge, like any repo file, and is never overwritten.
- A memory atom whose frontmatter still carries a scaffold template token is `MEM-PLACEHOLDER-1` in `dadaia doctor`'s `specs` section, report only and never touched by `--fix` ([[workspace-doctor]]).
- `public install` never writes under `repos/`: a repo's `AGENTS.md` comes only from `dadaia specs init`.

## Shipped scripts

- The `pre-push` hook is one shipped script, copied into each repo's hooks folder, `core.hooksPath` honoured ([[context-management]]). It runs the `dadaia` of the first workspace venv found walking up from the repo's parent, never a repo-local `.venv`, and refuses the push with the reinstall act when none is found ([[sdd-gate-v3]]).

## Dependencies

[[agentic-entities]], [[pypi-distribution]], [[workspace-init]], [[workspace-doctor]], [[context-management]], [[specs-migration]], [[sdd-gate-v3]], [[consumer-agent-support]], [[harness-claude-code]], [[harness-codex]], [[harness-kimi-code]], [[agent-orchestration]], [[bug-ledger]].
