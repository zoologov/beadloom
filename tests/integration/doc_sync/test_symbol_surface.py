"""A code file's annotated symbol surface, read out of an index (BDL-UX #346).

The reading half of ``doc_sync/symbol_surface.py``: what a file declares under a node,
asked of ``code_symbols`` in an index written by hand. The recorded form and the words
for a move are data and are covered in ``tests/unit/doc_sync/test_symbol_surface.py``.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from beadloom.doc_sync.symbol_surface import annotated_symbols, file_surface
from beadloom.infrastructure.db import create_schema, open_db

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path


@pytest.fixture()
def conn(tmp_path: Path) -> sqlite3.Connection:
    c = open_db(tmp_path / "surface.db")
    create_schema(c)
    rows = [
        ("src/model.ts", "onTarget", "function", "entities-metric"),
        ("src/model.ts", "Metric", "type", "entities-metric"),
        ("src/other.ts", "helper", "function", "elsewhere"),
    ]
    for path, name, kind, ref in rows:
        c.execute(
            "INSERT INTO code_symbols "
            "(file_path, symbol_name, kind, line_start, line_end, annotations, file_hash) "
            "VALUES (?, ?, ?, 1, 2, ?, 'h')",
            (path, name, kind, json.dumps({"component": ref})),
        )
    c.commit()
    return c


class TestWhatAFileDeclares:
    def test_the_surface_is_the_files_symbols_under_the_node_in_name_order(
        self, conn: sqlite3.Connection
    ) -> None:
        assert file_surface(conn, "entities-metric", "src/model.ts") == (
            ("Metric", "type"),
            ("onTarget", "function"),
        )

    def test_a_file_with_no_symbol_under_the_node_has_an_empty_surface(
        self, conn: sqlite3.Connection
    ) -> None:
        assert file_surface(conn, "entities-metric", "src/index.ts") == ()
        assert file_surface(conn, "entities-metric", "src/other.ts") == ()

    def test_the_node_form_reads_every_file_of_the_node(self, conn: sqlite3.Connection) -> None:
        assert [row[0] for row in annotated_symbols(conn, "entities-metric")] == [
            "src/model.ts",
            "src/model.ts",
        ]
