# beadloom:domain=application
# beadloom:feature=reindex
"""Incremental reindex orchestration: process only changed files.

This module owns the :func:`incremental_reindex` use case — the fast path that
diffs the file index, falls back to a full reindex on first run / parser-change
/ graph-YAML change, and otherwise re-indexes only the changed/added/deleted
docs and code files, rebuilds sync state from preserved baselines, and
backfills live-DB totals. It composes the cohesive helpers in this package; it
holds the change-driven sequence, not the mechanics.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from beadloom.application.import_aliases import import_aliases
from beadloom.application.reindex.change_detection import (
    _compute_parser_fingerprint,
    _diff_files,
    _get_stored_file_index,
    _get_stored_parser_fingerprint,
    _graph_yaml_changed,
    _scan_project_files,
    _update_file_index,
    code_paths,
)
from beadloom.application.reindex.enrichment import _extract_and_store_routes
from beadloom.application.reindex.full import _beadloom_version, reindex
from beadloom.application.reindex.indexing import (
    _DOCS_DIR_KEY,
    _TO_BE_SELECTION_KEY,
    _build_doc_ref_map,
    _index_single_code_file,
    _index_single_doc,
    document_sources,
    index_to_be_space,
    planning_files,
    record_declared_docs,
    to_be_selection,
)
from beadloom.application.reindex.models import (
    _IMPORT_PROVENANCE_KEY,
    _IMPORT_PROVENANCE_VERSION,
    ReindexResult,
)
from beadloom.application.reindex.sync_state import (
    _build_initial_sync_state,
    _keep_displaced,
    _snapshot_sync_baselines,
)
from beadloom.application.reindex.test_index import (
    index_test_files,
    is_test_index_current,
    needs_full_test_reindex,
)
from beadloom.graph.import_manifests import manifests_changed
from beadloom.infrastructure.db import create_schema, get_meta, open_db, set_meta
from beadloom.infrastructure.doc_roots import SPACE_AS_IS, SPACE_TO_BE
from beadloom.infrastructure.health import take_snapshot

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterable, Sequence
    from pathlib import Path


def _indexed_plans(conn: sqlite3.Connection) -> dict[str, str]:
    return dict(conn.execute("SELECT path, hash FROM docs WHERE space = ?", (SPACE_TO_BE,)))


def incremental_reindex(
    project_root: Path,
    *,
    docs_dir: Path | None = None,
) -> ReindexResult:
    """Incremental reindex: only process changed files.

    Falls back to full reindex when:
    - The index lacks a prior file scan, or the effective docs directory changed
    - Any graph YAML file changed (safest: full reload)

    Parameters
    ----------
    project_root:
        Root of the project.
    docs_dir:
        Optional explicit docs directory.

    Returns
    -------
    ReindexResult
        Summary with counts for re-indexed items.
    """
    result = ReindexResult()
    docs_dir, spaces = document_sources(project_root, docs_dir)
    docs_dir_rel = docs_dir.relative_to(project_root)

    db_path = project_root / ".beadloom" / "beadloom.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)

    conn = open_db(db_path)
    create_schema(conn)

    # Scan current files on disk.
    current_files = _scan_project_files(project_root, docs_dir)

    # Read stored hashes from previous run.
    stored_files = _get_stored_file_index(conn)
    stored_fingerprint = _get_stored_parser_fingerprint(conn)

    # Reference keys are relative to the effective docs directory. A move
    # can change every key even when the scanned files are identical.
    # A planning-only project may have no scanned files besides the parser
    # sentinel, which a full build writes last.
    if get_meta(conn, _DOCS_DIR_KEY) != docs_dir_rel.as_posix() or (
        not stored_files and (current_files or stored_fingerprint is None)
    ):
        conn.close()
        return reindex(project_root, docs_dir=docs_dir)

    # Check if parser availability changed (e.g. new tree-sitter grammar installed).
    current_fingerprint = _compute_parser_fingerprint()
    if stored_fingerprint is not None and current_fingerprint != stored_fingerprint:
        conn.close()
        return reindex(project_root, docs_dir=docs_dir)

    # An index built before derived edges carried their provenance marker
    # cannot be refreshed surgically — the derived set is indistinguishable
    # from the declared one — so the first run after the upgrade rebuilds.
    if get_meta(conn, _IMPORT_PROVENANCE_KEY) != _IMPORT_PROVENANCE_VERSION:
        conn.close()
        return reindex(project_root, docs_dir=docs_dir)

    # An index written before the test tables holds no `tests:` declarations —
    # only a full rebuild reads them from the graph — so it is rebuilt once.
    if needs_full_test_reindex(conn):
        conn.close()
        return reindex(project_root, docs_dir=docs_dir)

    # Belt-and-suspenders: always check graph YAML files directly.
    # This catches changes even if file_index got out of sync with the DB
    # (e.g. interrupted reindex, partial writes, or upgrade edge cases).
    graph_affected = _graph_yaml_changed(current_files, stored_files)
    if graph_affected:
        conn.close()
        return reindex(project_root, docs_dir=docs_dir)

    # Single-file writes commit before file_index and search. If the previous
    # run never marked completion, a file reverted to its old hash can still
    # have a different committed body. The diff cannot identify those rows.
    previous_selection = get_meta(conn, _TO_BE_SELECTION_KEY)
    if previous_selection is None:
        conn.close()
        return reindex(project_root, docs_dir=docs_dir)

    changed, added, deleted = _diff_files(current_files, stored_files)

    # A go.mod, go.work or Package.swift is not a source file, and an import
    # resolved through it changes its answer when it changes (beadloom-jcng); nor
    # is a tsconfig or the `imports.aliases:` block (beadloom-cwzc).
    aliases = import_aliases(project_root)
    manifests_moved = manifests_changed(project_root, conn, aliases=aliases)

    # Planning documents live outside file_index. A source edit can coincide
    # with a plan leaving the listing, so observe both on every refresh.
    selection = to_be_selection(spaces)
    plans = planning_files(project_root, spaces)
    recorded = _indexed_plans(conn)

    # A prior refresh may have lost both rows at a shared key. Every surviving
    # manual must be indexed or covered by a currently selected plan. A new
    # manual needs a full rebuild only when replacing a plan in chapter order.
    missing = {path for path, (_, kind) in current_files.items() if kind == "doc"}
    if missing:
        references = conn.execute("SELECT path FROM docs WHERE space = ?", (SPACE_AS_IS,))
        missing.difference_update((docs_dir_rel / row[0]).as_posix() for row in references)
        missing.difference_update((docs_dir_rel / plan).as_posix() for plan in plans)
        if missing - added or any(
            (docs_dir_rel / name).as_posix() in missing for name in recorded
        ):
            conn.close()
            return reindex(project_root, docs_dir=docs_dir)

    # Test files are not in file_index (they must not become code), so a
    # test-only change is seen by comparing the test index against the disk.
    if (
        not changed
        and not added
        and not deleted
        and not manifests_moved
        and previous_selection == selection
        and plans == recorded
        and is_test_index_current(project_root, conn)
    ):
        # Nothing changed — just update timestamp.
        now = datetime.now(tz=timezone.utc).isoformat()
        set_meta(conn, "last_reindex_at", now)
        take_snapshot(conn)
        conn.close()
        result.nothing_changed = True
        return result

    # Document writes commit before FTS is rebuilt. Invalidate the old
    # selection first so retries also work after a configuration revert.
    conn.execute("DELETE FROM meta WHERE key = ?", (_TO_BE_SELECTION_KEY,))

    # Known ref_ids for edge creation.
    seen_ref_ids: set[str] = {
        row[0] for row in conn.execute("SELECT ref_id FROM nodes").fetchall()
    }

    # Doc → ref_id mapping (from graph YAML).
    graph_dir = project_root / ".beadloom" / "_graph"
    if graph_dir.is_dir():
        ref_map, doc_ref_warns = _build_doc_ref_map(
            graph_dir,
            project_root,
            docs_dir,
        )
        result.warnings.extend(doc_ref_warns)
        result.errors.extend(record_declared_docs(conn, graph_dir, project_root, docs_dir))
    else:
        ref_map = {}

    # Snapshot symbols_hash, two-phase data and baseline PROVENANCE BEFORE
    # deleting/re-indexing files, so drift detection keeps its baselines and a
    # fabricated one is not promoted by the copy (BDL-UX #175). This is the same
    # snapshot the full path takes — re-deriving it here once let the two paths
    # disagree about what survives a rebuild.
    old_symbols, old_pairs = _snapshot_sync_baselines(conn, docs_dir=docs_dir_rel)

    # Process deleted files.
    for path in deleted:
        kind = stored_files[path][1]
        if kind == "doc":
            doc_rel = type(docs_dir_rel)(path).relative_to(docs_dir_rel).as_posix()
            conn.execute(
                "DELETE FROM sync_state WHERE doc_path = ?",
                (doc_rel,),
            )
            conn.execute("DELETE FROM docs WHERE path = ?", (doc_rel,))
        elif kind == "code":
            conn.execute(
                "DELETE FROM code_symbols WHERE file_path = ?",
                (path,),
            )
            conn.execute(
                "DELETE FROM sync_state WHERE code_path = ?",
                (path,),
            )

    # Single-file writers commit. Keep the existing pairs for changed
    # files until the rebuild replaces live and displaced pairs together.
    # Otherwise an interrupted refresh loses the only durable attestation.
    for path in changed:
        kind = current_files[path][1]
        if kind == "doc":
            doc_rel = type(docs_dir_rel)(path).relative_to(docs_dir_rel).as_posix()
            conn.execute("DELETE FROM docs WHERE path = ?", (doc_rel,))
            abs_path = project_root / path
            d, c = _index_single_doc(conn, abs_path, docs_dir, ref_map)
            result.docs_indexed += d
            result.chunks_indexed += c
        elif kind == "code":
            conn.execute(
                "DELETE FROM code_symbols WHERE file_path = ?",
                (path,),
            )
            abs_path = project_root / path
            result.symbols_indexed += _index_single_code_file(
                conn,
                abs_path,
                project_root,
                seen_ref_ids,
            )

    # Process added files.
    for path in added:
        kind = current_files[path][1]
        if kind == "doc":
            abs_path = project_root / path
            d, c = _index_single_doc(conn, abs_path, docs_dir, ref_map)
            result.docs_indexed += d
            result.chunks_indexed += c
        elif kind == "code":
            abs_path = project_root / path
            result.symbols_indexed += _index_single_code_file(
                conn,
                abs_path,
                project_root,
                seen_ref_ids,
            )

    # Re-extract imports for the code files that moved, and rebuild the derived
    # depends_on edges. Skipping this is what made `reindex && lint` — the
    # documented loop — report a clean boundary over a real violation, because
    # every import rule reads an index frozen at the last FULL rebuild
    # (BDL-UX #142).
    _refresh_imports(
        project_root,
        conn,
        current_files,
        changed,
        added,
        deleted,
        manifests_moved=manifests_moved,
        aliases=aliases,
    )

    # Re-extract routes after code changes and update nodes.extra.
    _extract_and_store_routes(project_root, conn)

    # Write this run's files into file_index BEFORE anything derives ownership
    # from it, as the full path does (its step 3g): a node's files are read from
    # file_index, so rebuilding sync_state first left a file added under a node's
    # source with no pair and a deleted one with a pair (BDL-UX #348).
    _update_file_index(conn, current_files, changed, added, deleted)

    # Rebuild the test index and extra["tests"] (BDL-074 C1). Wholesale, like the
    # TO-BE space: a code file added or removed can change what a mirror names.
    # After file_index, because a test's imports resolve through it, and before
    # sync_state, because a test beside the code pairs with no document and
    # test_files is where the pairing learns which files those are (BDL-UX #349).
    tests = index_test_files(project_root, conn, code_files=code_paths(current_files))
    result.test_files_indexed = tests.total
    result.test_files_unplaced = tests.unplaced
    result.warnings.extend(tests.warnings)

    # Record which derived edges only tests import through (BDL-UX #338), after the
    # test index for the reason the full path gives: the edges were refreshed above,
    # before a new spec file was recorded as a test.
    from beadloom.graph.import_resolver import mark_test_edges

    mark_test_edges(conn)

    # Apply TO-BE precedence before sync pairing, as in a full build.
    conn.execute("DELETE FROM docs WHERE space = ?", (SPACE_TO_BE,))
    to_be = index_to_be_space(project_root, conn, spaces, selected=plans)
    result.docs_indexed += to_be.docs_indexed
    result.chunks_indexed += to_be.chunks_indexed

    # Rebuild sync_state (cheap full rebuild) using preserved baselines.
    conn.execute("DELETE FROM sync_state")
    _keep_displaced(conn, docs_dir_rel, current_files, old_pairs, plans)
    _build_initial_sync_state(
        conn,
        preserved_symbols=old_symbols or None,
        preserved_pairs=old_pairs or None,
    )

    # The document reader skips a plan that vanished after discovery. Carry
    # the preserved sync baselines into one full build before marking the
    # selection current, so any displaced manual returns with its chapters.
    if _indexed_plans(conn) != plans:
        conn.close()
        return reindex(project_root, docs_dir=docs_dir)

    # Re-baseline reference-doc surface hashes, preserving existing baselines
    # (BDL-057 Layer 2; advisory). Unlike sync_state this is NOT deleted first —
    # build_reference_state preserves the prior aggregate_hash so accrued surface
    # drift survives a routine incremental reindex.
    from beadloom.doc_sync.engine import build_reference_state

    build_reference_state(conn, project_root)

    # Rebuild FTS5 search index.
    from beadloom.context_oracle.search import populate_search_index

    populate_search_index(conn)

    # Clear persistent bundle cache (conservative invalidation).
    conn.execute("DELETE FROM bundle_cache")
    conn.commit()

    # Update meta.
    now = datetime.now(tz=timezone.utc).isoformat()
    set_meta(conn, "last_reindex_at", now)
    set_meta(conn, "beadloom_version", _beadloom_version())
    set_meta(conn, _TO_BE_SELECTION_KEY, selection)

    # Health snapshot.
    take_snapshot(conn)

    # #88: the incremental path never touches the graph (nodes/edges), so the
    # ReindexResult defaults of 0 would make the CLI print "Nodes: 0" on an
    # intact index. Populate the true live-DB totals (mirroring the
    # nothing_changed branch handled in services/cli.py).
    result.nodes_loaded = conn.execute("SELECT count(*) FROM nodes").fetchone()[0]
    result.edges_loaded = conn.execute("SELECT count(*) FROM edges").fetchone()[0]

    # #112: symbols_indexed accumulated only the per-run delta (re-indexed
    # changed/added code files), so a docs-only incremental run reported
    # "Symbols: 0" even on an intact index. Mirror the #88 nodes/edges
    # backfill: report the true live-DB symbol total.
    result.symbols_indexed = conn.execute("SELECT count(*) FROM code_symbols").fetchone()[0]

    conn.close()
    return result


def _refresh_imports(
    project_root: Path,
    conn: sqlite3.Connection,
    current_files: dict[str, tuple[str, str]],
    changed: Iterable[str],
    added: Iterable[str],
    deleted: Iterable[str],
    *,
    manifests_moved: bool,
    aliases: Sequence[tuple[str, str]],
) -> None:
    """Re-extract imports for the code files this run touched.

    Docs and graph YAML carry no imports, so only ``kind == "code"`` entries are
    passed on. When no code file moved and no manifest an import is resolved
    through changed, the import graph is already current and nothing is rebuilt;
    a manifest change alone re-resolves every stored import without re-reading
    a file, since what a file imports does not depend on a manifest.
    """
    from beadloom.graph.import_resolver import reindex_file_imports

    touched = [p for p in (*changed, *added) if current_files.get(p, ("", ""))[1] == "code"]
    removed = [p for p in deleted if p not in current_files]
    if not touched and not removed and not manifests_moved:
        return

    reindex_file_imports(project_root, conn, touched=touched, removed=removed, aliases=aliases)
