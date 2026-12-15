"""One import run reads the nodes' sources once, not once per import (BDL-UX #342).

``beadloom-swov``, the S4R verdict's Minor 3 on ``beadloom-kela``. ``get_file_owner`` read
every node and the file's annotations on each call; a full reindex of this repository made
4446 such calls and its time rose from about 9.75 s to about 11.9 s. The resolver now asks
an ownership table built once per run. Counted here as the statements that read every
node's source while one run of the import index works, over the monorepo fixture with a
module annotated to another node, so the owners the table answers are the ones kela's
edges test pins.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from beadloom.application.reindex import reindex
from beadloom.graph.import_resolver import index_imports, reindex_file_imports
from beadloom.infrastructure.db import open_db
from tests.support import annotated_module_fixture as fixture

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Callable
    from pathlib import Path

#: A statement that reads every node's source: what each ownership lookup used to issue.
_EVERY_SOURCE = re.compile(r"SELECT ref_id, source FROM nodes(?! WHERE source = \?)")
#: The reads of every source one run makes whatever its imports: the two ownership tables
#: (one for the imports, one for the edges they make) and the cross-import facts' one read.
_READS_PER_RUN = 3


def _reads_of_every_source(conn: sqlite3.Connection, run: Callable[[], object]) -> int:
    statements: list[str] = []
    conn.set_trace_callback(statements.append)
    try:
        run()
    finally:
        conn.set_trace_callback(None)
    return sum(1 for statement in statements if _EVERY_SOURCE.search(statement))


def _indexed(tmp_path: Path) -> tuple[Path, sqlite3.Connection]:
    root = fixture.annotated_module_checkout(tmp_path)
    reindex(root)
    return root, open_db(root / ".beadloom" / "beadloom.db")


def test_a_full_import_run_reads_the_sources_a_fixed_number_of_times(
    tmp_path: Path,
) -> None:
    root, conn = _indexed(tmp_path)
    try:
        imports = conn.execute("SELECT count(*) FROM code_imports").fetchone()[0]
        reads = _reads_of_every_source(conn, lambda: index_imports(root, conn))
    finally:
        conn.close()

    assert imports > _READS_PER_RUN * 5, imports
    assert reads <= _READS_PER_RUN, f"{reads} reads of every source for {imports} imports"


def test_an_incremental_import_run_reads_the_sources_a_fixed_number_of_times(
    tmp_path: Path,
) -> None:
    root, conn = _indexed(tmp_path)
    try:
        reads = _reads_of_every_source(
            conn, lambda: reindex_file_imports(root, conn, touched=[fixture.MODULE], removed=[])
        )
    finally:
        conn.close()

    assert reads <= _READS_PER_RUN, f"{reads} reads of every source"


def test_the_table_read_from_the_index_answers_the_annotations_owner(tmp_path: Path) -> None:
    # Imported here so the two counts above stay red by assertion on a tree without it.
    from beadloom.infrastructure.file_owner import FileOwnership

    _root, conn = _indexed(tmp_path)
    try:
        table = FileOwnership.read(conn)
    finally:
        conn.close()

    assert table.owner_of(fixture.MODULE) == fixture.ANNOTATED
    assert table.claims[fixture.MODULE].source_owner == fixture.DIRECTORY
    assert table.owner_of("backend/src/digest/sections.py") == "digest"
    assert fixture.DIRECTORY in table.parts[fixture.SIBLING_CONTAINER]
