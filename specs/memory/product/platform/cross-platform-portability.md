---
slug: cross-platform-portability
title: cross-platform-portability
tldr: Linux, macOS and Windows through one OS boundary, the kernel's _platform.py, deciding every host fact; core/platform.py is the package's door to it.
summary: One module, dd-bug-resolution/scripts/_platform.py, decides every host fact for the package and the skill scripts, text is UTF-8 with LF everywhere, and a printed fix line is spelled so that it runs in the host's shells.
tags: [platform, cross-platform, portability, windows, macos, linux]
sources:
  - dadaia_workspace/core/platform.py
  - dadaia_workspace/public/skills/dd-bug-resolution/scripts/_platform.py
---

## The boundary

- The package imports and the CLI starts on Linux, macOS and Windows. Only the kernel's `dd-bug-resolution/scripts/_platform.py` reads `sys.platform` or spells a shell word: no other module of the package and no other skill script does ([[bug-ledger]]).
- It decides the venv layout, path rooting and separators, the exec bit, process liveness and listeners, file owners, atomic swap and links, the variables a child reads its home from, text I/O, child processes and shell spelling.
- The package reaches it through `core/platform.py`, a skill script by importing it, a test through `tests/helpers/oslib.py`. A test swaps `core/platform.py`'s `PLATFORM` to judge another host.
- Text is read and written as UTF-8, with LF on every host. A file that is not UTF-8 is refused with an `Agent action:` to re-encode the named line in place; the doctor reports it once per path as `SPEC-DOC-002` ([[workspace-doctor]]).
- Child output is decoded as UTF-8 with bad bytes replaced, and the CLI, the skill scripts and the hooks that print text make their stdout and stderr UTF-8.
- On Windows a read or a swap of a file another process holds open is retried for about half a second, then raises; a junction counts as a link; a symlink the host refuses becomes a copy ([[public-asset-distribution]]).

## Shell spelling

- Every runnable line a fix or message prints carries real values and is spelled by one rule. On POSIX each word is `shlex`-quoted.
- On Windows the line reads alike in Git Bash, cmd and PowerShell: backslashes become `/`, plain words stay bare, and any other word, a number-like one and the empty one go in double quotes.
- On Windows a word holding `"`, `$`, `` ` ``, `%`, `!`, a line break, a typographic quote or an unusual Unicode space cannot be spelled, nor can a program path that needs quotes, one with a blank included. The line is then printed as `Agent action: run <the words as they are>, quoting <word> for your shell`, never as a runnable one.
- The `Agent action:` and `Operator action:` labels come from one producer, which refuses a sentence that already holds a label ([[sdd-gate-v3]]).
- A fix that creates a directory is one interpreter call that runs unchanged under sh, bash, cmd and PowerShell.
- A test runs a printed line through every shell installed on the host and checks that the words come back unchanged.

## Limits

- There is no port, no adapter pair and no per-platform wiring, and no file lock: context and session state are coordinated without locking.
- Harness hooks are Python modules behind generated wrappers: a sh script, or a `cmd.exe` batch where the harness's Windows shell is cmd. The git `pre-push` hook is a sh script that finds the workspace venv and runs the CLI ([[sdd-gate-v3]]).
- Skill scripts use only the Python standard library. The dev-server registry judges whether a process is alive on every host, but lists listeners only where `/proc` and `ss` exist ([[server-registry]]).
- CI runs Windows and macOS legs beside Linux, and `pyproject.toml` declares exactly those three systems.

## Dependencies

[[sdd-gate-v3]], [[public-asset-distribution]], [[server-registry]], [[bug-ledger]], [[workspace-doctor]].
