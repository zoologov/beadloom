"""``symbols_changed`` names what moved, and an unchanged file reads sibling (BDL-UX #346).

Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the monorepo fixture: one new
exported function made three pairs of a node ``stale (symbols_changed)``, two of them
about files that did not change, and no row named the symbol. The two unchanged files
hold no annotated symbol of the node, so their per-file fact was stored as ``''`` — the
value that means "never recorded" — and the node-level verdict stood for them.

The index here is written by hand, as the engine reads it, and the baseline is recorded
by the engine's own attestation, so what is under test is what an attestation records
and what a later check reads back from it.
"""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

import pytest

from beadloom.doc_sync.engine import (
    BLOCKING_STATUSES,
    REASON_SIBLING_SYMBOLS_CHANGED,
    REASON_SYMBOLS_CHANGED,
    STATUS_STALE,
    STATUS_UNVERIFIED,
    attest_ref,
    check_sync,
)
from beadloom.infrastructure.db import create_schema, ensure_schema_migrations, open_db

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

REF = "entities-metric"
DOC = "entities-metric.md"
MODEL = "src/metric/model.ts"
INDEX = "src/metric/index.ts"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def _write(project: Path, rel: str, text: str) -> None:
    path = project / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _symbol(conn: sqlite3.Connection, path: str, name: str, kind: str = "function") -> None:
    conn.execute(
        "INSERT INTO code_symbols "
        "(file_path, symbol_name, kind, line_start, line_end, annotations, file_hash) "
        "VALUES (?, ?, ?, 1, 2, ?, 'h')",
        (path, name, kind, json.dumps({"component": REF})),
    )


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    root = tmp_path / "proj"
    (root / ".beadloom").mkdir(parents=True)
    return root


@pytest.fixture()
def conn(project: Path) -> sqlite3.Connection:
    """One node, one document, two files: a model with symbols and an index with none.

    The index re-exports the model, so it carries the node's annotation and declares no
    symbol of its own — the shape of `index.ts` in the monorepo fixture's metric entity.
    """
    c = open_db(project / ".beadloom" / "beadloom.db")
    create_schema(c)
    doc = "# Metric\n\n- `onTarget`: whether the value meets its target.\n"
    _write(project, f"docs/{DOC}", doc)
    _write(project, MODEL, "// model\nexport function onTarget() {}\n")
    _write(project, INDEX, "// index\nexport { onTarget } from './model'\n")
    c.execute("INSERT INTO nodes (ref_id, kind, summary) VALUES (?, 'component', 'm')", (REF,))
    _symbol(c, MODEL, "onTarget")
    for code_path in (MODEL, INDEX):
        c.execute(
            "INSERT INTO sync_state (doc_path, code_path, ref_id, code_hash_at_sync, "
            "doc_hash_at_sync, synced_at, status, baseline_source) "
            "VALUES (?, ?, ?, ?, ?, '2026-10-20', 'ok', 'attested')",
            (
                DOC,
                code_path,
                REF,
                _sha((project / code_path).read_text(encoding="utf-8")),
                _sha(doc),
            ),
        )
    c.commit()
    attest_ref(c, REF, project)
    return c


def _gain_under(conn: sqlite3.Connection) -> None:
    """The model gains an exported function; the code hash is absorbed, as a reindex does."""
    _symbol(conn, MODEL, "under")
    conn.commit()


def _by_path(conn: sqlite3.Connection, project: Path) -> dict[str, dict[str, object]]:
    return {str(r["code_path"]): r for r in check_sync(conn, project) if r.get("code_path")}


class TestThePairWhoseFileMovedNamesTheSymbols:
    def test_an_added_symbol_is_named_in_the_details(
        self, conn: sqlite3.Connection, project: Path
    ) -> None:
        _gain_under(conn)
        model = _by_path(conn, project)[MODEL]
        assert (model["status"], model["reason"]) == (STATUS_STALE, REASON_SYMBOLS_CHANGED)
        assert model["details"] == "added under"

    def test_a_removed_symbol_is_named_in_the_details(
        self, conn: sqlite3.Connection, project: Path
    ) -> None:
        conn.execute("DELETE FROM code_symbols WHERE symbol_name = 'onTarget'")
        _symbol(conn, MODEL, "meets")
        conn.commit()
        assert _by_path(conn, project)[MODEL]["details"] == "added meets; removed onTarget"


class TestAnUnchangedFileReadsSibling:
    """The finding-set move: on the S3 version the index pair read `stale`, and blocked."""

    def test_a_file_with_no_symbol_of_its_own_reads_sibling_and_names_the_mover(
        self, conn: sqlite3.Connection, project: Path
    ) -> None:
        _gain_under(conn)
        index = _by_path(conn, project)[INDEX]
        assert (index["status"], index["reason"]) == (
            STATUS_UNVERIFIED,
            REASON_SIBLING_SYMBOLS_CHANGED,
        )
        assert index["details"] == "model.ts"

    def test_only_the_pair_whose_file_moved_blocks(
        self, conn: sqlite3.Connection, project: Path
    ) -> None:
        _gain_under(conn)
        blocking = sorted(
            path
            for path, row in _by_path(conn, project).items()
            if row["status"] in BLOCKING_STATUSES
        )
        assert blocking == [MODEL]

    def test_a_recorded_empty_file_that_gains_a_symbol_is_stale_and_names_it(
        self, conn: sqlite3.Connection, project: Path
    ) -> None:
        _symbol(conn, INDEX, "metricOf")
        conn.commit()
        rows = _by_path(conn, project)
        assert (rows[INDEX]["status"], rows[INDEX]["details"]) == (STATUS_STALE, "added metricOf")
        assert rows[MODEL]["status"] == STATUS_UNVERIFIED
        assert rows[MODEL]["details"] == "index.ts"

    def test_a_row_that_recorded_nothing_keeps_the_node_level_verdict(
        self, conn: sqlite3.Connection, project: Path
    ) -> None:
        """A row from before the per-file facts existed still reports stale, not quieter."""
        conn.execute(
            "UPDATE sync_state SET file_symbols_hash = '', file_symbols = '' WHERE code_path = ?",
            (INDEX,),
        )
        _gain_under(conn)
        index = _by_path(conn, project)[INDEX]
        assert (index["status"], index["reason"]) == (STATUS_STALE, REASON_SYMBOLS_CHANGED)
        assert "details" not in index

    def test_attesting_the_moved_pair_clears_the_node(
        self, conn: sqlite3.Connection, project: Path
    ) -> None:
        _gain_under(conn)
        attest_ref(conn, REF, project, scope=[(DOC, MODEL)])
        assert {str(r["status"]) for r in _by_path(conn, project).values()} == {"ok"}


class TestTheBaselineRecordsTheSurface:
    def test_attestation_records_each_files_own_surface(self, conn: sqlite3.Connection) -> None:
        stored = {
            str(r["code_path"]): str(r["file_symbols"])
            for r in conn.execute("SELECT code_path, file_symbols FROM sync_state")
        }
        assert json.loads(stored[MODEL]) == [["onTarget", "function"]]
        assert json.loads(stored[INDEX]) == []

    def test_migration_adds_the_column_to_an_older_index(self, project: Path) -> None:
        older = open_db(project / ".beadloom" / "older.db")
        create_schema(older)
        older.execute("ALTER TABLE sync_state DROP COLUMN file_symbols")
        older.commit()
        ensure_schema_migrations(older)
        columns = {r["name"] for r in older.execute("PRAGMA table_info(sync_state)")}
        assert "file_symbols" in columns
