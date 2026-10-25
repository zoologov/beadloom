"""SQLite database layer: connection management, schema, meta helpers."""

# beadloom:domain=infrastructure
# beadloom:component=db

from __future__ import annotations

import sqlite3
from contextlib import closing, contextmanager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

# Schema version — increment on breaking changes
# v4 (BDL-038 G7): the ``lifecycle`` CHECK on nodes/edges/foreign_edges now
# admits ``external`` (a present-but-not-ours node, e.g. a native bridge), so its
# dependents resolve to EXTERNAL instead of being reported as DRIFT at the hub.
SCHEMA_VERSION = "4"

# The set of lifecycle values the DB accepts (BDL-037 + BDL-038 ``external``).
# Single source of truth for every lifecycle CHECK clause below — keep in sync
# with ``graph.loader.VALID_LIFECYCLES``.
_LIFECYCLE_CHECK = "CHECK(lifecycle IN ('active','planned','deprecated','dead','external'))"

# Reference doc surface-drift state (BDL-057 Layer 2). Single source of truth for
# the DDL — reused by both fresh-schema creation (``_SCHEMA_SQL``) and the
# migration guard (``_ensure_reference_state_table``) so an old DB upgrades.
# Parallel to ``sync_state`` but for *reference / overview* docs that opt in with
# an in-doc ``<!-- beadloom:watches=cli,graph,flow.yml -->`` annotation.
# ``aggregate_hash`` is a coarse identity-set hash over the watched surfaces; a
# mismatch on ``sync-check`` yields ``status='surface_drift'`` (a WARNING, never
# a hard failure). Kept separate so the symbol-pair logic + reason-masking
# invariant in ``sync_state`` stay untouched.
_REFERENCE_STATE_SQL = """\
CREATE TABLE IF NOT EXISTS reference_state (
    doc_path        TEXT PRIMARY KEY,
    watches         TEXT NOT NULL,
    aggregate_hash  TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'ok'
        CHECK(status IN ('ok','surface_drift'))
);
"""

_SCHEMA_SQL = """\
-- Graph nodes
-- ``kind`` is a free-form string (paradigm-agnostic, BDL-038 U1): the DDD preset
-- uses domain/feature/service/entity/adr, but an FSD project may use
-- page/widget/entity/repository etc. The DB never restricts the vocabulary —
-- conventional kinds live in the local lint preset (graph.rule_engine), not here.
CREATE TABLE IF NOT EXISTS nodes (
    ref_id  TEXT PRIMARY KEY,
    kind    TEXT NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    source  TEXT,
    extra   TEXT DEFAULT '{}',
    lifecycle TEXT NOT NULL DEFAULT 'active'
        CHECK(lifecycle IN ('active','planned','deprecated','dead','external'))
);

-- Graph edges
-- ``kind`` is a free-form string (paradigm-agnostic, BDL-038 U1) — see ``nodes``.
-- ``contract_key`` discriminates multiple contracts on the same (src,dst,kind)
-- node pair (BDL-037 #102): defaults to '' for plain edges (so their identity
-- stays effectively (src,dst,kind)), and carries the contract message_type for
-- AMQP contract edges so N message types on one pair don't collapse.
-- ``from_tests`` is 1 on a ``depends_on`` edge derived from imports whose importing
-- files are ALL recorded test files, and 0 on every other edge (BDL-UX #338): a test's
-- import and the code's import are told apart by the edge, not by a reader.
CREATE TABLE IF NOT EXISTS edges (
    src_ref_id TEXT NOT NULL REFERENCES nodes(ref_id) ON DELETE CASCADE,
    dst_ref_id TEXT NOT NULL REFERENCES nodes(ref_id) ON DELETE CASCADE,
    kind       TEXT NOT NULL,
    extra      TEXT DEFAULT '{}',
    lifecycle  TEXT NOT NULL DEFAULT 'active'
        CHECK(lifecycle IN ('active','planned','deprecated','dead','external')),
    contract_key TEXT NOT NULL DEFAULT '',
    from_tests INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (src_ref_id, dst_ref_id, kind, contract_key)
);

-- Cross-repo (foreign) edges: at least one endpoint is a ``@repo:ref_id``
-- reference to a node in another repo (BDL-037 #100). Kept in a separate table
-- because a foreign endpoint cannot satisfy the ``edges`` FK to local nodes;
-- ``beadloom export`` unions these into the artifact so declared cross-repo
-- links survive to the hub.
CREATE TABLE IF NOT EXISTS foreign_edges (
    src_ref_id TEXT NOT NULL,
    dst_ref_id TEXT NOT NULL,
    kind       TEXT NOT NULL,
    extra      TEXT DEFAULT '{}',
    lifecycle  TEXT NOT NULL DEFAULT 'active'
        CHECK(lifecycle IN ('active','planned','deprecated','dead','external')),
    contract_key TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (src_ref_id, dst_ref_id, kind, contract_key)
);

-- Documents (Markdown file index)
CREATE TABLE IF NOT EXISTS docs (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    path     TEXT NOT NULL UNIQUE,
    kind     TEXT NOT NULL CHECK(kind IN (
        'feature','domain','service','adr','architecture','other'
    )),
    ref_id   TEXT REFERENCES nodes(ref_id) ON DELETE SET NULL,
    metadata TEXT DEFAULT '{}',
    hash     TEXT NOT NULL,
    -- Which documentation SPACE the file belongs to: 'to_be' (intent), 'as_is'
    -- (reality, held against the code) or 'working' (ephemeral). Defaults to
    -- 'as_is' so a pre-BDL-061 row keeps the meaning it always had -- the docs
    -- table only ever held the tree ``sync-check`` pairs with code.
    space    TEXT NOT NULL DEFAULT 'as_is'
);

-- Document chunks
CREATE TABLE IF NOT EXISTS chunks (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_id      INTEGER NOT NULL REFERENCES docs(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    heading     TEXT NOT NULL DEFAULT '',
    section     TEXT NOT NULL DEFAULT '',
    content     TEXT NOT NULL,
    node_ref_id TEXT REFERENCES nodes(ref_id) ON DELETE SET NULL
);

-- Code symbols
CREATE TABLE IF NOT EXISTS code_symbols (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path   TEXT NOT NULL,
    symbol_name TEXT NOT NULL,
    kind        TEXT NOT NULL,
    line_start  INTEGER NOT NULL,
    line_end    INTEGER NOT NULL,
    annotations TEXT DEFAULT '{}',
    file_hash   TEXT NOT NULL
);

-- Doc↔code sync state
--
-- ``status`` carries FOUR verdicts, because *unverifiable is not clean*
-- (BDL-UX #174/#175): ``ok`` (checked, fresh) and ``stale`` (checked, drifted)
-- are the two CHECKED outcomes, while ``missing`` (the doc or the code file is
-- gone) and ``unverified`` (nothing to compare against) are states in which the
-- checker cannot know. They used to print the same word as ``ok``.
--
-- ``symbols_hash`` is the symbol surface of the whole NODE; ``file_symbols_hash``
-- is the surface of THIS pair's own code file. Both are kept because they answer
-- different questions: the node hash says the document's subject moved, the file
-- hash says whether it moved HERE. Storing only the node hash made one changed
-- file mark every pair the node owns stale, and the followers could not be
-- revised (BDL-UX #182). ``''`` means the file-level fact was never recorded
-- (a pre-BDL-061-S6 row), in which case the node-level answer still stands.
-- ``file_symbols`` is that same surface as a list, ``[name, kind]`` per symbol, so a
-- verdict can NAME the symbols that moved, and so a file that declares no symbol of
-- its own records ``[]`` — a recorded empty surface — where ``''`` still means never
-- recorded (BDL-UX #346).
-- ``baseline_source`` records where this pair's baseline CAME FROM, which is the
-- fact #175 turned on: a rebuilt index records the current tree as its own
-- baseline, so a pair marked ``rebuilt`` proves nothing until it is corroborated
-- against git or explicitly attested. ``''`` means a pre-BDL-061 row whose
-- provenance was never recorded (resolved at the next reindex).
CREATE TABLE IF NOT EXISTS sync_state (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    doc_path        TEXT NOT NULL,
    code_path       TEXT NOT NULL,
    ref_id          TEXT NOT NULL REFERENCES nodes(ref_id),
    code_hash_at_sync TEXT NOT NULL,
    doc_hash_at_sync  TEXT NOT NULL,
    synced_at       TEXT NOT NULL,
    status          TEXT NOT NULL DEFAULT 'ok'
        CHECK(status IN ('ok','stale','missing','unverified')),
    symbols_hash    TEXT DEFAULT '',
    file_symbols_hash TEXT DEFAULT '',
    file_symbols    TEXT DEFAULT '',
    doc_hash_at_last_edit TEXT DEFAULT '',
    baseline_source TEXT NOT NULL DEFAULT '',
    UNIQUE(doc_path, code_path)
);

-- The DECLARED documentation surface: every doc a graph node names in its
-- ``docs:`` list, whether or not the file exists. The ``docs`` table indexes
-- files found on disk, so deleting a declared doc simply removed it from the
-- index and the gate had nothing to miss (BDL-UX #174). Declarations live in the
-- committed graph YAML; this table is only their cache, refreshed on reindex.
CREATE TABLE IF NOT EXISTS declared_docs (
    declared_path TEXT PRIMARY KEY,
    doc_path      TEXT NOT NULL,
    ref_id        TEXT NOT NULL
);

-- The ``docs:`` entries the reindex REFUSED: each resolves outside the docs
-- directory, which is where a declared document lives (BDL-UX #449). Kept apart
-- from ``declared_docs`` so every reader of that table keeps reading documents
-- inside the docs directory; ``doctor`` and ``lint`` read the refusals here.
CREATE TABLE IF NOT EXISTS refused_docs (
    ref_id     TEXT NOT NULL,
    entry      TEXT NOT NULL,
    docs_dir   TEXT NOT NULL,
    graph_file TEXT NOT NULL,
    PRIMARY KEY (ref_id, entry)
);

-- Reference doc surface-drift state (BDL-057 Layer 2) — see ``_REFERENCE_STATE_SQL``
-- (appended to this schema below; single source of truth for the DDL).

-- Index metadata
CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Health snapshots (trend tracking, persists across reindexes)
CREATE TABLE IF NOT EXISTS health_snapshots (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    taken_at        TEXT NOT NULL,
    nodes_count     INTEGER NOT NULL,
    edges_count     INTEGER NOT NULL,
    docs_count      INTEGER NOT NULL,
    coverage_pct    REAL NOT NULL,
    stale_count     INTEGER NOT NULL,
    isolated_count  INTEGER NOT NULL,
    extra           TEXT DEFAULT '{}'
);

-- File hash index (for incremental reindex)
CREATE TABLE IF NOT EXISTS file_index (
    path       TEXT PRIMARY KEY,
    hash       TEXT NOT NULL,
    kind       TEXT NOT NULL CHECK(kind IN ('graph','doc','code')),
    indexed_at TEXT NOT NULL
);

-- Architecture graph snapshots (point-in-time captures)
CREATE TABLE IF NOT EXISTS graph_snapshots (
    id              INTEGER PRIMARY KEY,
    label           TEXT,
    created_at      TEXT NOT NULL DEFAULT (datetime('now')),
    nodes_json      TEXT NOT NULL,
    edges_json      TEXT NOT NULL,
    symbols_count   INTEGER NOT NULL DEFAULT 0
);

-- Bundle cache (L2 persistent, survives restarts)
CREATE TABLE IF NOT EXISTS bundle_cache (
    cache_key   TEXT PRIMARY KEY,
    bundle_json TEXT NOT NULL,
    etag        TEXT NOT NULL,
    graph_mtime REAL NOT NULL,
    docs_mtime  REAL NOT NULL,
    created_at  TEXT NOT NULL
);

-- Full-text search index (FTS5)
CREATE VIRTUAL TABLE IF NOT EXISTS search_index USING fts5(
    ref_id,
    kind,
    summary,
    content,
    tokenize='porter unicode61'
);

-- Code imports (resolved import relationships)
CREATE TABLE IF NOT EXISTS code_imports (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path       TEXT NOT NULL,
    line_number     INTEGER NOT NULL,
    import_path     TEXT NOT NULL,
    resolved_ref_id TEXT,
    file_hash       TEXT NOT NULL,
    UNIQUE(file_path, line_number, import_path)
);

-- Architecture rules (parsed from rules.yml)
CREATE TABLE IF NOT EXISTS rules (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL UNIQUE,
    description TEXT NOT NULL DEFAULT '',
    -- Free-form: the rule vocabulary is defined by the loader, which raises on
    -- an unknown type. A CHECK here made the same vocabulary a SECOND source of
    -- truth (BDL-UX #171), so every new rule type became a schema migration and
    -- an existing database rejected a rule the loader had already accepted.
    rule_type   TEXT NOT NULL,
    rule_json   TEXT NOT NULL,
    enabled     INTEGER NOT NULL DEFAULT 1
);

-- Test files (BDL-074 C1). Tests live in their OWN tables and never in
-- code_symbols / code_imports / file_index: they must not become code — no
-- symbols, no module coverage, no ownership of code. ``placement`` says how the
-- file was bound (mirror | override) or why it was not (unowned | unplaced |
-- other_kind); ``file_hash`` lets an incremental reindex see a test-only change.
CREATE TABLE IF NOT EXISTS test_files (
    path        TEXT PRIMARY KEY,
    kind        TEXT,
    ref_id      TEXT,
    placement   TEXT NOT NULL,
    test_count  INTEGER NOT NULL,
    file_hash   TEXT NOT NULL
);

-- A test file's imports, in the shape of code_imports so an import rule can read
-- them the same way.
CREATE TABLE IF NOT EXISTS test_imports (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    file_path       TEXT NOT NULL,
    line_number     INTEGER NOT NULL,
    import_path     TEXT NOT NULL,
    resolved_ref_id TEXT,
    UNIQUE(file_path, line_number, import_path)
);

-- The ``tests:`` path prefixes a node declares in its YAML, kept apart from
-- nodes.extra, whose ``tests`` key the reindex rebuilds from the binding.
CREATE TABLE IF NOT EXISTS test_overrides (
    ref_id  TEXT NOT NULL,
    prefix  TEXT NOT NULL,
    PRIMARY KEY (ref_id, prefix)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_nodes_kind ON nodes(kind);
CREATE INDEX IF NOT EXISTS idx_edges_src ON edges(src_ref_id);
CREATE INDEX IF NOT EXISTS idx_edges_dst ON edges(dst_ref_id);
CREATE INDEX IF NOT EXISTS idx_docs_ref ON docs(ref_id);
CREATE INDEX IF NOT EXISTS idx_chunks_doc ON chunks(doc_id);
CREATE INDEX IF NOT EXISTS idx_chunks_node ON chunks(node_ref_id);
CREATE INDEX IF NOT EXISTS idx_symbols_file ON code_symbols(file_path);
CREATE INDEX IF NOT EXISTS idx_sync_status ON sync_state(status);
CREATE INDEX IF NOT EXISTS idx_sync_ref ON sync_state(ref_id);
CREATE INDEX IF NOT EXISTS idx_imports_file ON code_imports(file_path);
CREATE INDEX IF NOT EXISTS idx_imports_ref ON code_imports(resolved_ref_id);
CREATE INDEX IF NOT EXISTS idx_test_files_ref ON test_files(ref_id);
CREATE INDEX IF NOT EXISTS idx_test_imports_file ON test_imports(file_path);
"""


def open_db(db_path: Path) -> sqlite3.Connection:
    """Open (or create) a SQLite database with proper PRAGMAs.

    Sets WAL journal mode (persistent per-file) and enables foreign keys
    (per-connection, required on every open).

    Returns a connection with ``sqlite3.Row`` row factory.
    """
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def open_db_readonly(db_path: Path) -> sqlite3.Connection:
    """Open an EXISTING database read-only, leaving the file byte-identical.

    :func:`open_db` sets ``PRAGMA journal_mode=WAL``, which rewrites the file
    header when the database is not already in WAL — so a verb that only
    *reads* still changed the artifact it was reporting on (BDL-UX #147,
    measured by sha256 before/after). This factory opens the file through the
    ``mode=ro`` URI and sets ``query_only``, so no write can be issued even by
    mistake, and it never creates the database: an absent index is an error to
    report, not a clean result to invent.

    Raises
    ------
    FileNotFoundError
        When *db_path* does not exist. The caller decides how to phrase it.
    """
    if not db_path.is_file():
        msg = f"index not found: {db_path}"
        raise FileNotFoundError(msg)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only=ON")
    return conn


@contextmanager
def readonly_connection(db_path: Path) -> Iterator[sqlite3.Connection]:
    """:func:`open_db_readonly` as a context manager (see :func:`connection`)."""
    with closing(open_db_readonly(db_path)) as conn:
        yield conn


@contextmanager
def connection(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection as a context manager, closed on exit.

    Wraps :func:`open_db` in :func:`contextlib.closing` so callers use ``with``
    and the connection is always released — even on an exception — without a
    leaked handle or a ``ResourceWarning``::

        with connection(db_path) as conn:
            ...

    Prefer this over a bare :func:`open_db` at every call site that owns the
    connection lifetime; :func:`open_db` stays the low-level factory for the few
    callers that manage the handle themselves (e.g. the long-lived TUI app
    connection and test fixtures).
    """
    with closing(open_db(db_path)) as conn:
        yield conn


def _table_columns(conn: sqlite3.Connection, table: str) -> set[str]:
    """Return the column names of *table* (empty set if it does not exist)."""
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def _table_exists(conn: sqlite3.Connection, table: str) -> bool:
    """True when *table* exists in the database."""
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone()
    return row is not None


def is_missing_table_error(exc: sqlite3.OperationalError) -> bool:
    """Whether *exc* is SQLite's "no such table" error, and no other operational error.

    An index built before a table existed holds none of its rows, and a reader may answer
    that with an empty population. Every other operational error, a locked database, a
    corrupt file or a failed disk among them, is the caller's to meet and never an empty
    answer (S4R Minor 6, ``beadloom-evgb``).
    """
    return "no such table" in str(exc).lower()


def ensure_schema_migrations(conn: sqlite3.Connection) -> None:
    """Apply incremental schema migrations for new columns and tables.

    Handles the case where tables already exist but lack newer columns
    (e.g. ``symbols_hash`` added in BEAD-08, ``doc_hash_at_last_edit``
    added for two-phase sync in BDL-034 #70, the ``lifecycle`` column and the
    BDL-037 federation migrations).  Safe to call multiple times and on a
    partially-created schema (each step guards on the table/column existing).
    """
    # The documentation SPACE a doc row belongs to (BDL-061 S5). Additive: an
    # existing row defaults to 'as_is', which is what every row in a
    # pre-BDL-061 index already was.
    doc_columns = _table_columns(conn, "docs")
    if doc_columns and "space" not in doc_columns:
        conn.execute("ALTER TABLE docs ADD COLUMN space TEXT NOT NULL DEFAULT 'as_is'")
        conn.commit()

    sync_columns = _table_columns(conn, "sync_state")
    if sync_columns:
        if "symbols_hash" not in sync_columns:
            conn.execute("ALTER TABLE sync_state ADD COLUMN symbols_hash TEXT DEFAULT ''")
            conn.commit()
        if "doc_hash_at_last_edit" not in sync_columns:
            conn.execute(
                "ALTER TABLE sync_state ADD COLUMN doc_hash_at_last_edit TEXT DEFAULT ''"
            )
            conn.commit()
        if "baseline_source" not in sync_columns:
            conn.execute(
                "ALTER TABLE sync_state ADD COLUMN baseline_source TEXT NOT NULL DEFAULT ''"
            )
            conn.commit()

    # lifecycle column on nodes/edges (BDL-037 Principle 8). Additive: existing
    # DBs upgrade cleanly and existing rows default to 'active' (no regression).
    node_columns = _table_columns(conn, "nodes")
    if node_columns and "lifecycle" not in node_columns:
        conn.execute(
            "ALTER TABLE nodes ADD COLUMN lifecycle TEXT NOT NULL DEFAULT 'active' "
            + _LIFECYCLE_CHECK
        )
        conn.commit()
    edge_columns = _table_columns(conn, "edges")
    if edge_columns and "lifecycle" not in edge_columns:
        conn.execute(
            "ALTER TABLE edges ADD COLUMN lifecycle TEXT NOT NULL DEFAULT 'active' "
            + _LIFECYCLE_CHECK
        )
        conn.commit()

    _migrate_edges_contract_kinds(conn)
    _ensure_foreign_edges_table(conn)
    _ensure_reference_state_table(conn)
    _ensure_declared_docs_table(conn)
    _ensure_refused_docs_table(conn)
    _migrate_sync_status_verdicts(conn)
    _migrate_drop_kind_checks(conn)
    _migrate_lifecycle_external(conn)
    _migrate_drop_rule_type_check(conn)
    # These two run LAST, deliberately: `_migrate_sync_status_verdicts` REBUILDS
    # `sync_state` from an explicit column list, so a column added before it
    # would be silently dropped by the rebuild.
    _migrate_file_symbols_hash(conn)
    _migrate_file_symbols(conn)
    # After every rebuild of `edges` above, for the same reason: those rebuilds copy
    # an explicit column list, which predates this column.
    _migrate_edges_from_tests(conn)


#: The edge attribute that says only tests import through the edge (BDL-UX #338).
FROM_TESTS_COLUMN = "from_tests"


def _migrate_edges_from_tests(conn: sqlite3.Connection) -> None:
    """Add ``edges.from_tests`` to an index written before BDL-UX #338.

    Additive and ``0`` by default, which reads as "from code": every edge of such an
    index was judged as code before, and is until the next reindex marks it.
    """
    columns = _table_columns(conn, "edges")
    if columns and FROM_TESTS_COLUMN not in columns:
        conn.execute(
            f"ALTER TABLE edges ADD COLUMN {FROM_TESTS_COLUMN} INTEGER NOT NULL DEFAULT 0"
        )
        conn.commit()


def from_tests_column(conn: sqlite3.Connection, *, table_alias: str | None = None) -> str:
    """The SQL expression that reads ``edges.from_tests`` in a ``SELECT``.

    The column itself where the index has it, and the literal ``0`` (from code) where
    it does not: a reader opened read-only over an index nobody has migrated yet reads
    every edge as from code, which is what that index's edges were, instead of failing
    with ``no such column``. *table_alias* qualifies the column for a joined query.
    """
    if FROM_TESTS_COLUMN not in _table_columns(conn, "edges"):
        return "0"
    return f"{table_alias}.{FROM_TESTS_COLUMN}" if table_alias else FROM_TESTS_COLUMN


def _migrate_file_symbols(conn: sqlite3.Connection) -> None:
    """Add ``sync_state.file_symbols`` to an index written before BDL-UX #346.

    Additive and ``''`` by default, which reads as "never recorded": the freshness
    check falls back to the hash and the node-level comparison for such a row, so an
    index that has not been re-attested reports what it reported before.
    """
    columns = _table_columns(conn, "sync_state")
    if columns and "file_symbols" not in columns:
        conn.execute("ALTER TABLE sync_state ADD COLUMN file_symbols TEXT DEFAULT ''")
        conn.commit()


def _migrate_file_symbols_hash(conn: sqlite3.Connection) -> None:
    """Add ``sync_state.file_symbols_hash`` to a pre-BDL-061-S6 index.

    Additive and empty by default. An empty value is not "no symbols" — it is
    "the file-level fact was never recorded", and the freshness check reads it
    that way and falls back to the node-level comparison, so an index that has
    not been rebuilt keeps reporting exactly what it reported before.
    """
    columns = _table_columns(conn, "sync_state")
    if columns and "file_symbols_hash" not in columns:
        conn.execute("ALTER TABLE sync_state ADD COLUMN file_symbols_hash TEXT DEFAULT ''")
        conn.commit()


def _ensure_declared_docs_table(conn: sqlite3.Connection) -> None:
    """Create the ``declared_docs`` table on a pre-BDL-061 DB (idempotent)."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS declared_docs ("
        "declared_path TEXT PRIMARY KEY, doc_path TEXT NOT NULL, ref_id TEXT NOT NULL)"
    )
    conn.commit()


def _ensure_refused_docs_table(conn: sqlite3.Connection) -> None:
    """Create the ``refused_docs`` table on an index written before BDL-UX #449 (idempotent)."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS refused_docs (ref_id TEXT NOT NULL, entry TEXT NOT NULL, "
        "docs_dir TEXT NOT NULL, graph_file TEXT NOT NULL, PRIMARY KEY (ref_id, entry))"
    )
    conn.commit()


def _migrate_sync_status_verdicts(conn: sqlite3.Connection) -> None:
    """Widen ``sync_state.status`` to the four verdicts (BDL-UX #174/#175).

    A DB created before this change restricts ``status`` to ``ok``/``stale``, so
    writing the honest ``missing`` / ``unverified`` verdict would raise
    ``IntegrityError`` and the caller would have to fall back to a word that
    means something else. SQLite cannot ALTER a CHECK, so the table is rebuilt.

    Idempotent and additive: it fires only while the stored DDL still carries the
    two-verdict CHECK (probed via ``sqlite_master.sql``), copies every row
    verbatim, and is a no-op afterwards.
    """
    if not _table_exists(conn, "sync_state"):
        return
    row = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='sync_state'"
    ).fetchone()
    ddl = str(row[0]) if row and row[0] else ""
    if "'unverified'" in ddl or "CHECK" not in ddl:
        return
    conn.executescript(
        """
        PRAGMA foreign_keys=OFF;
        ALTER TABLE sync_state RENAME TO sync_state_old;
        CREATE TABLE sync_state (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_path        TEXT NOT NULL,
            code_path       TEXT NOT NULL,
            ref_id          TEXT NOT NULL REFERENCES nodes(ref_id),
            code_hash_at_sync TEXT NOT NULL,
            doc_hash_at_sync  TEXT NOT NULL,
            synced_at       TEXT NOT NULL,
            status          TEXT NOT NULL DEFAULT 'ok'
                CHECK(status IN ('ok','stale','missing','unverified')),
            symbols_hash    TEXT DEFAULT '',
            doc_hash_at_last_edit TEXT DEFAULT '',
            baseline_source TEXT NOT NULL DEFAULT '',
            UNIQUE(doc_path, code_path)
        );
        INSERT INTO sync_state
            (id, doc_path, code_path, ref_id, code_hash_at_sync, doc_hash_at_sync,
             synced_at, status, symbols_hash, doc_hash_at_last_edit, baseline_source)
        SELECT id, doc_path, code_path, ref_id, code_hash_at_sync, doc_hash_at_sync,
               synced_at, status, symbols_hash, doc_hash_at_last_edit, baseline_source
        FROM sync_state_old;
        DROP TABLE sync_state_old;
        CREATE INDEX IF NOT EXISTS idx_sync_status ON sync_state(status);
        CREATE INDEX IF NOT EXISTS idx_sync_ref ON sync_state(ref_id);
        PRAGMA foreign_keys=ON;
        """
    )
    conn.commit()


def _ensure_reference_state_table(conn: sqlite3.Connection) -> None:
    """Create the ``reference_state`` table on a pre-BDL-057 DB (idempotent).

    The table is also declared in :data:`_SCHEMA_SQL` (fresh schema), but a DB
    created before BDL-057 and never reindexed-from-scratch would lack it,
    raising ``no such table: reference_state`` on the first ``sync-check``.
    ``CREATE TABLE IF NOT EXISTS`` upgrades such a DB cleanly and is a no-op
    once the table exists.
    """
    conn.execute(_REFERENCE_STATE_SQL)
    conn.commit()


def _migrate_edges_contract_kinds(conn: sqlite3.Connection) -> None:
    """Rebuild the ``edges`` table to add contract kinds + ``contract_key`` (#101/#102).

    SQLite cannot ALTER a CHECK constraint or a PRIMARY KEY, so a table that
    predates the federation changes must be rebuilt. The migration is additive:
    every existing row is copied with ``contract_key=''`` (preserving its
    ``(src,dst,kind)`` identity), and the new schema then also allows
    ``produces``/``consumes`` kinds and multiple contracts per node pair.
    """
    edge_columns = _table_columns(conn, "edges")
    if not edge_columns or "contract_key" in edge_columns:
        return
    conn.executescript(
        """
        PRAGMA foreign_keys=OFF;
        ALTER TABLE edges RENAME TO edges_old;
        CREATE TABLE edges (
            src_ref_id TEXT NOT NULL REFERENCES nodes(ref_id) ON DELETE CASCADE,
            dst_ref_id TEXT NOT NULL REFERENCES nodes(ref_id) ON DELETE CASCADE,
            kind       TEXT NOT NULL CHECK(kind IN (
                'part_of','depends_on','uses','implements',
                'touches_entity','touches_code','produces','consumes'
            )),
            extra      TEXT DEFAULT '{}',
            lifecycle  TEXT NOT NULL DEFAULT 'active'
                CHECK(lifecycle IN ('active','planned','deprecated','dead')),
            contract_key TEXT NOT NULL DEFAULT '',
            PRIMARY KEY (src_ref_id, dst_ref_id, kind, contract_key)
        );
        INSERT INTO edges (src_ref_id, dst_ref_id, kind, extra, lifecycle)
            SELECT src_ref_id, dst_ref_id, kind, extra, lifecycle FROM edges_old;
        DROP TABLE edges_old;
        CREATE INDEX IF NOT EXISTS idx_edges_src ON edges(src_ref_id);
        CREATE INDEX IF NOT EXISTS idx_edges_dst ON edges(dst_ref_id);
        PRAGMA foreign_keys=ON;
        """
    )
    conn.commit()


#: Tables whose ``kind`` column once carried a CHECK and is now free-form.
#: ``code_symbols`` joined in BDL-076 J3: its CHECK repeated the symbol kinds the
#: indexer produces, and reading ``export const`` needs one it lacked.
_KIND_CHECK_TABLES = ("nodes", "edges", "code_symbols")


def _migrate_drop_kind_checks(conn: sqlite3.Connection) -> None:
    """Drop the ``kind`` CHECK on ``nodes`` / ``edges`` / ``code_symbols`` (BDL-038 U1).

    The original schema restricted ``kind`` to DDD-preset values, which silently
    rejected paradigm-agnostic graphs (e.g. FSD ``page`` / ``repository`` nodes)
    at load time. ``kind`` is now free-form; conventional vocabularies live in
    the lint preset, not the DB. SQLite cannot drop a CHECK in place, so a table
    that still carries one is rebuilt. The migration is additive + idempotent:
    it only fires when the stored DDL still mentions ``CHECK(kind IN`` (probed
    via ``sqlite_master.sql``), copies every row verbatim, and is a no-op once
    applied (so it does not need a ``SCHEMA_VERSION`` gate).
    """
    for table in _KIND_CHECK_TABLES:
        if _table_exists(conn, table) and _kind_has_check(conn, table):
            _rebuild_table_without_kind_check(conn, table)


def _migrate_drop_rule_type_check(conn: sqlite3.Connection) -> None:
    """Drop the ``rule_type`` CHECK on ``rules`` (BDL-061 S4).

    The CHECK enumerated the rule types a second time, next to the loader that
    already validates them — one vocabulary, two sources of truth, which is
    BDL-UX #171's shape. Its effect was that adding a rule type broke every
    EXISTING database: the loader accepted ``scenario_coverage`` and the insert
    raised ``IntegrityError`` on any ``beadloom.db`` created before the release,
    on the adopter's machine rather than on ours.

    SQLite cannot drop a CHECK in place, so a table that still carries one is
    rebuilt. Additive + idempotent: it fires only while the stored DDL still
    mentions ``CHECK(rule_typeIN`` (probed via ``sqlite_master.sql``), copies
    every row verbatim, and is a no-op afterwards — so it needs no
    ``SCHEMA_VERSION`` gate, like :func:`_migrate_drop_kind_checks`.
    """
    if _table_exists(conn, "rules") and _ddl_contains(conn, "rules", "CHECK(rule_typeIN"):
        _rebuild_table(conn, "rules", suffix="ruletypemig_old")


def _kind_has_check(conn: sqlite3.Connection, table: str) -> bool:
    """True when *table*'s stored DDL still restricts ``kind`` with a CHECK."""
    return _ddl_contains(conn, table, "CHECK(kindIN")


def _ddl_contains(conn: sqlite3.Connection, table: str, needle: str) -> bool:
    """True when *table*'s stored DDL (whitespace-stripped) contains *needle*."""
    row = conn.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone()
    if row is None or row[0] is None:
        return False
    return needle in "".join(str(row[0]).split())


# Tables whose ``lifecycle`` CHECK must admit ``external`` (BDL-038 G7, v4).
_LIFECYCLE_TABLES = ("nodes", "edges", "foreign_edges")


def _migrate_lifecycle_external(conn: sqlite3.Connection) -> None:
    """Rebuild the ``lifecycle`` CHECK to admit ``external`` (BDL-038 G7, v3->v4).

    SQLite cannot ALTER a CHECK in place, so a table whose stored DDL still lacks
    ``'external'`` in its lifecycle clause is rebuilt. Additive + idempotent: it
    only fires when the DDL is missing ``'external'`` (probed via
    ``sqlite_master.sql``), copies every row verbatim (rows default ``active``,
    no loss), and is a no-op once applied. Composes with
    :func:`_migrate_drop_kind_checks` — the rebuilt DDL has a free-form ``kind``
    (no kind CHECK is ever reintroduced).
    """
    for table in _LIFECYCLE_TABLES:
        if not _table_exists(conn, table):
            continue
        # ``'external'`` only ever appears inside the (already-stripped) lifecycle
        # CHECK clause, so its absence is a precise "needs rebuild" signal.
        if not _ddl_contains(conn, table, "'external'"):
            _rebuild_table_for_lifecycle(conn, table)


#: DDL of the ``rules`` table without the retired ``rule_type`` CHECK. Kept in
#: the same dict the other rebuilds read so there is one rebuild mechanism.
_RULES_DDL = (
    "CREATE TABLE rules ("
    "  id          INTEGER PRIMARY KEY AUTOINCREMENT,"
    "  name        TEXT NOT NULL UNIQUE,"
    "  description TEXT NOT NULL DEFAULT '',"
    "  rule_type   TEXT NOT NULL,"
    "  rule_json   TEXT NOT NULL,"
    "  enabled     INTEGER NOT NULL DEFAULT 1"
    ")"
)

_REBUILD_DDL: dict[str, str] = {
    "rules": _RULES_DDL,
    "nodes": (
        "CREATE TABLE nodes ("
        "  ref_id  TEXT PRIMARY KEY,"
        "  kind    TEXT NOT NULL,"
        "  summary TEXT NOT NULL DEFAULT '',"
        "  source  TEXT,"
        "  extra   TEXT DEFAULT '{}',"
        "  lifecycle TEXT NOT NULL DEFAULT 'active'"
        "    " + _LIFECYCLE_CHECK + ")"
    ),
    "edges": (
        "CREATE TABLE edges ("
        "  src_ref_id TEXT NOT NULL REFERENCES nodes(ref_id) ON DELETE CASCADE,"
        "  dst_ref_id TEXT NOT NULL REFERENCES nodes(ref_id) ON DELETE CASCADE,"
        "  kind       TEXT NOT NULL,"
        "  extra      TEXT DEFAULT '{}',"
        "  lifecycle  TEXT NOT NULL DEFAULT 'active'"
        "    " + _LIFECYCLE_CHECK + ","
        "  contract_key TEXT NOT NULL DEFAULT '',"
        "  PRIMARY KEY (src_ref_id, dst_ref_id, kind, contract_key)"
        ")"
    ),
    # foreign_edges has no FK (a foreign endpoint cannot satisfy the local-node FK)
    # and no index — only the lifecycle rebuild (v4) ever touches it.
    # The symbol kinds belong to the indexer that produces them (BDL-076 J3).
    "code_symbols": (
        "CREATE TABLE code_symbols ("
        "  id          INTEGER PRIMARY KEY AUTOINCREMENT,"
        "  file_path   TEXT NOT NULL,"
        "  symbol_name TEXT NOT NULL,"
        "  kind        TEXT NOT NULL,"
        "  line_start  INTEGER NOT NULL,"
        "  line_end    INTEGER NOT NULL,"
        "  annotations TEXT DEFAULT '{}',"
        "  file_hash   TEXT NOT NULL"
        ")"
    ),
    "foreign_edges": (
        "CREATE TABLE foreign_edges ("
        "  src_ref_id TEXT NOT NULL,"
        "  dst_ref_id TEXT NOT NULL,"
        "  kind TEXT NOT NULL,"
        "  extra TEXT DEFAULT '{}',"
        "  lifecycle TEXT NOT NULL DEFAULT 'active'"
        "    " + _LIFECYCLE_CHECK + ","
        "  contract_key TEXT NOT NULL DEFAULT '',"
        "  PRIMARY KEY (src_ref_id, dst_ref_id, kind, contract_key)"
        ")"
    ),
}

_REBUILD_COLUMNS: dict[str, str] = {
    "nodes": "ref_id, kind, summary, source, extra, lifecycle",
    "edges": "src_ref_id, dst_ref_id, kind, extra, lifecycle, contract_key",
    "foreign_edges": "src_ref_id, dst_ref_id, kind, extra, lifecycle, contract_key",
    # ``id`` is copied too: a rebuild that renumbered the rows would silently
    # change what any stored reference to a rule row points at.
    "rules": "id, name, description, rule_type, rule_json, enabled",
    "code_symbols": (
        "id, file_path, symbol_name, kind, line_start, line_end, annotations, file_hash"
    ),
}

# Indexes to recreate after rebuilding each table (the rebuild drops them).
_REBUILD_INDEXES: dict[str, str] = {
    "nodes": "CREATE INDEX IF NOT EXISTS idx_nodes_kind ON nodes(kind);",
    "edges": (
        "CREATE INDEX IF NOT EXISTS idx_edges_src ON edges(src_ref_id);"
        "CREATE INDEX IF NOT EXISTS idx_edges_dst ON edges(dst_ref_id);"
    ),
    "foreign_edges": "",
    "rules": "",
    "code_symbols": "CREATE INDEX IF NOT EXISTS idx_symbols_file ON code_symbols(file_path);",
}


def _rebuild_table_without_kind_check(conn: sqlite3.Connection, table: str) -> None:
    """Rebuild *table* with a free-form ``kind`` column, copying every row (U1).

    Only the rebuilt table's own indexes are recreated, so the migration works
    on partial schemas (e.g. a DB that has ``nodes`` but no ``edges`` yet).
    """
    _rebuild_table(conn, table, suffix="kindmig_old")


def _rebuild_table_for_lifecycle(conn: sqlite3.Connection, table: str) -> None:
    """Rebuild *table* so its ``lifecycle`` CHECK admits ``external`` (G7, v4).

    Reuses the canonical rebuild DDL (free-form ``kind`` + the v4 lifecycle
    CHECK), copying every row verbatim — rows default ``active``, no loss.
    """
    _rebuild_table(conn, table, suffix="lifemig_old")


def _rebuild_table(conn: sqlite3.Connection, table: str, *, suffix: str) -> None:
    """Rename-create-copy-drop rebuild of *table* using the canonical DDL.

    Used by both the kind-CHECK drop (U1) and the lifecycle-CHECK rebuild (G7).
    Every interpolated value (table, cols, DDL, indexes) is a constant from a
    module-level dict literal keyed by the hardcoded callers
    (``nodes``/``edges``/``foreign_edges``) — no user input reaches the string,
    so the S608 SQL-injection finding is a false positive here.
    """
    cols = _REBUILD_COLUMNS[table]
    old = f"{table}_{suffix}"
    copy = f"INSERT INTO {table} ({cols}) SELECT {cols} FROM {old};"  # noqa: S608
    # ``legacy_alter_table=ON`` keeps the RENAME from rewriting FK references in
    # dependent tables (e.g. ``edges`` -> ``nodes``): without it, renaming a
    # rebuilt ``nodes`` repoints ``edges``' FK at the temp table, which is then
    # dropped, dangling the reference. With it, the FK text stays ``nodes`` and
    # binds to the freshly-created table. Restored to OFF after the rebuild.
    script = (
        "PRAGMA foreign_keys=OFF;"
        + "PRAGMA legacy_alter_table=ON;"
        + f"ALTER TABLE {table} RENAME TO {old};"
        + f"{_REBUILD_DDL[table]};"
        + copy
        + f"DROP TABLE {old};"
        + f"{_REBUILD_INDEXES[table]}"
        + "PRAGMA legacy_alter_table=OFF;"
        + "PRAGMA foreign_keys=ON;"
    )
    conn.executescript(script)
    conn.commit()


def _ensure_foreign_edges_table(conn: sqlite3.Connection) -> None:
    """Create the ``foreign_edges`` table on older DBs that predate it (#100)."""
    if _table_exists(conn, "foreign_edges"):
        return
    conn.execute(
        "CREATE TABLE foreign_edges ("
        "  src_ref_id TEXT NOT NULL,"
        "  dst_ref_id TEXT NOT NULL,"
        "  kind TEXT NOT NULL,"
        "  extra TEXT DEFAULT '{}',"
        "  lifecycle TEXT NOT NULL DEFAULT 'active'"
        "    " + _LIFECYCLE_CHECK + ","
        "  contract_key TEXT NOT NULL DEFAULT '',"
        "  PRIMARY KEY (src_ref_id, dst_ref_id, kind, contract_key)"
        ")"
    )
    conn.commit()


def create_schema(conn: sqlite3.Connection) -> None:
    """Create all tables and indexes if they don't exist.

    Safe to call multiple times (uses IF NOT EXISTS).
    """
    conn.executescript(_SCHEMA_SQL)
    ensure_schema_migrations(conn)


def get_meta(conn: sqlite3.Connection, key: str, default: str | None = None) -> str | None:
    """Read a value from the ``meta`` table.

    Returns *default* (``None``) if the key doesn't exist.
    """
    row = conn.execute("SELECT value FROM meta WHERE key = ?", (key,)).fetchone()
    if row is None:
        return default
    return str(row[0])


def set_meta(conn: sqlite3.Connection, key: str, value: str) -> None:
    """Insert or update a key in the ``meta`` table."""
    conn.execute(
        "INSERT INTO meta (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, value),
    )
    conn.commit()
