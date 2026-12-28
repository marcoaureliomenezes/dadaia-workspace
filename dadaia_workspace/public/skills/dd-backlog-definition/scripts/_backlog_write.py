#!/usr/bin/env python3
"""The birth of one ``active[]`` entry."""

from __future__ import annotations

import re
from typing import Any

import _clock
from _backlog_schema import IDEA
from _backlog_store import Items
from _ledger import load_schema
from _refusal import Refusal
from _specs import choice

_SCHEMA = load_schema("backlog-v1")
_SLUG = _SCHEMA["$defs"]["slug"]["pattern"]


def new_entry(active: Items, slug: str, values: dict[str, Any]) -> Items:
    """*active* plus one new entry born at the ``IDEA`` status; refuses an invalid or
    already live *slug*."""
    if not re.fullmatch(_SLUG, slug):
        raise choice(Refusal(f"invalid slug {slug!r}: must match {_SLUG} (lowercase "
                     "letters and digits, starting with a letter, single hyphens)"),
                     "with a valid slug in its place", slug)  # fmt: skip
    if any(item.get("id") == slug for item in active):
        raise choice(Refusal(f"backlog slug {slug!r} is already a live active[] entry — an item is "
                     "retained forever, so a second entry under this id would be a second "
                     "identity for it"), "with a slug no entry holds in its place",
                     slug)  # fmt: skip
    entry: dict[str, Any] = {
        "id": slug,
        "title": values.get("title") or slug,
        "opened": _clock.today(),
        "status": IDEA,
        "description": values.get("description") or "(one-line description of the need)",
        "provenance": values.get("provenance") or "operator request",
    }
    return [*active, entry]
