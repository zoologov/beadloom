"""The index hashes a file's bytes as stored, into every table a pair's baseline is read from.

BDL-083 S4, BDL-UX #370, ``beadloom-tvap``. A pair's baselines come from three tables:
``file_index`` for a module reached through its node's ``source``, ``code_symbols`` for an
annotated module, and ``docs`` for the document. Before the fix the first held the sha256 of
the bytes and the other two the sha256 of the text ``read_text()`` returns after newline
translation, so the three disagreed about one CRLF file, and the freshness check agreed with
two of them. By the owner's ruling of 2026-10-21 every one of them is the digest of the bytes,
from one function, on the full path and on the incremental one.

Every state is produced through the real pipeline over :mod:`tests.support.crlf_project`.
"""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

from beadloom.application.reindex import incremental_reindex, reindex
from beadloom.infrastructure.db import open_db
from tests.support import crlf_project as project

if TYPE_CHECKING:
    from pathlib import Path


def _bytes_digest(root: Path, rel: str) -> str:
    return hashlib.sha256((root / rel).read_bytes()).hexdigest()


def _stored(root: Path) -> dict[str, str]:
    """Each table's hash of each file, keyed ``<table>:<path>``."""
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        stored = {
            f"file_index:{row['path']}": str(row["hash"])
            for row in conn.execute(
                "SELECT path, hash FROM file_index WHERE path NOT LIKE '\\_\\_%' ESCAPE '\\'"
            )
        }
        stored.update(
            (f"code_symbols:{row['file_path']}", str(row["file_hash"]))
            for row in conn.execute("SELECT DISTINCT file_path, file_hash FROM code_symbols")
        )
        stored.update(
            (f"docs:docs/{row['path']}", str(row["hash"]))
            for row in conn.execute("SELECT path, hash FROM docs")
        )
        for row in conn.execute(
            "SELECT doc_path, code_path, code_hash_at_sync, doc_hash_at_sync FROM sync_state"
        ):
            stored[f"sync_state.code:{row['code_path']}"] = str(row["code_hash_at_sync"])
            stored[f"sync_state.doc:docs/{row['doc_path']}"] = str(row["doc_hash_at_sync"])
        return stored
    finally:
        conn.close()


def _expected(root: Path) -> dict[str, str]:
    """What every table holds when each file's hash is the digest of its bytes."""
    doc, annotated, unannotated = (
        _bytes_digest(root, rel)
        for rel in (project.DOC_FILE, project.ANNOTATED, project.UNANNOTATED)
    )
    return {
        f"file_index:{project.DOC_FILE}": doc,
        f"file_index:{project.ANNOTATED}": annotated,
        f"file_index:{project.UNANNOTATED}": unannotated,
        f"code_symbols:{project.ANNOTATED}": annotated,
        f"code_symbols:{project.UNANNOTATED}": unannotated,
        f"docs:{project.DOC_FILE}": doc,
        f"sync_state.code:{project.ANNOTATED}": annotated,
        f"sync_state.code:{project.UNANNOTATED}": unannotated,
        f"sync_state.doc:{project.DOC_FILE}": doc,
    }


def _the_files_hashes(stored: dict[str, str]) -> dict[str, str]:
    return {key: value for key, value in stored.items() if key.split(":", 1)[1] in project.FILES}


def test_a_full_reindex_stores_the_digest_of_the_bytes_in_every_table(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    reindex(root)
    assert _the_files_hashes(_stored(root)) == _expected(root)


def test_an_incremental_reindex_stores_the_digest_of_the_bytes_in_every_table(
    tmp_path: Path,
) -> None:
    root = project.build(tmp_path / "proj")
    reindex(root)
    for rel in project.FILES:
        path = root / rel
        path.write_bytes(project.to_crlf(path.read_bytes() + b"\n# edited\n"))
    incremental_reindex(root)
    stored = _the_files_hashes(_stored(root))
    expected = _expected(root)
    # The pairs' baselines are the ones a check had recorded before the edit, by design; this
    # test is about what the index read, so the baselines are compared only on the full path.
    assert {k: v for k, v in stored.items() if not k.startswith("sync_state")} == {
        k: v for k, v in expected.items() if not k.startswith("sync_state")
    }
