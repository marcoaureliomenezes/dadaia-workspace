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
  - dadaia_workspace/public/scaffold/**
  - dadaia_workspace/public/templates/**
  - dadaia_workspace/public/scripts/**
  - dadaia_workspace/cli/commands/public.py
---

## The chain

- `dadaia public install` stages first: it copies `dadaia_workspace/public/` into `.dadaia/agentic/<type>/` with a SHA256 manifest that carries no timestamp, so an unchanged stage writes identical bytes, rendering the registry tables (zones, root canon, repo exclusions, specs canon) into the law fragments so every canon table in the projected law is the registry itself, less the legacy names the doctor only admits, and rendering the source spelling of the venv CLI through the one idempotent `workspace_layout.render_registry_tables` path; shipped history and the current law are compared after that same forward rendering for the host platform.
- It then projects the authored set — the root `AGENTS.md` map, scoped `AGENTS.md` files, `.agents/skills/` and `.agents/agents/` — plus each registered harness's agents, hooks and rule files. No separate staging verb exists.
- One harness registry drives every per-harness file: each harness is one record naming its directory, its persona transcode and its hook format, so adding a harness is one data row ([[agentic-entities]]).
- Hooks are the Python package `dadaia_workspace/hooks/`, rendered into each harness's own hook format: a wrapper finds the workspace venv's interpreter and runs a hook module — an sh script, or a `cmd.exe` batch where the dialect row names a Windows wrapper (Kimi) and the host is Windows — and every lane carries `DADAIA_RUNTIME` naming its harness record, by which the gate finds that record and the session-id rule knows whether to read the payload's id ([[context-management]]); a harness that reads another deny shape gets it from `dadaia_workspace.hooks.translate`; a harness action with no pre-event would be declared `ungated` in its dialect row (one `public doctor` WARN); every harness gates its pre-tool event, so none is declared.
- Install compares content, not existence: a differing staged hash overwrites without `--force`, which is reserved for a hand-edited projection; an operator's own keys in a shared settings file are left alone.
- A skill is a folder projected whole to `.agents/skills/<name>/`; `.claude/skills/<name>` is a relative symlink to it, or a hash-verified copy where links are unavailable, and the install ledger records which.
- Staging copies each skill folder as authored and nothing into it: no shared module, privacy baseline or schema is duplicated across skills. Each ledger schema lives in its writer skill's `<skill>/scripts/schemas/`, and a skill script reaches a shared fact by importing the sibling `dd-bug-resolution/scripts` module that owns it, the kernel the package also loads ([[bug-ledger]]).
- The five `agents/dd-*.md` personas stage generic and render into `.agents/agents/` with the tier alias and effort of the template `.dadaia/states/agent_model_policy.json` applies, `balanced` when absent ([[agent-orchestration]]); `public install --template <id>` saves that template before staging, an unknown id refused with exit 1; the Codex transcode fails closed on an alias `TIER_CODEX` does not map. The Codex persona TOML (`developer_instructions` included) and the Kimi hook block encode their values through the one encoder `toml_escape`, which round-trips any value; its multi-line form opens on its own line.
- Every persona transcode reads its frontmatter through the one kernel parser, a stdlib strict subset of YAML that equals `yaml.safe_load` or refuses, and keeps or drops a key through the kernel's one key-span function, so a key with a block value goes whole; a persona without a closed frontmatter block is refused, and `read_only` must be a YAML boolean.
- `public install` refuses the dadaia-workspace source repository root unless `DADAIA_ALLOW_SOURCE_ROOT_PUBLIC_INSTALL=1`.

## Doctor

- `dadaia public doctor` compares source against staging, then staging against each projection, printing one status line per file; `[missing]`, `[drift]`, `[extra]`, `[leak]` and `[error]` fail the run, `[ok]`, `[foreign]`, `[unsupported]` and `[warn]` do not; a persona compares against its rendered form, so an applied policy reads `[ok]` and a hand-edit `[drift]`; `[ok] model-resolution: template <id>` names the applied template. An overlay holding any key but `schema_version` and `applied_template` (`overrides` included) is an `agent-model-policy ERROR` `[drift]` line whose fix is `public install --template <id>`.
- A projected executable (hook wrapper or shim) with its exec bit cleared is a `[drift]` line ending `(not executable)`; with the bit set on a `noexec` mount it is `[unsupported]` (`filesystem mounted noexec`).
- One predicate (`link_entry_defect`) judges every harness view of the authored set: a retargeted or dangling link, or a diverged fallback copy, is one `[drift]` line.
- The privacy gate runs over source and staged assets with the denylist of the workspace holding them, each baseline pattern skipping only the file paths it names, as the push gate's scan does ([[sdd-gate-v3]]), and reports `[ok] public-privacy` only on a clean surface; CI treats it as a release gate.
- `install` and `doctor` cover the harnesses in `.dadaia/states/harness_profile.json` plus the shared authored set; `dadaia harness add <name>` is the one way a harness joins ([[workspace-init]]); the install ledger judges only the library's own projections, and `dadaia doctor` never classifies or moves any other entry in a harness directory — it is the harness's or the operator's ([[workspace-doctor]]).

## Scaffold and consumer fan-out

- The scaffolded `specs/` tree is the canon — `AGENTS.md`, constitution, canonical and product memory, releases, backlog, bugs, audits and ADRs — stamped at `specs_pattern_version: 14`; QUALITY carries principles, test architecture and gates, with no generated bug-balance section ([[specs-migration]]).
- The scaffold writes only absent files, each through one `O_CREAT|O_NOFOLLOW` open: an existing file or a symlinked destination is skipped, and a path escaping the tree through a symlinked parent is never written.
- Every scoped scaffold `AGENTS.md` is the system of record of its area; no test or script pins a file's byte or line count, the one exception the library's own `behavior-map.json` `SKILL.md` line limits (`skill_md_line_soft`, a doctor warning, and `skill_md_line_ceiling`), a map that lives beside the doctor and is never staged or projected; `TREE-5` heals each by shipped hash, and operator-owned files are never overwritten ([[workspace-doctor]]).
- A shipped schema, message or law line states its rule, never the release, requirement, task or finding id it came from; a contract test greps the package's JSON, Python and public Markdown for such an id, the privacy baseline excepted.
- The repo template lands with `dadaia specs init`: `repo-AGENTS.md` becomes the main repo's `AGENTS.md`, names its tracked `verify:` as the sole repository verification authority, and carries no test-path, stage or task-gate declaration. Once written it changes only through a worktree merge, like any repo file, and is never overwritten.
- A memory atom whose frontmatter still carries a scaffold template token is `MEM-PLACEHOLDER-1` in `dadaia doctor`'s `specs` section, report only and never touched by `--fix` ([[workspace-doctor]]).
- Consumer-repo `AGENTS.md` fan-out is gated by the canonical banner: absent creates, a stale banner is restored as `[updated]`, a bannerless file is `[foreign]` and never overwritten; a symlinked destination file is `[foreign]`.

## Shipped scripts

- `pre-push-ci-gate.sh` and `reference-transaction.sh` ship in the package (`dadaia_workspace/public/scripts/`, never staged, each hashed in `shipped-hashes.json`) as shims that find the workspace venv walking up from the repo root's parent, never a repo-local `.venv`, with no poetry fallback and no bypass text: the pre-push shim runs that venv's `dadaia` (`bin/dadaia` or `Scripts/dadaia.exe`) and refuses, closed, with the reinstall act when none is found; the reference-transaction shim runs that venv's interpreter (`bin/python` or `Scripts/python.exe`) on `dadaia_workspace.hooks.ref_transaction`, and passes with a warning when none is found. The hook installer copies them into each repo's `pre-push` and `reference-transaction` hooks under `git rev-parse --git-path hooks` ([[context-management]], [[sdd-gate-v3]]).

## Dependencies

[[agentic-entities]], [[pypi-distribution]], [[workspace-init]], [[workspace-doctor]], [[context-management]], [[specs-migration]], [[sdd-gate-v3]], [[consumer-agent-support]], [[harness-kimi-code]], [[agent-orchestration]], [[bug-ledger]].
