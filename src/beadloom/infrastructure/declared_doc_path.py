# beadloom:domain=infrastructure
# beadloom:component=doc-roots
"""Where a graph node's ``docs:`` entry resolves, and the refusal of one outside ``docs_dir``.

The owner's ruling of 2026-10-25 (BDL-UX #449): a document a node declares lives inside the
docs directory, ``docs_dir`` in ``.beadloom/config.yml`` (default ``docs/``), and an entry that
resolves outside it is refused by name — the entry and its node — never dropped. Before the
ruling ``../NOTES.md`` was read as ``docs/../NOTES.md``, matched no indexed document and left
no row, no warning and no error, while ``doctor`` said the node had no document linked.

An entry has two readings, and the contract is the one ``read_declared_docs`` always applied:

* an entry that begins with the docs directory is **project-relative**
  (``docs/domains/x/README.md``);
* any other entry is **docs-relative** (``domains/x/README.md``; ``README.md`` is
  ``docs/README.md``, not the project's root ``README.md``).

The reading is then normalised lexically — ``.`` dropped, ``..`` applied, no symlink
followed, so a document inside the docs directory that is a link elsewhere is still inside it
— and judged: inside the docs directory it is the docs-relative path the index keys documents
by; outside it the entry is refused. An absolute entry and a ``./`` prefix take the same rule.

This module is the rule and its words. The reindex applies the rule and records each refusal
in the ``refused_docs`` table; ``doctor`` and ``lint`` read the recorded refusals and print
:meth:`RefusedDoc.sentence`, so the three cannot word one refusal three ways. ``sync-check``
names each recorded refusal by :attr:`RefusedDoc.reason`, the words :meth:`RefusedDoc.bracket`
puts in brackets (BDL-UX #455).
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

from beadloom.infrastructure.db import is_missing_table_error

#: The reason a ``doctor`` row and a ``lint`` finding give in brackets after a refused entry.
OUTSIDE_WORD = "refused: outside"


@dataclass(frozen=True)
class RefusedDoc:
    """One ``docs:`` entry that resolves outside the docs directory, as the graph wrote it."""

    ref_id: str
    #: The entry exactly as the node declares it, so the reader finds the line to change.
    entry: str
    #: The docs directory the entry was judged against, project-relative where it can be.
    docs_dir: str
    #: The graph file that declares the node, project-relative.
    graph_file: str

    @property
    def finding(self) -> str:
        """What is wrong, naming the node and the entry."""
        return (
            f"Node '{self.ref_id}' declares docs: {self.entry}, which resolves outside "
            f"{self.docs_dir}/ (docs_dir)"
        )

    @property
    def remedy(self) -> str:
        """What to do about it."""
        return f"move the document under {self.docs_dir}/ and declare it there"

    def sentence(self) -> str:
        """The one sentence ``reindex``, ``doctor`` and ``lint`` print for this refusal."""
        return f"{self.finding}; refused: {self.remedy}."

    @property
    def reason(self) -> str:
        """The refusal in a few words, naming the docs directory: ``refused: outside docs/``."""
        return f"{OUTSIDE_WORD} {self.docs_dir}/"

    def bracket(self) -> str:
        """The entry with its refusal in brackets, for a list of a node's declarations."""
        return f"{self.entry} ({self.reason})"


def docs_relative(entry: str, project_root: Path, docs_dir: Path) -> str | None:
    """The docs-relative path *entry* names, or ``None`` when it resolves outside *docs_dir*."""
    docs = docs_dir.absolute()
    project_reading = project_root.absolute() / entry
    reading = project_reading if project_reading.is_relative_to(docs) else docs / entry
    inside = _lexical(docs)
    resolved = _lexical(reading)
    if not resolved.is_relative_to(inside):
        return None
    return resolved.relative_to(inside).as_posix()


def display_docs_dir(project_root: Path, docs_dir: Path) -> str:
    """The docs directory as a sentence names it: project-relative where it can be."""
    docs = _lexical(docs_dir.absolute())
    root = _lexical(project_root.absolute())
    if docs.is_relative_to(root):
        return docs.relative_to(root).as_posix()
    return docs.as_posix()


def _lexical(path: Path) -> Path:
    """*path* (absolute) with ``..`` applied to the parts before it, reading no file."""
    parts: list[str] = []
    for part in path.parts[1:]:
        if part == "..":
            if parts:
                parts.pop()
        else:
            parts.append(part)
    return Path(path.anchor, *parts)


def store_refused_docs(conn: sqlite3.Connection, refused: list[RefusedDoc]) -> None:
    """Replace the recorded refusals with *refused*, the reindex's reading of the graph."""
    conn.execute("DELETE FROM refused_docs")
    conn.executemany(
        "INSERT OR REPLACE INTO refused_docs (ref_id, entry, docs_dir, graph_file) "
        "VALUES (?, ?, ?, ?)",
        [(r.ref_id, r.entry, r.docs_dir, r.graph_file) for r in refused],
    )
    conn.commit()


def read_refused_docs(conn: sqlite3.Connection) -> list[RefusedDoc]:
    """The refusals the last reindex recorded, by node then entry.

    An index written before the table existed records none, which is what it holds; every
    other database error is the caller's to name.
    """
    try:
        rows = conn.execute(
            "SELECT ref_id, entry, docs_dir, graph_file FROM refused_docs ORDER BY ref_id, entry"
        ).fetchall()
    except sqlite3.OperationalError as exc:
        if is_missing_table_error(exc):
            return []
        raise
    return [RefusedDoc(str(r[0]), str(r[1]), str(r[2]), str(r[3])) for r in rows]
