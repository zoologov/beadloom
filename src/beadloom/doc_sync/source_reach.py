"""What the untracked-file check reads: the files the index would read under each source.

BDL-UX #375, the owner's ruling of 2026-10-21. The check judges a node whose ``source:`` is a
directory and which has a document, and it reads every file the index would read under that
directory: every extension the index reads, at any depth, from the walk that fills
``file_index``. It listed the ``*.py`` directly in the directory before, so a file of another
language, or one a folder deeper, waited for a reindex to be seen. Which of those files are
the node's own, and which are tests, the check decides afterwards; this module says what was
read, and the population the check states is computed here from the same reads.
"""

# beadloom:domain=doc-sync
# beadloom:feature=sync-check

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.infrastructure.repository import covering_prefix
from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS, scan_code_files

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Mapping, Sequence
    from pathlib import Path


def _extensions_and_depth(extensions: int) -> str:
    return f"{extensions} extension(s), depth unlimited"


@dataclass(frozen=True)
class SourceRead:
    """One node the check judges, and every file the index would read under its source."""

    ref_id: str
    source: str
    doc_path: str
    files: tuple[str, ...]

    def sentence(self) -> str:
        """What was read for this node, as its rows' details state it."""
        return (
            f"read {len(self.files)} file(s) under {self.source}, "
            f"{_extensions_and_depth(len(CODE_EXTENSIONS))}"
        )


@dataclass(frozen=True)
class UntrackedReach:
    """The population the untracked-file check read over a whole run.

    *files* counts each file once, though a file under a nested source is read for both
    nodes; *sources* the directory sources judged; *extensions* the extensions read.
    """

    files: int
    sources: int
    extensions: int

    @classmethod
    def of(cls, reads: Sequence[SourceRead]) -> UntrackedReach:
        """The reach of *reads*."""
        distinct = {path for read in reads for path in read.files}
        return cls(len(distinct), len(reads), len(CODE_EXTENSIONS))

    def sentence(self) -> str:
        """The reach in words: ``N file(s) under M source(s), K extension(s), depth unlimited``."""
        return (
            f"{self.files} file(s) under {self.sources} source(s), "
            f"{_extensions_and_depth(self.extensions)}"
        )

    def payload(self) -> dict[str, int | str]:
        """The reach as the ``--json`` summary carries it."""
        return {
            "files": self.files,
            "sources": self.sources,
            "extensions": self.extensions,
            "depth": "unlimited",
        }


def read_sources(
    conn: sqlite3.Connection, project_root: Path, doc_paths: Mapping[str, str]
) -> list[SourceRead]:
    """Every node with a directory source on disk and a document, with the files read under it.

    *doc_paths* is each node's document, as the check resolves it. A node whose source is
    not a directory on disk, or which has no document, is not judged and reads nothing.
    """
    code_files = scan_code_files(project_root)
    reads: list[SourceRead] = []
    for row in conn.execute(
        "SELECT ref_id, source FROM nodes WHERE source IS NOT NULL AND source LIKE '%/'"
    ):
        ref_id, source = str(row["ref_id"]), str(row["source"])
        doc_path = doc_paths.get(ref_id)
        if doc_path is None or not (project_root / source).is_dir():
            continue
        prefix = covering_prefix(source)
        files = tuple(path for path in code_files if path.startswith(prefix))
        reads.append(SourceRead(ref_id, source, doc_path, files))
    return reads
