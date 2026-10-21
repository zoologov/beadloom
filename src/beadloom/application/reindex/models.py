# beadloom:domain=application
# beadloom:feature=reindex
"""Reindex model: result dataclass, sync snapshot, and pipeline constants.

This module owns the *data* of the reindex pipeline — the immutable shapes and
constants that the orchestrators and helpers share. It holds no I/O and no
orchestration, only the model: the :class:`ReindexResult` summary, the
:class:`_SyncPairSnapshot` two-phase sync record, the table-drop order, and the
file-extension/language tables that bound code scanning and route extraction.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import sqlite3

    from beadloom.infrastructure.git_activity import GitHistory

# Meta key recording that the index's derived ``depends_on`` edges carry their
# provenance marker, so an incremental run can refresh them without deleting a
# graph-declared edge. An index written before this marker existed reports a
# different value (or none) and is rebuilt in full once.
_IMPORT_PROVENANCE_KEY = "import_edge_provenance"
_IMPORT_PROVENANCE_VERSION = "1"

# Tables to drop on reindex (order matters for FK constraints).
_TABLES_TO_DROP = [
    "search_index",
    "test_imports",
    "test_files",
    "test_overrides",
    "sync_state",
    "code_imports",
    "rules",
    "code_symbols",
    "chunks",
    "docs",
    "declared_docs",
    "edges",
    "nodes",
    "meta",
]

# File extension -> language label for route extraction.
_EXT_TO_LANG: dict[str, str] = {
    ".py": "python",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".go": "go",
    ".java": "java",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".graphql": "graphql",
    ".gql": "graphql",
    ".proto": "protobuf",
}

# File extensions to scan for code symbols.
_CODE_EXTENSIONS = frozenset(
    {
        ".py",
        ".ts",
        ".tsx",
        ".js",
        ".jsx",
        # ES and CommonJS modules (BDL-080, closing `beadloom-zd4m`): read here,
        # where both the reindex and the change detector read the code extensions.
        ".mjs",
        ".cjs",
        ".vue",
        ".go",
        ".rs",
        ".kt",
        ".kts",
        ".java",
        ".swift",
        ".m",
        ".mm",
        ".c",
        ".h",
        ".cpp",
        ".hpp",
    }
)


@dataclass
class ReindexResult:
    """Summary of a reindex operation."""

    nodes_loaded: int = 0
    edges_loaded: int = 0
    docs_indexed: int = 0
    chunks_indexed: int = 0
    symbols_indexed: int = 0
    imports_indexed: int = 0
    rules_loaded: int = 0
    #: Test files recorded in ``test_files`` (BDL-074 C1), and how many of them are
    #: not yet laid out under a mirrored folder and so bind to no node.
    test_files_indexed: int = 0
    test_files_unplaced: int = 0
    nothing_changed: bool = False
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    #: What the graph load read differently from how a file wrote it, with nothing
    #: to fix (BDL-080 RFC D1: a kind read through its alias).
    infos: list[str] = field(default_factory=list)
    #: The history a full reindex measured activity on (BDL-078 ``beadloom-btkd.9``):
    #: ``None`` when no activity was read, as on an incremental run or outside git.
    activity_history: GitHistory | None = None


@dataclass
class _SyncPairSnapshot:
    """Preserved per-pair sync data across reindex for two-phase detection.

    ``baseline_source`` travels with the hashes because a baseline's WORTH is a
    property of where it came from: carrying the hashes while forgetting that
    they were invented by a rebuild is how a fabricated baseline launders itself
    into a trusted one (BDL-UX #175).
    """

    doc_hash_at_last_edit: str
    code_hash_at_sync: str
    baseline_source: str = ""
    #: The symbol surface of THIS pair's own code file at the baseline. Carried
    #: across a rebuild for the same reason the node hash is: a rebuild that
    #: recomputed it would record the tree it was just built from and the drift
    #: would vanish into the index (BDL-UX #182).
    file_symbols_hash: str = ""
    #: The same surface as a list (``doc_sync.symbol_surface.record``), carried with
    #: the hash so a verdict after a rebuild can still name the symbols that moved and
    #: a recorded empty surface stays recorded (BDL-UX #346).
    file_symbols: str = ""
    #: THIS pair's node-level ``symbols_hash``. The pairs of one node can hold two
    #: values, because an attestation carries the node's current hash only to the
    #: pairs it may (BDL-UX #372); a rebuild that gave every pair one of them would
    #: clear a move nobody read, or invent one.
    symbols_hash: str = ""
    #: The document hash the pair's baseline was recorded with. A pair no check has
    #: read yet carries no ``doc_hash_at_last_edit``, and the rebuild needs this one to
    #: tell an unmoved document from an edited one there (BDL-UX #373).
    doc_hash_at_sync: str = ""


def _is_missing_table_error(exc: sqlite3.OperationalError) -> bool:
    """Return True only when *exc* is SQLite's "no such table" error.

    Used to handle the first-run case (a table not yet created) without
    swallowing other operational errors (corruption, locking, etc.).
    """
    return "no such table" in str(exc).lower()
