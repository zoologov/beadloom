"""The ``language_count`` fact names languages as the index names them (BDL-UX #377).

``beadloom-ywff``. The fact read a mapping of its own: an ES module and a Vue file counted no
language, and a ``.cc`` file counted C++ although the index reads no ``.cc`` file. The rows
below are written straight into ``code_symbols``, so no grammar is needed to read them.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.doc_sync.audit import FactRegistry
from beadloom.infrastructure.db import create_schema, open_db

if TYPE_CHECKING:
    from pathlib import Path


def test_an_es_module_and_a_vue_file_count_and_a_file_the_index_does_not_read_does_not(
    tmp_path: Path,
) -> None:
    (tmp_path / ".beadloom").mkdir()
    conn = open_db(tmp_path / ".beadloom" / "beadloom.db")
    create_schema(conn)
    for path in ("src/core.py", "src/build.mjs", "src/Panel.vue", "src/legacy.cc"):
        conn.execute(
            "INSERT INTO code_symbols "
            "(file_path, symbol_name, kind, line_start, line_end, file_hash) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (path, "f", "function", 1, 2, "h"),
        )
    conn.commit()

    facts = FactRegistry().collect(tmp_path, conn)

    assert facts["language_count"].value == 3  # Python, JavaScript, Vue
