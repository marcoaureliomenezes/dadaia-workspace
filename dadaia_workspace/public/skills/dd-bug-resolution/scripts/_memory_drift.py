#!/usr/bin/env python3
"""The memory worklist: for every memory file the names that left the code, the changed
sources and the oversized items, then the code no atom describes.

A function of the memory files and git's view of the window; `release.py memory` imports
:func:`report`, so no caller hands it a worklist.

`sources` globs are matched with `fnmatch` over repo-relative POSIX paths, where `*` and
`**` both cross `/`: a prefix glob (`features/specs/**`) is the shape the
lint requires, and a wider match here can only ADD an atom to the worklist, never hide one.
"""

from __future__ import annotations

import fnmatch
import re
from pathlib import Path
from typing import Any

import _git
from _frontmatter import parse as parse_block
from _frontmatter import split
from _platform import git_line, mkdir_line, read_text
from _refusal import Refusal as Refusal
from _specs import script

CODE = "LEDGER-MEMORY-SCHEMA"
PRODUCT = "memory/product"
INDEX = "memory/product/index.md"
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
CEILING = 500  # characters of one list item of product memory
_TICKED = re.compile(r"`([^`\n]+)`")
_NAME = re.compile(r"(?:--)?[A-Za-z_][A-Za-z0-9_./-]*")
_FIXED = re.compile(r"<!-- dadaia:fixed .*?<!-- /dadaia:fixed[^>]*-->", re.DOTALL)
_MARK = r"[ \t]*(?:[-*+]|\d+[.)]) "
_ITEM = re.compile(rf"^{_MARK}(.*(?:\n(?!{_MARK}|#|<!--)[ \t]*\S.*)*)", re.MULTILINE)


def parse(text: str) -> tuple[dict[str, Any] | None, str, str | None]:
    """``(frontmatter, body, error)`` for one atom's text.

    The block is read by the kernel grammar; the atom rules are flat keys, each a
    single-line scalar or a list of them (an empty key is ``[]``).
    """
    parts = split(text)
    if parts is None:
        return None, "", "no YAML frontmatter found"
    try:
        data = parse_block(parts[0])
    except ValueError as exc:
        return None, "", f"frontmatter {exc}"
    for key, value in data.items():
        items = [] if value is None else value if isinstance(value, list) else [value]
        if not all(not isinstance(item, dict | list) and "\n" not in str(item) for item in items):
            return (
                None,
                "",
                f"frontmatter key {key!r} is not a flat single-line value or a list of them",
            )
        data[key] = [] if value is None else value
    return data, parts[1], None


def atoms(specs: Path) -> list[Path]:
    """Every feature atom under `product/`, in path order."""
    product = specs / PRODUCT
    if not product.is_dir():
        raise Refusal(
            f"no {PRODUCT}/ under {specs} — there is no atom to read",
            mkdir_line(product),
        )
    return sorted((p for p in product.rglob("*.md") if p.name != "index.md"), key=Path.as_posix)


def feature(path: Path, specs: Path) -> dict[str, Any]:
    """The slug, repo-relative path and ``sources`` globs of the atom at *path*."""
    data, _body, error = parse(read_text(path))
    if error is not None or data is None:
        fix = script(Path(__file__).parents[2] / "dd-spec-navigator" / "scripts" / "memory.py")(
            "check"
        )
        raise Refusal(f"{path}: {error}", fix)
    return {
        "slug": str(data.get("slug", path.stem)),
        "path": path.relative_to(specs.parent).as_posix(),
        "sources": [str(item) for item in data.get("sources") or []],
    }


def entries(specs: Path) -> list[dict[str, Any]]:
    """The feature entries the atom files declare, in `atoms` order; none without a product tree."""
    if not (specs / PRODUCT).is_dir():
        return []
    return [feature(path, specs) for path in atoms(specs)]


NOT_CODE = frozenset({"specs", "specs-bkp", "tests", "test", "docs"})


def _cut(repo: Path, what: str) -> Refusal | None:
    """The one refusal naming a history cut: *repo* is a shallow clone, else None."""
    if not _git.shallow(repo):
        return None
    return Refusal(
        f"{what}: a shallow clone lacks the window's history",
        git_line(repo, "fetch", "--unshallow"),
    )


def git(repo: Path, *argv: str) -> list[str]:
    """`git *argv` from *repo*, as non-empty lines; a git that refuses is a Refusal."""
    try:
        out = _git.git(repo, *argv)
    except RuntimeError as exc:  # a bound-less caller's history precondition: a cut is named first
        raise _cut(repo, f"git {' '.join(argv)} failed in {repo}") or Refusal(
            str(exc),
            git_line(repo, *argv),
        ) from exc
    return [line for line in out.split("\n") if line]


def by_subject(repo: Path, version: str, rc: str, tail: str) -> list[str]:
    """Every commit touching `specs/releases/<version>` (every release when *version* is empty) subjected `chore(release): <rc> <tail>` (*rc* and *tail* regexes), newest first: the one reader of a window bound."""
    out = _git.git(repo, "log", "--format=%H %s", "--", f"specs/releases/{version}", check=False)
    pat = re.compile(rf"chore\(release\): {rc} {tail}\b")
    return [ln.split()[0] for ln in out.splitlines() if pat.match(ln.partition(" ")[2])]


def _root(repo: Path) -> str:
    if cut := _cut(repo, "no recorded window bound is reachable"):
        raise cut
    return git(repo, "rev-list", "--max-parents=0", "HEAD")[-1]


def reach(repo: Path, bounds: list[str]) -> str:
    """The newest of *bounds* (newest first) HEAD reaches, else the root commit: only widens."""
    return next((b for b in bounds if _git.reaches(repo, b)), None) or _root(repo)


def memory_files(specs: Path) -> dict[str, Path]:
    """Every memory file but the scoped `AGENTS.md`, in path order, by its slug: an atom's
    own, else the file's stem."""
    described = set(atoms(specs)) if (specs / PRODUCT).is_dir() else set()
    return {
        feature(path, specs)["slug"] if path in described else path.stem: path
        for path in sorted((specs / "memory").rglob("*.md"), key=Path.as_posix)
        if path.name != "AGENTS.md"
    }


def _held(repo: Path, rev: str, names: set[str]) -> set[str]:
    """Those of *names* that the code of *rev* (outside `specs/` and `docs/`) holds, in a
    text file's line or a tracked path."""
    if not names:
        return set()
    # the empty pattern prints every line of every text file in one child; it exits 1 on none
    lines = _git.git(repo, "grep", "-I", "-h", "-e", "", rev, "--", ".",
                     ":(exclude)specs", ":(exclude)docs", check=False)  # fmt: skip
    paths = git(repo, "ls-tree", "-r", "--name-only", rev)
    code = "\n".join([lines, *(p for p in paths if p.split("/", 1)[0] not in ("specs", "docs"))])
    return {name for name in names if name in code}


def _cited(text: str) -> list[tuple[int, str]]:
    """``(line, name)`` for each name of four characters or more cited between backticks."""
    return sorted(
        {
            (number, name)
            for number, line in enumerate(text.split("\n"), 1)
            for span in _TICKED.findall(line)
            for word in _NAME.findall(span)
            for name in re.split(r"[./:]", word)
            if len(name) >= 4
        }
    )


def _oversized(text: str) -> list[dict[str, int]]:
    """Each list item of the body longer than `CEILING`, continuation lines included and
    whitespace collapsed; a fixed block is skipped."""
    parts = split(text)
    body = parts[1] if parts else text
    before = text.count("\n") - body.count("\n")
    body = _FIXED.sub(lambda block: "\n" * block[0].count("\n"), body)
    return [
        {"line": before + body.count("\n", 0, item.start()) + 1, "chars": chars}
        for item in _ITEM.finditer(body)
        if (chars := len(" ".join(item[1].split()))) > CEILING
    ]


def _files(specs: Path, since: str, until: str) -> list[dict[str, Any]]:
    """Every memory file with the names that left the code in the window and, in product
    memory, its oversized items."""
    repo = specs.parent
    files = memory_files(specs)
    texts = {slug: read_text(path) for slug, path in files.items()}
    cited = {slug: _cited(text) for slug, text in texts.items()}
    names = {name for found in cited.values() for _line, name in found}
    gone = _held(repo, since, names - _held(repo, until, names))
    return [
        {
            "slug": slug,
            "path": path.relative_to(repo).as_posix(),
            "delete": [{"line": n, "name": name} for n, name in cited[slug] if name in gone],
            "thin": _oversized(texts[slug]) if path.is_relative_to(specs / PRODUCT) else [],
        }
        for slug, path in files.items()
    ]


def report(specs: Path, since: str, until: str = "HEAD") -> dict[str, Any]:
    """The worklist for the window *since*..*until* — the ONE decider every verb calls."""
    repo = specs.parent
    for bound in (since, until):  # usable = an ancestor of HEAD
        if bound == "HEAD" or _git.reaches(repo, bound):
            continue
        if cut := _cut(repo, f"{bound} is out of reach"):  # a cut is checked first
            raise cut
        if not _git.git(
            repo, "rev-parse", "--verify", "--quiet", f"{bound}^{{commit}}", check=False
        ).strip():
            raise Refusal(f"{bound} is not in this clone", git_line(repo, "fetch", "origin", bound))
        raise Refusal(f"{bound} is not an ancestor of HEAD — a clone of this branch lacks it (a rebase rewrote it)",
                      script(Path(__file__).parents[2] / "dd-spec-navigator" / "scripts" / "memory.py")(
                          "drift", "--since", _root(repo), specs=specs))  # fmt: skip
    features = entries(specs)
    changed = git(repo, "diff", "--name-only", f"{since}..{until}")
    listed = worklist(features, changed, git(repo, "ls-files"))
    return {"since": since, **listed, "files": _files(specs, since, until)}


def pending(report: dict[str, Any]) -> bool:
    """Whether the worklist holds a line that asks for a change; `READ` alone does not."""
    return bool(
        report["atoms"]
        or report["uncovered"]
        or any(f["delete"] or f["thin"] for f in report["files"])
    )


def _units(tracked: list[str]) -> dict[str, list[str]]:
    """Every directory directly holding a tracked file, any language, mapped to every file
    beneath it; a root-level file belongs to no unit.

    Derived from the audited repo alone: `specs/`, `specs-bkp/`, `tests/`, `docs/` and dot-dirs hold no
    unit, so a parent directory is covered as soon as any child is.
    """
    units = {
        path.rpartition("/")[0]
        for path in tracked
        if "/" in path
        and not (top := path.split("/", 1)[0]).startswith(".")
        and top not in NOT_CODE
    }
    return {u: [p for p in tracked if p == u or p.startswith(f"{u}/")] for u in units}


def _matches(sources: list[str], paths: list[str]) -> list[str]:
    return sorted({p for p in paths for glob in sources if fnmatch.fnmatch(p, glob)})


def worklist(
    features: list[dict[str, Any]], changed: list[str], tracked: list[str]
) -> dict[str, Any]:
    """The two lists: atoms whose sources matched a changed path, and uncovered units.

    An atom with no `sources` covers nothing — it matches no change and leaves every unit
    it might have described in the uncovered list, which is exactly the drift to report.
    """
    atoms = [
        {"slug": f["slug"], "path": f["path"], "matched": matched}
        for f in features
        if (matched := _matches(f["sources"], changed))
    ]
    covered = {
        unit
        for unit, inside in _units(tracked).items()
        for f in features
        if _matches(f["sources"], inside)
    }
    uncovered = sorted(set(_units(tracked)) - covered)
    return {"atoms": atoms, "uncovered": uncovered}


def render(report: dict[str, Any]) -> str:
    """The human rendering: each memory file's lines in the order they are worked, then the
    uncovered units."""
    since = report["since"]
    changed = {a["path"]: a["matched"] for a in report["atoms"]}
    lines = [f"[drift] since {since}"]
    for f in report["files"]:
        todo = [f"DELETE :{d['line']} {d['name']} left the code since {since}" for d in f["delete"]]
        if matched := changed.get(f["path"]):
            todo.append(f"UPDATE {len(matched)} source files changed: {', '.join(matched)}")
        todo += [f"THIN :{t['line']} {t['chars']} chars (ceiling {CEILING})" for t in f["thin"]]
        lines += [f"  {f['slug']} {f['path']}", *(f"    {line}" for line in todo or ["READ"])]
    if report["uncovered"]:
        lines += ["  uncovered", *(f"    ADD {unit}" for unit in report["uncovered"])]
    return "\n".join(lines)
