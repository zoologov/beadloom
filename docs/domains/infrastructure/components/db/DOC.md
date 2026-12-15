# DB (component)

Internal building block of the infrastructure domain.

**Source:** `src/beadloom/infrastructure/db.py`

---

## Overview

The domain-agnostic SQLite layer: connection management, schema creation, and
the `meta` key/value helpers. Every other domain reads and writes through this
single, lowest-layer module — it owns the database file lifecycle and the table
definitions the rest of Beadloom depends on.

## Public surface

- `open_db(db_path)` — open a SQLite connection with WAL mode, foreign keys,
  and a `sqlite3.Row` row factory.
- `open_db_readonly(db_path)` — open an EXISTING database through the
  `mode=ro` URI with `query_only=ON`, leaving the file byte-identical; raises
  `FileNotFoundError` rather than creating one. `open_db` sets
  `journal_mode=WAL`, which rewrites the header of a database that is not
  already in WAL — so a verb that only reads still changed the artifact it
  reported on (BDL-UX #147).
- `connection(db_path)` / `readonly_connection(db_path)` — context-manager
  wrappers over the two factories.
- `create_schema(conn)` — create all tables/indexes and run
  `ensure_schema_migrations`.
- `ensure_schema_migrations(conn)` — apply the additive, idempotent migrations
  (the `lifecycle` column + `external` CHECK rebuild, `edges.contract_key`,
  `foreign_edges`, the free-form `kind` rebuild of `nodes`, `edges` and, since
  BDL-076 J3, `code_symbols` (row ids kept, `idx_symbols_file` recreated), `sync_state.baseline_source`,
  `sync_state.file_symbols_hash` and, since BDL-UX #346, `sync_state.file_symbols`
  (both added after the table rebuilds, which copy an explicit column list and
  would drop a column added before them), and, since BDL-UX #338,
  `edges.from_tests` (`INTEGER NOT NULL DEFAULT 0`, added after the `edges`
  rebuilds for the same reason; an existing edge reads from code until the next
  reindex marks it),
  the four-verdict `sync_state.status` rebuild, `declared_docs`, since BDL-UX #449
  `refused_docs` (the `docs:` entries outside the docs directory), the
  `docs.space` column, …). `docs.space` records which documentation space a
  file belongs to — `to_be`, `as_is` or `working` — and defaults to `as_is`,
  which is what every row in a pre-BDL-061 index already was.
- The test-file tables (BDL-074 C1), created by the schema script with
  `CREATE TABLE IF NOT EXISTS`, so they are additive and `SCHEMA_VERSION` is
  unchanged: `test_files(path, kind, ref_id, placement, test_count, file_hash)`,
  `test_imports(file_path, line_number, import_path, resolved_ref_id)` in the
  `code_imports` shape, and `test_overrides(ref_id, prefix)` for the `tests:`
  prefixes a node declares. Indexes `idx_test_files_ref` and
  `idx_test_imports_file`. Tests live here and never in `code_symbols`,
  `code_imports` or `file_index`, so they do not become code.
- `FROM_TESTS_COLUMN` (`"from_tests"`) and `from_tests_column(conn, *,
  table_alias=None)` — the SQL expression a `SELECT` reads the edge attribute
  through: the column where the index has it, the literal `0` (from code) where
  it does not, so a reader opened read-only over an index nobody migrated yet
  reads every edge as from code instead of failing with `no such column`
  (BDL-UX #338).
- `is_missing_table_error(exc)` — whether a `sqlite3.OperationalError` is SQLite's
  `no such table` and no other error. A reader of a table an older index does not hold
  catches that one case and re-raises the rest, so a locked or corrupt database is never
  read as an empty population (S4R Minor 6, `beadloom-evgb`). The reindex imports it by this
  name (its alias `models._is_missing_table_error` went with `beadloom-mgux`), and the TUI
  reaches it as `application.graph_reads.is_missing_table_error`, since `tui` may not import
  `infrastructure`. Since `beadloom-vc0c` every handler in the package that names
  `OperationalError` alone consults it, the repository's test-index reads, the rule
  engine's suite tables, the lint run, doctor and the doc generator among them. Since
  `beadloom-8rc9` so does every handler of a tuple that names it beside other exceptions:
  the TUI's sync provider caught `(OSError, ValueError, sqlite3.OperationalError)` and read
  a locked index as zero stale pairs.
  `tests/integration/infrastructure/db/test_every_database_catch_reads_only_the_missing_table.py`
  fails while any such handler does not. It judged 22 handlers at `beadloom-mgux`, the two
  new ones doctor's sync-state checks, which caught `except Exception` and read a locked index
  as `OK` until that bead. It judges 23 since `beadloom-vvxy` (BDL-UX #380), whose one handler
  over doctor's source-coverage reads names the class: 22 that name it alone and 1 tuple. A
  handler of a superclass (`sqlite3.Error`) does not name the class and is outside that test's
  population, and so is a catch-all handler (`except Exception`): whether one is a false green
  depends on what its body answers, which the syntax does not say. The test's docstring records
  the ten such handlers it measured around an index read at `68630f88` and the seven left after
  BDL-UX #380.
- `get_meta(conn, key, default=None)` / `set_meta(conn, key, value)` — the
  `meta` key/value helpers.
- `SCHEMA_VERSION` — the schema version constant (currently `"4"`).

## Collaborators

The lowest layer: every domain reads and writes through it. The full table
inventory (nodes/edges/foreign_edges, docs/chunks, declared_docs/refused_docs, code_symbols, sync_state,
test_files/test_imports/test_overrides,
health/graph snapshots, FTS5 search, rules, …) and the migration detail live in
the [infrastructure README](../../README.md).

> Component doc (BDL-051). Public surface verified against `db.py`.
