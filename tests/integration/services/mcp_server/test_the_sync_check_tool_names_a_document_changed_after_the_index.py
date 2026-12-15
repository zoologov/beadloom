"""The MCP ``sync_check`` tool reads a document changed after the index as the CLI does.

BDL-UX #392, ``beadloom-597t``. The tool's rows come from the same engine and the same
:func:`~beadloom.doc_sync.sync_rows.public_row` as ``sync-check --json``, so a document edited
beside code that did not move is a ``doc_changed`` row whose details name the reindex, the
code edited alone is ``stale``, and ``get_status`` counts no stale pair for the first case.
Before, the tool returned every pair of such a document as ``stale (hash_changed)``.

The handler is called directly, below the transport, whose auto-reindex on a newer document
would record the edit before the check reads it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.infrastructure.db import open_db
from beadloom.services.mcp_server import handle_get_status, handle_sync_check
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

ALPHA = f"{project.SOURCE}alpha.py"
BETA = f"{project.SOURCE}beta.py"


def _rows(root: Path) -> dict[str, dict[str, str]]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return {
            row["code_path"]: row
            for row in handle_sync_check(conn, ref_id=project.REF_ID, project_root=root)
            if row["code_path"]
        }
    finally:
        conn.close()


def _stale_count(root: Path) -> int:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return int(handle_get_status(conn)["stale_count"])
    finally:
        conn.close()


def _checked_once(tmp_path: Path) -> Path:
    root = project.build(tmp_path / "proj")
    _rows(root)
    return root


def test_a_document_edited_alone_is_a_doc_changed_row_naming_the_reindex(
    tmp_path: Path,
) -> None:
    root = _checked_once(tmp_path)
    text = project.document_naming(*project.MODULES) + "\nThe widgets also count.\n"
    project.write(root, f"docs/{project.DOC_PATH}", text)

    rows = _rows(root)

    for code_path in (ALPHA, BETA):
        row = rows[code_path]
        assert (row["status"], row["reason"]) == ("doc_changed", "doc_changed"), row
        assert "`beadloom reindex`" in row.get("details", ""), row
    assert _stale_count(root) == 0


def test_the_code_edited_alone_is_a_stale_row(tmp_path: Path) -> None:
    root = _checked_once(tmp_path)
    project.write(root, ALPHA, project.annotated_module("alpha", body="return 1"))

    rows = _rows(root)

    assert (rows[ALPHA]["status"], rows[ALPHA]["reason"]) == ("stale", "hash_changed")
    assert (rows[BETA]["status"], rows[BETA]["reason"]) == ("ok", "ok")
    assert _stale_count(root) == 1
