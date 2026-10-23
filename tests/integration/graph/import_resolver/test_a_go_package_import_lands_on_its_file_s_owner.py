"""A Go package import is attributed by the one ownership rule (BDL-UX #383).

``beadloom-4epc``, the major of the third ``beadloom-law7`` run. ``resolve_go_import`` asked
``infrastructure/repository.get_owning_ref_id`` for the owner of the package's first non-test
file, the most specific source alone, while the importing side of every edge and every other
resolver ask ``FileOwnership.owner_of``. On the probe's project, with ``berths.go`` annotated
to ``anchor``, one file had two owners: ``anchor -> ledger`` and ``ledger -> berths``.

The resolver's answer and the run's read count are asserted here; the edges are the
scenario's (``a_go_package_import_lands_on_its_file_s_owner.feature``). The first and the
last case were red on ``5129ab73`` by assertion, the second by ``TypeError`` (no ``owners``).
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from beadloom.application.reindex import reindex
from beadloom.graph.go_modules import GoModules
from beadloom.graph.import_resolver import index_imports, resolve_go_import
from beadloom.infrastructure.db import open_db
from beadloom.infrastructure.file_owner import FileOwnership
from tests.support import annotated_go_package_fixture as fixture

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Callable
    from pathlib import Path

pytest.importorskip("tree_sitter_go")

#: A statement that reads every node's source: what each per-import owner lookup issued.
_EVERY_SOURCE = re.compile(r"SELECT ref_id, source FROM nodes(?! WHERE source = \?)")
#: The reads of every source one import run makes whatever its imports (the read-once bound
#: of ``test_the_owners_are_read_once_per_run.py``).
_READS_PER_RUN = 3


def _indexed(tmp_path: Path) -> tuple[Path, sqlite3.Connection]:
    root = fixture.go_package_checkout(tmp_path, annotated=True)
    reindex(root)
    return root, open_db(root / ".beadloom" / "beadloom.db")


def _resolve(root: Path, conn: sqlite3.Connection, **owners: FileOwnership) -> str | None:
    return resolve_go_import(
        fixture.PACKAGE_IMPORT,
        fixture.IMPORTER_FILE,
        root,
        conn,
        GoModules(root),
        **owners,
    )


def test_the_package_lands_on_the_owner_of_its_annotated_file(tmp_path: Path) -> None:
    root, conn = _indexed(tmp_path)
    try:
        owner = _resolve(root, conn)
        file_owner = FileOwnership.read(conn).owner_of(fixture.FILE)
    finally:
        conn.close()

    assert file_owner == fixture.ANNOTATED
    assert owner == file_owner


def test_the_runs_table_is_the_one_asked(tmp_path: Path) -> None:
    root, conn = _indexed(tmp_path)
    try:
        table = FileOwnership.read(conn)
        owner = _resolve(root, conn, owners=table)
    finally:
        conn.close()

    assert owner == table.owner_of(fixture.FILE) == fixture.ANNOTATED


def test_a_go_import_run_reads_the_sources_a_fixed_number_of_times(tmp_path: Path) -> None:
    root, conn = _indexed(tmp_path)
    try:
        reads = _reads_of_every_source(conn, lambda: index_imports(root, conn))
    finally:
        conn.close()

    assert reads <= _READS_PER_RUN, f"{reads} reads of every source"


def _reads_of_every_source(conn: sqlite3.Connection, run: Callable[[], object]) -> int:
    statements: list[str] = []
    conn.set_trace_callback(statements.append)
    try:
        run()
    finally:
        conn.set_trace_callback(None)
    return sum(1 for statement in statements if _EVERY_SOURCE.search(statement))
