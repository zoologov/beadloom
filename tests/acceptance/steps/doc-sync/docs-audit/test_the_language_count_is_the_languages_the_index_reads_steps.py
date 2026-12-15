"""Steps for `doc-sync/docs-audit/the_language_count_is_the_languages_the_index_reads.feature`.

BDL-083 S4, BDL-UX #377 (`beadloom-ywff`). The real reindex reads a project written to disk
and the real ``FactRegistry`` collects its facts from the index it wrote; nothing is stubbed.
The index's own number is read by two other readers of the same index: the languages of the
code files in ``file_index``, named through the index's mapping, less the languages
``unread_code`` reports the reindex read no symbol from. It needs no grammar to be installed,
so the scenario runs and asserts in every room.
"""

from __future__ import annotations

import sqlite3
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.reindex import reindex, unread_code
from beadloom.application.reindex.unread_code import LANGUAGE_OF
from beadloom.doc_sync.audit import FactRegistry

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/docs-audit/the_language_count_is_the_languages_the_index_reads.feature"
)

#: One function per file, so each file the index reads with a grammar records a symbol.
_SOURCES = {
    ".py": "def core():\n    return 1\n",
    ".ts": "export function main(): number {\n  return 1;\n}\n",
    ".mjs": "export function build() {\n  return 1;\n}\n",
    ".vue": "<template><div /></template>\n<script>\nexport function panel() {\n  return 1;\n}\n"
    "</script>\n",
}


@pytest.fixture
def state() -> dict[str, Any]:
    return {}


@given(
    parsers.parse(
        'a project whose scan path holds "{first}", "{second}", "{third}" and "{fourth}"'
    )
)
def _project(
    tmp_path: Path, state: dict[str, Any], first: str, second: str, third: str, fourth: str
) -> None:
    root = tmp_path / "project"
    graph = root / ".beadloom" / "_graph"
    graph.mkdir(parents=True)
    (graph / "graph.yml").write_text(
        "nodes:\n  - ref_id: app\n    kind: domain\n    summary: app\n    source: src/\n",
        encoding="utf-8",
    )
    (root / ".beadloom" / "config.yml").write_text("scan_paths:\n- src\n", encoding="utf-8")
    for rel in (first, second, third, fourth):
        path = root / "src" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_SOURCES[path.suffix], encoding="utf-8")
    state["root"] = root


@when("the project is reindexed and the audit collects its facts")
def _collect(state: dict[str, Any]) -> None:
    root: Path = state["root"]
    reindex(root)
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    conn.row_factory = sqlite3.Row
    try:
        state["facts"] = FactRegistry().collect(root, conn)
        rows = conn.execute("SELECT path FROM file_index WHERE kind = 'code'").fetchall()
        unread = {entry.language for entry in unread_code(conn)}
    finally:
        conn.close()
    suffixes = {PurePosixPath(str(row[0])).suffix for row in rows}
    read = {LANGUAGE_OF[suffix] for suffix in suffixes if suffix in LANGUAGE_OF}
    state["languages_with_symbols"] = read - unread


@then("the audit's language count equals the number of languages the index read symbols from")
def _equals_the_index(state: dict[str, Any]) -> None:
    assert state["languages_with_symbols"], "the index read no language at all"
    assert state["facts"]["language_count"].value == len(state["languages_with_symbols"])
