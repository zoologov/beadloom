# beadloom:domain=application
# beadloom:feature=reindex
"""Full reindex orchestration: drop, re-create, and reload the whole index.

This module owns the top-level :func:`reindex` use case — the ordered pipeline
that snapshots sync baselines, drops and re-creates the schema, then reloads
the YAML graph, docs, code symbols, imports, rules, node-extra enrichments,
sync state, search index, and health snapshot from scratch. It composes the
cohesive helpers in this package; it holds the sequence, not the mechanics.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from beadloom.application.reindex.change_detection import (
    _compute_parser_fingerprint,
    _populate_file_index,
    _scan_project_files,
    _store_parser_fingerprint,
    code_paths,
)
from beadloom.application.reindex.enrichment import (
    _extract_and_store_routes,
    _store_git_activity,
)
from beadloom.application.reindex.indexing import (
    _DOCS_DIR_KEY,
    _TO_BE_SELECTION_KEY,
    _build_doc_ref_map,
    _index_code_files,
    document_sources,
    index_to_be_space,
    record_declared_docs,
    to_be_selection,
)
from beadloom.application.reindex.models import (
    _IMPORT_PROVENANCE_KEY,
    _IMPORT_PROVENANCE_VERSION,
    _TABLES_TO_DROP,
    ReindexResult,
)
from beadloom.application.reindex.rules_loader import _load_rules_into_db
from beadloom.application.reindex.sync_state import (
    _build_initial_sync_state,
    _keep_displaced,
    _snapshot_sync_baselines,
)
from beadloom.application.reindex.test_index import (
    index_test_files,
    record_declared_test_overrides,
)
from beadloom.infrastructure.db import SCHEMA_VERSION, create_schema, open_db, set_meta
from beadloom.infrastructure.health import take_snapshot

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path


def _beadloom_version() -> str:
    """Return the in-tree package version.

    Imported lazily (function-local) so this application-layer module does not
    take a module-level dependency on the root ``beadloom`` package namespace,
    which would create a spurious ``application -> beadloom`` graph edge.  The
    version is only a string constant, not an architectural dependency.
    """
    from beadloom import __version__

    return __version__


def _drop_all_tables(conn: sqlite3.Connection) -> None:
    """Drop all application tables to allow a clean re-create."""
    for table in _TABLES_TO_DROP:
        conn.execute(f"DROP TABLE IF EXISTS {table}")
    conn.commit()


def reindex(project_root: Path, *, docs_dir: Path | None = None) -> ReindexResult:
    """Full reindex: drop all tables, re-create schema, reload everything.

    Parameters
    ----------
    project_root:
        Root of the project (where ``.beadloom/`` lives).
    docs_dir:
        Optional explicit documentation directory.  When *None* the
        directory is resolved from ``.beadloom/config.yml`` (key
        ``docs_dir``) with a fallback to ``<project_root>/docs``.

    Returns
    -------
    ReindexResult
        Summary with counts and diagnostics.
    """
    result = ReindexResult()
    docs_dir, spaces = document_sources(project_root, docs_dir)
    docs_dir_rel = docs_dir.relative_to(project_root)

    db_path = project_root / ".beadloom" / "beadloom.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = open_db(db_path)

    # Snapshot sync baselines before drop.
    preserved_symbols, preserved_pairs = _snapshot_sync_baselines(conn, docs_dir=docs_dir_rel)

    # Drop + re-create.
    _drop_all_tables(conn)
    create_schema(conn)

    # 1. Load YAML graph.
    from beadloom.graph.loader import load_graph

    graph_dir = project_root / ".beadloom" / "_graph"
    if graph_dir.is_dir():
        graph_result = load_graph(graph_dir, conn)
        result.nodes_loaded = graph_result.nodes_loaded
        result.edges_loaded = graph_result.edges_loaded
        result.errors.extend(graph_result.errors)
        result.warnings.extend(graph_result.warnings)
        result.infos.extend(graph_result.infos)
        # A node's `tests:` declaration is read here, once, into its own table:
        # the `extra["tests"]` it arrived in is rebuilt from the binding below.
        result.warnings.extend(record_declared_test_overrides(conn))

    # Collect known ref_ids for edge creation.
    seen_ref_ids = {row[0] for row in conn.execute("SELECT ref_id FROM nodes").fetchall()}

    # 1b. Store deep config in root node's extra.
    from beadloom.onboarding.config_reader import read_deep_config

    deep_config = read_deep_config(project_root)
    root_row = conn.execute(
        "SELECT ref_id, extra FROM nodes WHERE source = '' OR source IS NULL"
    ).fetchone()
    if root_row is not None:
        existing_extra: dict[str, Any] = json.loads(root_row["extra"] or "{}")
        existing_extra["config"] = deep_config
        conn.execute(
            "UPDATE nodes SET extra = ? WHERE ref_id = ?",
            (json.dumps(existing_extra, ensure_ascii=False), root_row["ref_id"]),
        )
        conn.commit()

    # 2. A missing directory must not hide a missing or refused declaration.
    if graph_dir.is_dir():
        ref_map, doc_ref_warnings = _build_doc_ref_map(graph_dir, project_root, docs_dir)
        result.warnings.extend(doc_ref_warnings)
        result.errors.extend(record_declared_docs(conn, graph_dir, project_root, docs_dir))
    else:
        ref_map = {}

    if docs_dir.is_dir():
        from beadloom.doc_sync.doc_indexer import index_docs

        doc_result = index_docs(docs_dir, conn, ref_id_map=ref_map)
        result.docs_indexed = doc_result.docs_indexed
        result.chunks_indexed = doc_result.chunks_indexed

    # 2b. Index the TO-BE space in place (BDL-061 S5). Runs whether or not a
    # docs directory exists: a project may record intent before it has written
    # a line of reference documentation, and skipping the planning tree because
    # `docs/` is absent would make the newest projects the least visible.
    to_be = index_to_be_space(project_root, conn, spaces)
    result.docs_indexed += to_be.docs_indexed
    result.chunks_indexed += to_be.chunks_indexed

    # 3. Index code symbols.
    symbols_count, sym_warnings = _index_code_files(project_root, conn, seen_ref_ids)
    result.symbols_indexed = symbols_count
    result.warnings.extend(sym_warnings)

    # 3b. Extract and index code imports.
    from beadloom.application.import_aliases import import_aliases
    from beadloom.graph.import_resolver import index_imports, mark_test_edges

    result.imports_indexed = index_imports(
        project_root, conn, aliases=import_aliases(project_root)
    )

    # 3c. Load architecture rules from rules.yml.
    rules_path = project_root / ".beadloom" / "_graph" / "rules.yml"
    if rules_path.is_file():
        _load_rules_into_db(rules_path, conn, result)

    # 3e. Analyze git activity and store in nodes.extra.
    result.activity_history = _store_git_activity(conn, project_root)

    # 3f. Extract API routes and store in nodes.extra.
    _extract_and_store_routes(project_root, conn)

    # 3g. Populate file_index. This runs BEFORE anything derives ownership from
    # it: since BDL-061.50 a node's owned files are read from file_index (so a
    # module with no top-level symbol is still paired with its doc), and a full
    # reindex drops every table first — populating it at the end left the very
    # first build with an empty index, i.e. pairs that appeared only on the
    # SECOND reindex. A checker whose input arrives after it runs reports clean
    # because there was nothing there.
    current_files = _scan_project_files(project_root, docs_dir)
    _populate_file_index(conn, current_files)

    # 3h. Index test files in their own tables and rebuild each node's
    # extra["tests"] from the binding (BDL-074 C1). After file_index, because a
    # test's imports resolve through the same ownership the code's do.
    tests = index_test_files(project_root, conn, code_files=code_paths(current_files))
    result.test_files_indexed = tests.total
    result.test_files_unplaced = tests.unplaced
    result.warnings.extend(tests.warnings)

    # 3i. Record which derived edges only tests import through (BDL-UX #338). After
    # the test index, because it is the test index that says which files are tests,
    # and the edges were derived in 3b, before `test_files` existed.
    mark_test_edges(conn)

    # 4. Let _build_initial_sync_state commit the directory with the live
    # and displaced pairs. Calling set_meta here would commit too early.
    conn.execute(
        "INSERT INTO meta(key,value) VALUES (?,?)", (_DOCS_DIR_KEY, docs_dir_rel.as_posix())
    )
    _keep_displaced(conn, docs_dir_rel, current_files, preserved_pairs)
    _build_initial_sync_state(
        conn,
        preserved_symbols=preserved_symbols,
        preserved_pairs=preserved_pairs,
    )

    # 4b. Baseline reference-doc surface hashes (BDL-057 Layer 2; advisory).
    from beadloom.doc_sync.engine import build_reference_state

    build_reference_state(conn, project_root)

    # 5. Populate FTS5 search index.
    from beadloom.context_oracle.search import populate_search_index

    populate_search_index(conn)

    # 5b. Clear persistent bundle cache (invalidated by full reindex).
    conn.execute("DELETE FROM bundle_cache")
    conn.commit()

    # 6. Set meta.
    now = datetime.now(tz=timezone.utc).isoformat()
    set_meta(conn, "last_reindex_at", now)
    set_meta(conn, "beadloom_version", _beadloom_version())
    set_meta(conn, "schema_version", SCHEMA_VERSION)
    set_meta(conn, _IMPORT_PROVENANCE_KEY, _IMPORT_PROVENANCE_VERSION)
    set_meta(conn, _TO_BE_SELECTION_KEY, to_be_selection(spaces))

    # 7. Take health snapshot for trend tracking.
    take_snapshot(conn)

    # 8. Store parser fingerprint for incremental reindex to detect new parsers.
    _store_parser_fingerprint(conn, _compute_parser_fingerprint())

    conn.close()
    return result
