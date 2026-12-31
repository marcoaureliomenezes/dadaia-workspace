"""The package's door to the one atomic writer, ``dd-bug-resolution/scripts/_atomic.py``."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path, PurePath
from typing import TYPE_CHECKING, Protocol

from dadaia_workspace.core.skill_owner import load_owner

__all__ = [
    "SymlinkRefusedError",
    "atomic_write",
    "linked_dirs",
    "materialize_line",
    "refuse_linked_dirs",
    "refuse_symlink",
]


class _Writer(Protocol):
    def __call__(
        self,
        path: Path,
        content: str | bytes | None,
        *,
        preserve_mode: bool = ...,
        newline: str | None = ...,
        ensure_parent: bool = ...,
    ) -> None: ...


_owner = load_owner("dd-bug-resolution", "_atomic")
atomic_write: _Writer = _owner.atomic_write
refuse_symlink: Callable[[Path], None] = _owner.refuse_symlink
linked_dirs: Callable[[Path], list[Path]] = _owner.linked_dirs
refuse_linked_dirs: Callable[[Path], None] = _owner.refuse_linked_dirs
materialize_line: Callable[[PurePath], str] = _owner.materialize_line
if TYPE_CHECKING:

    class SymlinkRefusedError(OSError):
        path: Path
else:
    SymlinkRefusedError = _owner.SymlinkRefusedError
