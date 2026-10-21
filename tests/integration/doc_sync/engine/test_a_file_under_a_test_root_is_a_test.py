"""A file under a declared test root is a test wherever the root lies (BDL-UX #366).

``beadloom-ba9w.30``, the owner's ruling of 2026-10-20. ``beadloom-fvi6`` (#349) left a test
under a root declared inside a source pairing with the node's document as code, so this
repository's 54 site e2e files were pairs of ``services/vitepress-site.md`` and a spec edit
read ``stale (hash_changed)``. These tests pin every reader of a node's files against rows
written straight into an index: the pairing, the untracked-file backstop, the module check
and the reason a node with no pair is given.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.doc_sync.engine import (
    build_sync_state,
    check_doc_coverage,
    check_source_coverage,
    find_unchecked_doc_nodes,
)
from beadloom.infrastructure.db import create_schema, open_db, set_meta
from beadloom.infrastructure.repository import (
    PLACEMENT_BESIDE_CODE,
    PLACEMENT_OVERRIDE,
    TEST_LAYOUT_KEY,
    RecordedTestLayout,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator
    from pathlib import Path

REF = "site"
SOURCE = "src/site/"
CODE = f"{SOURCE}theme/index.js"
ROOT = f"{SOURCE}e2e"
SPEC = f"{ROOT}/card.spec.js"
HELPER = f"{ROOT}/support/viewer.js"


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    proj = tmp_path / "proj"
    (proj / "docs").mkdir(parents=True)
    (proj / ".beadloom").mkdir(parents=True)
    return proj


@pytest.fixture()
def conn(project: Path) -> Iterator[sqlite3.Connection]:
    c = open_db(project / ".beadloom" / "test.db")
    create_schema(c)
    _node(c, project, REF, SOURCE)
    try:
        yield c
    finally:
        c.close()


def _node(conn: sqlite3.Connection, project: Path, ref_id: str, source: str) -> None:
    conn.execute(
        "INSERT INTO nodes (ref_id, kind, summary, source) VALUES (?, 'component', ?, ?)",
        (ref_id, ref_id, source),
    )
    conn.execute(
        "INSERT INTO docs (path, kind, ref_id, hash) VALUES (?, 'other', ?, 'd')",
        (f"{ref_id}.md", ref_id),
    )
    (project / "docs" / f"{ref_id}.md").write_text(f"# {ref_id}\n", encoding="utf-8")


def _layout(conn: sqlite3.Connection, *roots: str) -> None:
    layout = RecordedTestLayout(
        kind_prefixes={},
        declared_kinds=frozenset(),
        beside_code=False,
        roots=roots,
        frameworks=("playwright",),
    )
    set_meta(conn, TEST_LAYOUT_KEY, layout.encode())


def _code_file(conn: sqlite3.Connection, project: Path, path: str) -> None:
    on_disk = project / path
    on_disk.parent.mkdir(parents=True, exist_ok=True)
    on_disk.write_text("export const x = 1\n", encoding="utf-8")
    conn.execute(
        "INSERT INTO file_index (path, hash, kind, indexed_at) VALUES (?, ?, 'code', 'now')",
        (path, f"hash-of-{path}"),
    )


def _test_file(conn: sqlite3.Connection, path: str, placement: str, ref_id: str = REF) -> None:
    conn.execute(
        "INSERT INTO test_files (path, kind, ref_id, placement, test_count, file_hash) "
        "VALUES (?, NULL, ?, ?, 1, 'h')",
        (path, ref_id, placement),
    )


def _record_pair(conn: sqlite3.Connection, code_path: str) -> None:
    """One pair of the document, written as a reindex writes it."""
    conn.execute(
        "INSERT INTO sync_state (doc_path, code_path, ref_id, code_hash_at_sync, "
        "doc_hash_at_sync, synced_at, status) VALUES (?, ?, ?, 'c', 'd', 'now', 'ok')",
        (f"{REF}.md", code_path, REF),
    )


def _the_site_with_its_e2e(conn: sqlite3.Connection, project: Path) -> None:
    _layout(conn, "tests", ROOT)
    _code_file(conn, project, CODE)
    _code_file(conn, project, SPEC)
    _code_file(conn, project, HELPER)
    _test_file(conn, SPEC, PLACEMENT_OVERRIDE)


def _reasons(conn: sqlite3.Connection) -> dict[str, str]:
    return {row["ref_id"]: row["reason"] for row in find_unchecked_doc_nodes(conn)}


def test_a_spec_and_a_helper_under_a_root_inside_the_source_pair_with_no_document(
    conn: sqlite3.Connection, project: Path
) -> None:
    _the_site_with_its_e2e(conn, project)

    assert {p.code_path for p in build_sync_state(conn) if p.ref_id == REF} == {CODE}


def test_a_helper_under_a_root_inside_the_source_is_no_untracked_file(
    conn: sqlite3.Connection, project: Path
) -> None:
    _the_site_with_its_e2e(conn, project)
    _record_pair(conn, CODE)

    assert check_source_coverage(conn, project) == []


def test_a_python_test_beside_the_code_is_no_module_the_document_must_name(
    conn: sqlite3.Connection, project: Path
) -> None:
    """The finding folded in from ``beadloom-js85``: ``test_entries`` read ``missing_modules``."""
    _node(conn, project, "history", "backend/src/history/")
    (project / "docs" / "history.md").write_text("# History\n\nThe entries.\n", encoding="utf-8")
    _layout(conn, "backend/tests")
    _code_file(conn, project, "backend/src/history/entries.py")
    _code_file(conn, project, "backend/src/history/test_entries.py")
    _code_file(conn, project, "backend/src/history/digest.py")
    _test_file(conn, "backend/src/history/test_entries.py", PLACEMENT_BESIDE_CODE, "history")

    gaps = {gap["ref_id"]: gap["missing_modules"] for gap in check_doc_coverage(conn, project)}

    assert gaps == {"history": ["digest"]}


def test_a_node_whose_only_files_are_tests_beside_the_code_reads_its_own_reason(
    conn: sqlite3.Connection, project: Path
) -> None:
    _node(conn, project, "testing", "src/testing/")
    _layout(conn, "tests")
    _code_file(conn, project, "src/testing/percent.spec.ts")
    _test_file(conn, "src/testing/percent.spec.ts", PLACEMENT_BESIDE_CODE, "testing")

    assert _reasons(conn)["testing"] == "only_test_files"


def test_a_node_whose_source_is_a_test_root_reads_its_own_reason(
    conn: sqlite3.Connection, project: Path
) -> None:
    _node(conn, project, "e2e", f"{ROOT}/")
    _layout(conn, "tests", ROOT)
    _code_file(conn, project, HELPER)

    assert _reasons(conn)["e2e"] == "only_test_files"


def test_a_container_of_nested_code_still_reads_nested_nodes(
    conn: sqlite3.Connection, project: Path
) -> None:
    """A guard: a source holding code that a nested node owns keeps the reason it had."""
    _node(conn, project, "theme", f"{SOURCE}theme/")
    _the_site_with_its_e2e(conn, project)

    assert _reasons(conn)[REF] == "files_owned_by_nested_nodes"


def test_a_source_with_nothing_indexed_still_reads_no_indexed_code(
    conn: sqlite3.Connection,
) -> None:
    """A guard: no indexed file at all is not a node of tests."""
    _layout(conn, "tests", ROOT)

    assert _reasons(conn)[REF] == "no_indexed_code"
