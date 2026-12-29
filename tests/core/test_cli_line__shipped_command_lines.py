"""Every command line the shipped law and docs state spells the live CLI or a ledger script's own
parser, and no shipped text names a retired release verb or toolchain."""

from __future__ import annotations

import argparse
import contextlib
import functools
import io
import re
import shlex
from collections.abc import Callable
from pathlib import Path
from typing import Any
from unittest import mock

from dadaia_workspace.core.fixed_sections import authored_text
from dadaia_workspace.core.skill_owner import load_owner
from tests.helpers.oslib import read_text, run

_REPO_ROOT = Path(__file__).resolve().parents[2]
_PUBLIC_SKILLS = _REPO_ROOT / "dadaia_workspace" / "public" / "skills"


@functools.cache
def _cli_root() -> Any:
    import typer.main

    from dadaia_workspace.cli.main import app

    return typer.main.get_command(app)


def _cli_command(tokens: list[str]) -> Any:
    """The leaf of the live Typer tree *tokens* walk to (options stop the walk), else None."""
    cmd = _cli_root()
    for token in tokens:
        if token.startswith("-") or not getattr(cmd, "commands", None):
            break
        if token not in cmd.commands:
            return None
        cmd = cmd.commands[token]
    return (
        None
        if tokens and getattr(cmd, "commands", None) and not cmd.invoke_without_command
        else cmd
    )


#: A command line spelling the CLI — a code span or a fenced line naming it.
_CODE_SPAN = re.compile(r"`([^`\n]+)`")

_CLI_WORDS = re.compile(r"(?:^|(?<=[\s(]))(\S*(?<![\w-])dadaia)(?![\w.-])((?: [^\s|;&`]+)*)")


def _bad_command(text: str) -> bool:
    """A bare `dadaia <verb>`, `$DADAIA_BIN`, or a venv CLI line whose verb or flag the
    live command tree lacks."""
    if "$DADAIA_BIN" in text:
        return True
    for match in _CLI_WORDS.finditer(text):
        head, words = match.group(1), match.group(2).split()
        if head == "dadaia" and words and words[0] in _cli_root().commands:
            return True
        if head.endswith(".venv/bin/dadaia"):
            cmd = _cli_command(words)
            flags = {w.split("=")[0] for w in words if w.startswith("--")} - {"--help"}
            if cmd is None or flags - {o for p in cmd.params for o in p.opts}:
                return True
    return False


#: Dead law words: retired release verbs and retired release-candidate shapes.
_DEAD_RELEASE_VOCABULARY = re.compile(r"rc-archive|release\.py (fold|archive)|rc-N|resolve` carrying")  # fmt: skip

#: `memory.py check` decides only the catalog; LINT-1 owns the atoms.
_NON_AUTHORITY_DONE = re.compile(r"memory\.py check`? exit 0")

#: The skill owning each ledger script a law states.
_LEDGER_SKILL = {
    "backlog": "dd-backlog-definition", "audit": "dd-audit-project", "bugs": "dd-bug-resolution",
    "release": "dd-release-implementation", "memory": "dd-spec-navigator", "verdict": "dd-handoff-emitter",
}  # fmt: skip

#: A ledger script named by path, by short name or by scaffold variable, with what follows it.
_LEDGER_NAME = re.compile(
    r"scripts/(?P<path>backlog|audit|bugs|release|memory|verdict)\.py"
    r"|(?<![/\w])(?P<short>backlog|audit|bugs|release|memory)\.py"
    r"|\b(?P<var>RELEASE|BACKLOG|MEMORY)_PY"
)


class _Parsed(Exception):
    """Raised by the spy once a script's parser has accepted its argv."""


def _stated_ledger_command(span: str) -> tuple[str, str] | None:
    """`(script, words after it)` when *span* states a ledger command: a verb after a path or a
    scaffold variable, or after a short name with arguments (a bare `release.py phase` names a
    verb); `--help` states none."""
    name = _LEDGER_NAME.search(span)
    if name is None:
        return None
    script = name["path"] or name["short"] or name["var"].lower()
    rest = span[name.end() :]
    words = rest.split()
    if not words or "--help" in words or not (words[0].isalpha() or words[0].startswith("-")):
        return None
    if script == "verdict" and words[0] != "stats":
        return None
    if name["short"] and not words[0].isalpha():
        return None
    if name["short"] and not (len(words) > 1 and (not words[1].startswith("-") or "<" in span)):
        return None
    return script, rest


def _shape_only(parser: argparse.ArgumentParser) -> None:
    """Strip every value check (choices, types) below *parser*: the stated words are judged on
    their shape — verbs, flags, positionals — with placeholders standing for values."""
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            for sub in action.choices.values():
                _shape_only(sub)
        else:
            action.choices = action.type = None


def _parsed_specs(script: str, rest: str) -> bool:
    """Whether the script's own parser takes the stated words and the command names its specs
    tree. A placeholder stands for a value; `…` after a flag is its value, elsewhere it is dropped."""
    words = shlex.split(re.sub(r"<[^>]*>", "x", rest).replace("[", "").replace("]", ""))
    argv = [
        "x" if w in ("…", "...") and before.startswith("-") else w
        for before, w in zip(["", *words], words, strict=False)
        if w not in ("…", "...") or before.startswith("-")
    ]
    parse = argparse.ArgumentParser.parse_args

    def spy(self: argparse.ArgumentParser, *a: object, **k: object) -> None:
        _shape_only(self)
        raise _Parsed(parse(self, *a, **k))

    owner = load_owner(_LEDGER_SKILL[script], script)
    with (
        mock.patch.object(argparse.ArgumentParser, "parse_args", spy),
        contextlib.redirect_stderr(io.StringIO()),
    ):
        try:
            owner.main(argv)
        except _Parsed as parsed:
            return getattr(parsed.args[0], "specs", True) is not None
        except SystemExit:
            return False
    return False


def _ledger_lines(text: str) -> list[int]:
    """Lines of the stated ledger commands their own parser refuses or that name no specs tree: a
    fenced line (indented or not), or a code span of a paragraph (a span may wrap)."""
    hits: list[int] = []
    para: list[tuple[int, str]] = []
    cont: list[str] = []
    first = 0
    fenced = False

    def bare(span: str) -> bool:
        stated = _stated_ledger_command(" ".join(span.split()))
        return stated is not None and not _parsed_specs(*stated)

    def flush() -> None:
        body = "\n".join(line for _, line in para)
        hits.extend(
            para[0][0] + body.count("\n", 0, m.start())
            for m in re.finditer(r"`([^`]+)`", body)
            if bare(m.group(1))
        )
        para.clear()

    for number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            flush()
            fenced = not fenced
        elif fenced:
            if cont:
                cont.append(line)
            else:
                cont, first = [line], number
            if not line.rstrip().endswith("\\"):
                hits += [first] * bare(" ".join(c.rstrip(" \\") for c in cont))
                cont = []
        elif line.strip():
            para.append((number, line))
        else:
            flush()
    flush()
    return sorted(set(hits))


def _text_rows(rel: str) -> list[Callable[[str], object]]:
    """The scans a tracked text file's lines take, by where it ships: the law (the shipped
    surface, product memory, the glossary) names no retired verb; what ships names no
    `memory.py check` done criterion; consumer guidance no library toolchain;
    `public/**/*.md` command lines spell the live CLI."""
    rows: list[Callable[[str], object]] = []
    if rel.startswith(("dadaia_workspace/public/", "specs/memory/")) or rel == "CONTEXT.md":
        rows.append(_DEAD_RELEASE_VOCABULARY.search)
    if not rel.startswith("specs/"):
        rows.append(_NON_AUTHORITY_DONE.search)
    if rel == "docs/getting-started.md":
        rows.append(re.compile("release-please").search)
    if rel.startswith("dadaia_workspace/public/") and rel.endswith(".md"):
        rows.append(lambda line: any(_bad_command(span) for span in _CODE_SPAN.findall(line)))
    return rows


def _text_sites(texts: dict[str, str]) -> list[str]:
    """`file:line` of each line a row of :func:`_text_rows` bites; a fenced line is a
    command line whole; every text is read as its operator wrote it (a generated section
    is the doctor's to judge)."""
    sites: list[str] = []
    for rel, text in texts.items():
        rows, fenced = _text_rows(rel), False
        for number, line in enumerate(authored_text(text).splitlines(), start=1):
            fenced ^= line.startswith("```")
            whole = fenced and rel.startswith("dadaia_workspace/public/") and _bad_command(line)
            if whole or any(row(line) for row in rows):
                sites.append(f"{rel}:{number}")
        if rel.startswith(("dadaia_workspace/public/", "docs/")) and rel.endswith(".md"):
            sites += [f"{rel}:{n}" for n in _ledger_lines(authored_text(text))]
    return sites


def test_the_shipped_text_states_only_live_commands() -> None:
    listed = run(["git", "ls-files", "-z", "--", "dadaia_workspace/public", "specs/memory",
                  "CONTEXT.md", "docs"], cwd=_REPO_ROOT, check=True).stdout.split("\0")  # fmt: skip
    texts = {rel: read_text(_REPO_ROOT / rel) for rel in listed
             if rel and "_archive" not in rel
             and (rel.startswith("dadaia_workspace/public/") or rel.endswith(".md"))}  # fmt: skip
    assert _text_sites(texts) == []


def test_the_scans_bite() -> None:
    """The control: each scan above, fed a planted offender, names it, and a clean sibling passes."""
    shipped = (
        "made by `dadaia public install`\n"
        "`.dadaia/.venv/bin/dadaia nosuchverb`\n"
        "`.dadaia/.venv/bin/dadaia doctor --nosuchflag`\n"
        "`.dadaia/.venv/bin/dadaia doctor --context x` and a bare `dadaia`\n"
        "the `rc-archive` verb\n"
    )
    ledger = (
        "`python3 .agents/skills/dd-backlog-definition/scripts/backlog.py check`\n"
        "`python3 .agents/skills/dd-backlog-definition/scripts/backlog.py check --specs <specs-dir>`\n"
        "`python3 .agents/skills/dd-bug-resolution/scripts/bugs.py append --help`\n"
        "`python3 .agents/skills/dd-cli-library/scripts/registry.py list`\n"
        "a wrapped `python3 .agents/skills/dd-backlog-definition/scripts/backlog.py\nexit <slug>`\n"
        "short `audit.py close <dir>`, variable `RELEASE_PY new --specs <specs-dir>`, clean"
        " `RELEASE_PY new <id> --specs <specs-dir>` and a mention of `release.py phase`\n"
        "flag before the verb `RELEASE_PY --specs <specs-dir> check`\n"
        "   ```bash\n"
        "   python3 .agents/skills/dd-audit-project/scripts/audit.py close <dir> \\\n"
        "     --sha <window-end> --specs <specs-dir>\n"
        "   ```\n"
        "   ```bash\n"
        "   python3 .agents/skills/dd-audit-project/scripts/audit.py close <dir> \\\n"
        "     --sha <window-end>\n"
        "   ```\n"
    )
    assert _text_sites({"dadaia_workspace/public/l.md": ledger}) == [
        f"dadaia_workspace/public/l.md:{n}" for n in (1, 5, 7, 8, 14)
    ]
    assert _text_sites({"docs/d.md": ledger.splitlines()[0] + "\n"}) == ["docs/d.md:1"]
    assert _text_sites({"dadaia_workspace/public/x.md": shipped}) == [
        f"dadaia_workspace/public/x.md:{n}" for n in (1, 2, 3, 5)
    ]
    assert _text_sites({"docs/getting-started.md": "release-please\n"}) == [
        "docs/getting-started.md:1"
    ]
    generated = "<!-- dadaia:fixed adr-list -->\n- 0021 — the `rc-N` shape retires\n<!-- /dadaia:fixed adr-list -->\n"
    assert _text_sites({"specs/memory/ARCHITECTURE.md": f"# A\n{generated}the `rc-N` shape\n"}) == [
        "specs/memory/ARCHITECTURE.md:5"
    ]
    assert _text_sites({"dadaia_workspace/public/x.md": generated}) == []
