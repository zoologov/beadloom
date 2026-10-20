"""Which node owns a file: its annotation's claim over the source that encloses it.

# beadloom:domain=infrastructure
# beadloom:component=file-owner

One responsibility: **the one owner of a file**, where its annotations and the graph's
``source:`` declarations name different nodes (BDL-UX #342, ``beadloom-kela``). Before this
rule the annotation decided a module's document pair and the enclosing ``source:``
directory decided its edges: ``# beadloom:component=fh-auth`` on a module inside
``file-history``'s source paired with both nodes' documents, and the import edge to it
landed on ``file-history``. The pairing, the import edges and ``doctor`` now read one rule:

- A file's annotation is every node any of its symbols is annotated to
  (:func:`file_annotation`), the set the document pairing has always read.
- The annotation **agrees** with the directory when it names a node whose source holds the
  file — the file's owner, or a container of it, as ``domain=graph`` beside
  ``feature=import-resolver`` does, and as a command module annotated to the CLI and,
  per command, to the domains it calls does. Nothing is claimed, and the source decides.
- Otherwise each node it names whose source does not hold the file **claims** it. One
  claimant owns the file. Two or more decide nothing, so the source keeps it, and
  ``doctor`` names the file either way.

A name that is no node claims nothing, so a typo cannot take a file from its directory.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.infrastructure.repository import (
    get_owning_ref_id,
    most_specific_owner,
    source_covers,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Collection, Iterable, Mapping


@dataclass(frozen=True)
class FileClaim:
    """A file whose annotation names nodes the source that holds it does not.

    *source_owner* is the node the most specific source makes the owner, or ``None`` when
    no source holds the file; *claimants* the nodes the annotation names, sorted.
    """

    path: str
    source_owner: str | None
    claimants: tuple[str, ...]

    @property
    def decided(self) -> bool:
        """Whether one claimant decides the owner; two or more decide nothing."""
        return len(self.claimants) == 1

    @property
    def owner(self) -> str | None:
        """The one node the file belongs to, for its pairs and its edges alike."""
        return self.claimants[0] if self.decided else self.source_owner


def file_annotation(symbols: Iterable[Mapping[str, object]]) -> frozenset[str]:
    """The node names any symbol's *annotations* carries: what the file is annotated to.

    The union, not the names every symbol shares. A symbol-level annotation overrides the
    module-level one under the same key, so the shared names of
    ``services/commands/docsync.py`` — ``component=cli-commands`` at the top,
    ``component=active-table`` above some commands — were ``doc-sync`` alone, and the CLI
    module read as claimed by the domain it calls.
    """
    return frozenset(
        value
        for annotations in symbols
        for value in annotations.values()
        if isinstance(value, str)
    )


def claim_of(path: str, named: Collection[str], sources: Mapping[str, str]) -> FileClaim | None:
    """The claim the annotation naming *named* makes on *path*, or ``None`` for no claim.

    *sources* maps every node to its source, ``''`` for a node that declares none. Pure, so
    the bulk reader and the per-file lookup cannot answer differently.
    """
    known = [name for name in named if name in sources]
    if any(source_covers(sources[name], path) for name in known if sources[name]):
        return None
    if not known:
        return None
    declared = ((ref_id, source) for ref_id, source in sources.items() if source)
    return FileClaim(path, most_specific_owner(declared, path), tuple(sorted(known)))


def _node_sources(conn: sqlite3.Connection) -> dict[str, str]:
    """Every node and its source, ``''`` for none, in the order the index returns them."""
    return {
        str(ref_id): str(source or "")
        for ref_id, source in conn.execute("SELECT ref_id, source FROM nodes").fetchall()
    }


def _annotations(raw: object) -> dict[str, object]:
    """One symbol's stored annotations; a row that is no JSON object annotates nothing."""
    try:
        parsed = json.loads(str(raw or "{}"))
    except json.JSONDecodeError:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def read_file_claims(conn: sqlite3.Connection) -> dict[str, FileClaim]:
    """Every file of the index an annotation claims, by path, in one pass."""
    by_file: dict[str, list[dict[str, object]]] = {}
    for file_path, raw in conn.execute("SELECT file_path, annotations FROM code_symbols"):
        by_file.setdefault(str(file_path), []).append(_annotations(raw))
    sources = _node_sources(conn)
    claims: dict[str, FileClaim] = {}
    for path, symbols in sorted(by_file.items()):
        claim = claim_of(path, file_annotation(symbols), sources)
        if claim is not None:
            claims[path] = claim
    return claims


def decided_owners(conn: sqlite3.Connection) -> dict[str, str | None]:
    """The files one claimant owns, by path: the files the source no longer decides."""
    return {path: claim.owner for path, claim in read_file_claims(conn).items() if claim.decided}


def get_file_owner(conn: sqlite3.Connection, file_path: str) -> str | None:
    """The node that owns *file_path*: its annotation's one claimant, else its source's."""
    rows = conn.execute(
        "SELECT annotations FROM code_symbols WHERE file_path = ?", (file_path,)
    ).fetchall()
    named = file_annotation(_annotations(row[0]) for row in rows)
    claim = claim_of(file_path, named, _node_sources(conn)) if named else None
    return claim.owner if claim is not None else get_owning_ref_id(conn, file_path)
