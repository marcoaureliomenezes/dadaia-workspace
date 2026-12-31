#!/usr/bin/env python3
"""The one atomic writer: symlink refusal, uuid temp sibling, mode, swap retry. Stdlib only."""

from __future__ import annotations

import contextlib
import os
import shutil
import sys
import uuid
from pathlib import Path, PurePath

from _platform import command, is_link, replace, write_text

__all__ = [
    "SymlinkRefusedError",
    "atomic_write",
    "linked_dirs",
    "materialize_line",
    "refuse_linked_dirs",
    "refuse_symlink",
]


class SymlinkRefusedError(OSError):
    """*path* is a symlink: the writer never replaces an operator's link nor writes its
    target (CWE-59). The verb that reports it adds the fix line."""

    def __init__(self, path: Path) -> None:
        super().__init__(f"{path} is a symlink; refusing to write it")
        self.path = path


def refuse_symlink(path: Path) -> None:
    """The writer's one symlink rule, for a caller that swaps content in by another act."""
    if is_link(path):
        raise SymlinkRefusedError(path)


def linked_dirs(root: Path) -> list[Path]:
    """Every link below *root* that leads to no file: a directory, a dangling link, a loop.
    No link or junction is followed and *root* itself is not judged."""
    found: list[Path] = []
    for folder, dirs, files in os.walk(root):
        links = [path for name in (*dirs, *files) if is_link(path := Path(folder, name))]
        dirs[:] = [name for name in dirs if Path(folder, name) not in links]
        found += [path for path in links if not path.is_file()]
    return sorted(found)


def refuse_linked_dirs(root: Path) -> None:
    """Raise ``SymlinkRefusedError`` for the first of *root*'s :func:`linked_dirs`."""
    if found := linked_dirs(root):
        raise SymlinkRefusedError(found[0])


def materialize_line(link: PurePath) -> str:
    """The one act that clears a refused *link*, the same interpreter line on every OS: a copy
    of its target, file or directory, in its place; its removal alone when no copy can be made
    (a dangling link, a loop, a target holding the link). ``os.remove`` never drops a target."""
    target = os.path.realpath(link)
    holds_link = Path(os.path.realpath(os.path.dirname(link))).is_relative_to(target)
    if holds_link or not os.path.exists(link):
        return command(sys.executable, "-c", "import os, sys; os.remove(sys.argv[1])", str(link))
    code = (
        "import os, shutil, sys; link, src = sys.argv[1:]; os.remove(link); "
        "(shutil.copytree if os.path.isdir(src) else shutil.copyfile)(src, link)"
    )
    return command(sys.executable, "-c", code, str(link), target)


def atomic_write(
    path: Path,
    content: str | bytes | None,
    *,
    preserve_mode: bool = False,
    newline: str | None = "",
    ensure_parent: bool = False,
) -> None:
    """Restore *path* to *content*: write atomically, or unlink for ``None``.

    *newline* is ``Path.write_text``'s (``""`` keeps LF on every platform; ignored for bytes).
    *preserve_mode* copies the old mode onto the temp sibling; *ensure_parent* makes the parent.
    The temp sibling never survives a failure; the swap is the boundary's ``replace``.
    """
    refuse_symlink(path)
    if content is None:
        path.unlink(missing_ok=True)
        return
    if ensure_parent:
        path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{path.name}.{uuid.uuid4().hex}.tmp"
    try:
        if isinstance(content, bytes):
            tmp.write_bytes(content)
        else:
            write_text(tmp, content, newline=newline)
        if preserve_mode and path.exists():
            with contextlib.suppress(OSError):
                shutil.copymode(path, tmp)
        replace(tmp, path)
    finally:
        with contextlib.suppress(OSError):
            tmp.unlink(missing_ok=True)
