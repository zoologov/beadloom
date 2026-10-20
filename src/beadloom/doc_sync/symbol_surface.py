"""A code file's annotated symbol surface under one node: read, recorded, compared.

``sync_state`` used to keep only a HASH of each pair's file surface. A hash answers
whether a surface moved and cannot say which symbols did, and the empty surface of a
file that declares no symbol of its own was stored as ``''`` — the value that also
means "never recorded" — so such a file kept the node-level ``symbols_changed`` verdict
while nothing in it had changed (BDL-UX #346). This module holds the surface itself:
what a file declares under a node, the text a baseline records it as, in which an empty
surface is a value of its own, and the words that name a move between two surfaces.
"""

# beadloom:domain=doc-sync
# beadloom:feature=sync-check

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import sqlite3

#: One symbol of a surface: its name and its kind, as ``code_symbols`` holds them.
Symbol = tuple[str, str]

#: The stored value of a baseline that recorded no surface: a row written before the
#: surface was kept, or one the reindex left unrecorded while its node was in drift.
#: It is distinct from :func:`record` of an empty surface, which is a recorded fact.
NOT_RECORDED = ""

#: A recorded symbol is a name and a kind.
_SYMBOL_PARTS = 2


def annotated_symbols(
    conn: sqlite3.Connection, ref_id: str, *, file_path: str | None = None
) -> list[tuple[str, str, str]]:
    """``(file_path, symbol_name, kind)`` of every symbol annotated with *ref_id*.

    Sorted by file and name, the order the node's symbol hash is computed in — an
    order that changed would change every stored hash. With *file_path*, only that
    file's symbols.
    """
    sql = "SELECT file_path, symbol_name, kind FROM code_symbols WHERE annotations LIKE ?"
    params: tuple[str, ...] = (f'%"{ref_id}"%',)
    if file_path is not None:
        sql += " AND file_path = ?"
        params = (*params, file_path)
    rows = conn.execute(sql + " ORDER BY file_path, symbol_name", params).fetchall()
    return [(str(r[0]), str(r[1]), str(r[2])) for r in rows]


def file_surface(conn: sqlite3.Connection, ref_id: str, file_path: str) -> tuple[Symbol, ...]:
    """The symbols *file_path* declares under *ref_id*, in name order; empty for none."""
    symbols = annotated_symbols(conn, ref_id, file_path=file_path)
    return tuple(sorted((name, kind) for _, name, kind in symbols))


def record(surface: tuple[Symbol, ...]) -> str:
    """The text a baseline stores *surface* as. An empty surface records as ``[]``."""
    return json.dumps([list(symbol) for symbol in surface])


def read_recorded(stored: str) -> tuple[Symbol, ...] | None:
    """The surface a baseline recorded, or ``None`` when it recorded none.

    A value this module did not write reads as ``None`` too: a surface that cannot be
    read is not evidence that the file declared nothing.
    """
    if stored == NOT_RECORDED:
        return None
    try:
        decoded = json.loads(stored)
    except ValueError:
        return None
    if not isinstance(decoded, list):
        return None
    surface: list[Symbol] = []
    for entry in decoded:
        if not _is_symbol(entry):
            return None
        surface.append((entry[0], entry[1]))
    return tuple(surface)


def _is_symbol(entry: object) -> bool:
    """Whether *entry* is a recorded ``[name, kind]`` pair of strings."""
    return (
        isinstance(entry, list)
        and len(entry) == _SYMBOL_PARTS
        and all(isinstance(part, str) for part in entry)
    )


def describe_move(before: tuple[Symbol, ...], after: tuple[Symbol, ...]) -> str:
    """The move from *before* to *after* in words: ``added b; removed a; changed kind of k``.

    Each part names symbols by name and appears only when it has one; an empty string
    means the two surfaces are the same.
    """
    names_before = {name for name, _ in before}
    names_after = {name for name, _ in after}
    gone = set(before) - set(after)
    came = set(after) - set(before)
    parts = [
        ("added", sorted({name for name, _ in came} - names_before)),
        ("removed", sorted({name for name, _ in gone} - names_after)),
        ("changed kind of", sorted({name for name, _ in came} & names_before)),
    ]
    return "; ".join(f"{verb} {', '.join(names)}" for verb, names in parts if names)
