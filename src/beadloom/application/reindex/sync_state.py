# beadloom:domain=application
# beadloom:feature=reindex
"""Reindex sync-state baselining: snapshot and rebuild the sync_state table.

This module owns the two-phase doc-code sync baselines across a reindex: it
snapshots the prior ``sync_state`` (symbols hashes + per-pair edit/code hashes)
before the table is dropped, then rebuilds ``sync_state`` afterwards, preserving
those baselines so :func:`~beadloom.doc_sync.engine.check_sync` can still detect
symbol drift and code drift relative to the last doc edit.

It also records each baseline's PROVENANCE (the BASELINE_* constants), because a
baseline invented by a rebuild and one inherited from an earlier generation are
worth different things and used to be indistinguishable (BDL-UX #175).
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from beadloom.application.reindex.indexing import _DOCS_DIR_KEY
from beadloom.application.reindex.models import _SyncPairSnapshot
from beadloom.infrastructure.db import get_meta, is_missing_table_error
from beadloom.infrastructure.doc_roots import SPACE_TO_BE

if TYPE_CHECKING:
    from collections.abc import Collection
    from pathlib import PurePath

_DISPLACED = "displaced_sync_pairs"


def _snapshot_sync_baselines(
    conn: sqlite3.Connection,
    *,
    docs_dir: PurePath | None = None,
) -> tuple[dict[str, str], dict[tuple[str, str], _SyncPairSnapshot]]:
    """Snapshot sync_state data before table drop.

    Returns
    -------
    tuple[dict[str, str], dict[tuple[str, str], _SyncPairSnapshot]]
        ``(symbols_by_ref, pair_snapshots)`` where:
        - *symbols_by_ref* maps ``ref_id -> symbols_hash`` for symbol drift detection
        - *pair_snapshots* maps ``(doc_path, code_path) -> _SyncPairSnapshot``
          preserving two-phase sync data across reindex
    """
    try:
        # A live pair stores only the path relative to the old documentation
        # directory. Check its identity before a rebuild can relabel the pair
        # under the new directory, even when a plan hides it on that first run.
        if docs_dir is not None and get_meta(conn, _DOCS_DIR_KEY) != docs_dir.as_posix():
            return {}, {}
        rows = conn.execute("SELECT * FROM sync_state").fetchall()
    except sqlite3.OperationalError as exc:  # sync_state may not exist on first run
        if is_missing_table_error(exc):
            return {}, {}
        raise

    symbols: dict[str, str] = {}
    pairs: dict[tuple[str, str], _SyncPairSnapshot] = {}
    if docs_dir is not None and (saved := get_meta(conn, _DISPLACED)):
        root, hidden = json.loads(saved)
        if root == docs_dir.as_posix():
            for doc, code, snapshot in hidden:
                pairs[doc, code] = _SyncPairSnapshot(**snapshot)
    for row in rows:
        sym_hash: str = row["symbols_hash"] or ""
        if sym_hash:
            symbols[row["ref_id"]] = sym_hash
        # sqlite3.Row `in` checks values not keys; use .keys()
        has_edit_col = "doc_hash_at_last_edit" in row.keys()  # noqa: SIM118
        edit_hash: str = row["doc_hash_at_last_edit"] if has_edit_col else ""
        provenance: str = row["baseline_source"] or ""
        # Every pair is snapshotted, not only those with an edit hash: the
        # PROVENANCE must survive the drop even when there is no two-phase data,
        # otherwise a rebuilt (fabricated) baseline comes back indistinguishable
        # from one that was actually earned.
        columns = set(row.keys())
        pairs[(row["doc_path"], row["code_path"])] = _SyncPairSnapshot(
            doc_hash_at_last_edit=edit_hash,
            code_hash_at_sync=row["code_hash_at_sync"],
            baseline_source=provenance,
            file_symbols_hash=(row["file_symbols_hash"] or "")
            if "file_symbols_hash" in columns
            else "",
            file_symbols=(row["file_symbols"] or "") if "file_symbols" in columns else "",
            symbols_hash=sym_hash,
            doc_hash_at_sync=row["doc_hash_at_sync"] or "",
            ref_id=row["ref_id"],
        )
    return symbols, pairs


def _keeps_the_code_baseline(snapshot: _SyncPairSnapshot, doc_hash: str) -> bool:
    """Whether the pair's recorded code baseline survives this rebuild (two-phase sync).

    It does when the document has not moved since the baseline was recorded: the code
    then still has to be judged against what the document last described. The document's
    recorded hash is its last edit where a check wrote one, and otherwise the hash the
    baseline was built with. Reading the last edit alone took the code on disk as the new
    baseline for every pair no check had read, so the first check judged an edit made since
    the build against itself and read ``ok`` where a second run read ``stale`` (BDL-UX #373).
    """
    recorded = snapshot.doc_hash_at_last_edit or snapshot.doc_hash_at_sync
    return bool(recorded) and recorded == doc_hash


def _baseline_provenance(snapshot: _SyncPairSnapshot | None) -> str:
    """Where this pair's baseline came from — see the BASELINE_* constants.

    A missing snapshot means the pair had no baseline before this build, so the
    hashes just written ARE the current tree. An existing one is carried
    verbatim (never promoted): ``index_build`` that survives a reindex is still
    ``index_build``, because a fabricated baseline does not become earned by
    being copied. A pre-provenance row (``''``) reads as ``carried`` — it
    genuinely came from an earlier generation, it was simply written before
    provenance was recorded.
    """
    from beadloom.doc_sync.engine import (
        BASELINE_SOURCE_CARRIED,
        BASELINE_SOURCE_INDEX_BUILD,
    )

    if snapshot is None:
        return BASELINE_SOURCE_INDEX_BUILD
    return snapshot.baseline_source or BASELINE_SOURCE_CARRIED


def _carried_symbols_hash(
    ref_id: str,
    snapshot: _SyncPairSnapshot | None,
    preserved_symbols: dict[str, str] | None,
) -> str:
    """The node-level symbol baseline this pair carries into the rebuild, ``""`` if none.

    The pair's own, when the earlier generation recorded one: the pairs of one node
    can hold two values after an attestation that withheld the carry (BDL-UX #372).
    The node's otherwise, for a pair the earlier generation did not have.
    """
    if snapshot is not None and snapshot.symbols_hash:
        return snapshot.symbols_hash
    return (preserved_symbols or {}).get(ref_id, "")


def _current_symbols_hash(conn: sqlite3.Connection, ref_id: str, cache: dict[str, str]) -> str:
    """The node's symbol surface in the tree just indexed, computed once per node."""
    from beadloom.doc_sync.engine import _compute_symbols_hash

    if ref_id not in cache:
        cache[ref_id] = _compute_symbols_hash(conn, ref_id)
    return cache[ref_id]


def _file_facts(
    conn: sqlite3.Connection,
    ref_id: str,
    code_path: str,
    snapshot: _SyncPairSnapshot | None,
    *,
    in_drift: bool,
) -> tuple[str, str]:
    """The pair's ``(file_symbols_hash, file_symbols)`` after a rebuild.

    Carried when the earlier generation recorded either, so a recorded empty
    surface (``[]`` with no hash) survives the rebuild as recorded (BDL-UX #346).
    Left unrecorded while the node is in drift, for the reason in
    :func:`_build_initial_sync_state`; computed from the tree otherwise.
    """
    from beadloom.doc_sync.engine import _compute_symbols_hash
    from beadloom.doc_sync.symbol_surface import NOT_RECORDED, file_surface, record

    if snapshot is not None and (snapshot.file_symbols_hash or snapshot.file_symbols):
        return snapshot.file_symbols_hash, snapshot.file_symbols
    if in_drift:
        return "", NOT_RECORDED
    return (
        _compute_symbols_hash(conn, ref_id, file_path=code_path),
        record(file_surface(conn, ref_id, code_path)),
    )


def _keep_displaced(
    conn: sqlite3.Connection,
    docs_dir: PurePath,
    files: dict[str, tuple[str, str]],
    snapshots: dict[tuple[str, str], _SyncPairSnapshot],
    plans: Collection[str] | None = None,
) -> None:
    """Keep hidden manuals out of live sync results without losing their attestations.

    A plan can also disappear between discovery and indexing. In that case
    neither document owns the key until the next rebuild restores the manual.
    Retain only surviving files, in the same transaction as the live pairs.
    """
    if plans is None:
        plans = {r[0] for r in conn.execute("SELECT path FROM docs WHERE space=?", (SPACE_TO_BE,))}
    hidden = [
        (doc, code, asdict(snapshot))
        for (doc, code), snapshot in snapshots.items()
        if doc in plans and (docs_dir / doc).as_posix() in files and code in files
    ]
    conn.execute("DELETE FROM meta WHERE key=?", (_DISPLACED,))
    if hidden:
        conn.execute(
            "INSERT INTO meta(key,value) VALUES (?,?)",
            (_DISPLACED, json.dumps((docs_dir.as_posix(), hidden))),
        )


def _build_initial_sync_state(
    conn: sqlite3.Connection,
    *,
    preserved_symbols: dict[str, str] | None = None,
    preserved_pairs: dict[tuple[str, str], _SyncPairSnapshot] | None = None,
) -> None:
    """Populate sync_state table from docs and code_symbols with shared ref_ids.

    Parameters
    ----------
    preserved_symbols:
        Optional mapping of ``ref_id → symbols_hash`` from a previous sync
        state.  When provided, the old hash is kept so that
        :func:`~beadloom.doc_sync.engine.check_sync` can detect symbol drift
        (new/removed public symbols since the last time docs were marked
        synced).  When *None* (default), a fresh hash is computed — used on
        first full reindex to establish a baseline.
    preserved_pairs:
        Optional mapping of ``(doc_path, code_path) → _SyncPairSnapshot``
        from a previous sync state.  When provided, ``doc_hash_at_last_edit``
        is preserved across reindex so that two-phase sync detection can
        identify docs that haven't been updated since code changed.
        If the doc hasn't been edited since the last known edit, the old
        ``code_hash_at_sync`` baseline is also preserved (not reset to
        current) so that :func:`~beadloom.doc_sync.engine.check_sync` can
        detect code drift relative to the last doc edit.
    """
    from beadloom.doc_sync.engine import build_sync_state

    now = datetime.now(tz=timezone.utc).isoformat()
    pairs = build_sync_state(conn)
    # Each node's surface in the tree, computed once per node rather than once per pair.
    current_by_ref: dict[str, str] = {}
    for pair in pairs:
        pair_key = (pair.doc_path, pair.code_path)
        snapshot = (preserved_pairs or {}).get(pair_key)
        if snapshot and snapshot.ref_id and snapshot.ref_id != pair.ref_id:
            snapshot = None

        # Two-phase sync: a document unchanged since the baseline was recorded keeps
        # the old code baseline, so check_sync can detect code drift since then.
        if snapshot is not None and _keeps_the_code_baseline(snapshot, pair.doc_hash):
            effective_code_hash = snapshot.code_hash_at_sync
        else:
            effective_code_hash = pair.code_hash

        conn.execute(
            "INSERT OR IGNORE INTO sync_state "
            "(doc_path, code_path, ref_id, code_hash_at_sync, doc_hash_at_sync, "
            "synced_at, status, baseline_source) VALUES (?, ?, ?, ?, ?, ?, 'ok', ?)",
            (
                pair.doc_path,
                pair.code_path,
                pair.ref_id,
                effective_code_hash,
                pair.doc_hash,
                now,
                _baseline_provenance(snapshot),
            ),
        )
        # Preserve the pair's old symbols hash to detect drift, or compute a fresh baseline.
        carried = _carried_symbols_hash(pair.ref_id, snapshot, preserved_symbols)
        current = _current_symbols_hash(conn, pair.ref_id, current_by_ref)
        symbols_hash = carried or current

        # The per-FILE baseline may never CONTRADICT the node one. A carried node
        # hash that no longer matches the tree beside a file hash computed from
        # that same tree states two incompatible things — something under this
        # node moved, and no file moved — and the second one silently wins
        # (BDL-UX #175, reached from a new side). So the file fact is written
        # only when the node is NOT in drift, where "no file moved" is what the
        # index already says and recording it adds no claim. A node that IS in
        # drift keeps an empty file fact, which leaves the node-level answer
        # standing until the drift is attested.
        file_symbols_hash, file_symbols = _file_facts(
            conn,
            pair.ref_id,
            pair.code_path,
            snapshot,
            in_drift=bool(carried) and carried != current,
        )

        # Preserve doc_hash_at_last_edit from previous state.
        doc_hash_at_last_edit = snapshot.doc_hash_at_last_edit if snapshot else ""

        conn.execute(
            "UPDATE sync_state SET symbols_hash = ?, file_symbols_hash = ?, "
            "file_symbols = ?, doc_hash_at_last_edit = ? "
            "WHERE doc_path = ? AND code_path = ?",
            (
                symbols_hash,
                file_symbols_hash,
                file_symbols,
                doc_hash_at_last_edit,
                pair.doc_path,
                pair.code_path,
            ),
        )
    conn.commit()
