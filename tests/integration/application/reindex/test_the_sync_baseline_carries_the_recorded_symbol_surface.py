"""A reindex carries each pair's recorded symbol surface, the empty one included (BDL-UX #346).

``sync_state.file_symbols`` records a pair's own file surface as a list, so a verdict can
name the symbols that moved and a file that declares no symbol of the node records ``[]``
rather than the ``''`` that means "never recorded". ``_build_initial_sync_state`` must
carry it under the rule the file hash is carried under, or a rebuild between the
attestation and the check would turn a recorded empty surface back into an unrecorded
one and the unchanged file would read ``stale`` again — the measured defect, one layer
down.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from beadloom.doc_sync.engine import _compute_symbols_hash
from beadloom.infrastructure.db import create_schema, open_db
from tests.support.one_node_two_files import move_alpha_symbols, one_node_two_files

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    proj = tmp_path / "proj"
    (proj / "docs").mkdir(parents=True)
    (proj / "src").mkdir(parents=True)
    (proj / ".beadloom").mkdir(parents=True)
    return proj


@pytest.fixture()
def conn(project: Path) -> sqlite3.Connection:
    c = open_db(project / ".beadloom" / "test.db")
    create_schema(c)
    return c


def _surfaces(conn: sqlite3.Connection) -> dict[str, str]:
    return {
        str(r["code_path"]): str(r["file_symbols"] or "")
        for r in conn.execute("SELECT code_path, file_symbols FROM sync_state")
    }


def test_a_first_build_records_each_files_own_surface(
    conn: sqlite3.Connection, project: Path
) -> None:
    from beadloom.application.reindex import _build_initial_sync_state

    one_node_two_files(conn, project)
    _build_initial_sync_state(conn)
    assert {path: json.loads(text) for path, text in _surfaces(conn).items()} == {
        "src/alpha.py": [["alpha", "function"]],
        "src/beta.py": [["beta", "function"]],
    }


def test_a_recorded_empty_surface_is_carried_while_the_node_is_in_drift(
    conn: sqlite3.Connection, project: Path
) -> None:
    from beadloom.application.reindex import _build_initial_sync_state, _SyncPairSnapshot

    one_node_two_files(conn, project)
    node_hash = _compute_symbols_hash(conn, "D1")
    move_alpha_symbols(conn, project)
    _build_initial_sync_state(
        conn,
        preserved_symbols={"D1": node_hash},
        preserved_pairs={
            ("readme.md", "src/beta.py"): _SyncPairSnapshot(
                doc_hash_at_last_edit="",
                code_hash_at_sync="",
                baseline_source="attested",
                file_symbols="[]",
            )
        },
    )
    assert _surfaces(conn) == {"src/alpha.py": "", "src/beta.py": "[]"}
