"""The freshness check hashes a file's bytes as stored, as the index does (BDL-UX #370).

BDL-083 S4, ``beadloom-tvap``. The check hashed the text ``read_text()`` returns after newline
translation while the index hashed the bytes, so a freshly indexed tree read a CRLF module
``stale (hash_changed)`` on every run. By the owner's ruling of 2026-10-21 both sides hash the
bytes, from one function: a freshly indexed tree reads ok whatever its line endings, and a
line-ending conversion is a change of content, as it is for git.

``sync-check --since`` compares the tree with a git ref rather than with the index, and is held
to the same rule: the ref's side is the bytes a checkout of the ref writes (``git cat-file
--filters``), so a checkout that converts line endings reads no drift where git sees none,
and a conversion git sees reads as drift.

Every state is produced through the real pipeline over :mod:`tests.support.crlf_project`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest

from beadloom.application.reindex import reindex
from beadloom.doc_sync.engine import attest_ref, check_sync, check_sync_since
from beadloom.infrastructure.db import open_db
from tests.support import crlf_project as project

if TYPE_CHECKING:
    from pathlib import Path


def _check(root: Path) -> list[tuple[str, str, str]]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        rows = check_sync(conn, project_root=root)
    finally:
        conn.close()
    return sorted((r["code_path"], r["status"], r["reason"]) for r in rows if r["code_path"])


def _check_since(root: Path) -> list[tuple[str, str, str]]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        rows = check_sync_since(conn, project_root=root, since="HEAD")
    finally:
        conn.close()
    return sorted((r["code_path"], r["status"], r["reason"]) for r in rows)


def _all_ok() -> list[tuple[str, str, str]]:
    return [(project.ANNOTATED, "ok", "ok"), (project.UNANNOTATED, "ok", "ok")]


def _convert(root: Path, rel: str, convert: Any) -> None:
    path = root / rel
    before = path.read_bytes()
    after = convert(before)
    assert after != before, f"{rel}: the conversion changed nothing"
    path.write_bytes(after)


@pytest.mark.parametrize("converting_checkout", [False, True], ids=["stored-crlf", "autocrlf"])
def test_a_freshly_indexed_crlf_tree_reads_ok_in_two_runs(
    tmp_path: Path, converting_checkout: bool
) -> None:
    root = project.build(tmp_path / "proj", converting_checkout=converting_checkout)
    reindex(root)
    assert (_check(root), _check(root)) == (_all_ok(), _all_ok())


def test_an_attested_crlf_tree_reads_ok(tmp_path: Path) -> None:
    root = project.build(tmp_path / "proj")
    reindex(root)
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        attest_ref(conn, project.REF_ID, root, scope=None)
    finally:
        conn.close()
    assert _check(root) == _all_ok()


@pytest.mark.parametrize("module", [project.ANNOTATED, project.UNANNOTATED])
def test_a_line_ending_conversion_reads_stale(tmp_path: Path, module: str) -> None:
    root = project.build(tmp_path / "proj")
    reindex(root)
    _convert(root, module, project.to_lf)
    assert (module, "stale", "hash_changed") in _check(root)


def test_since_a_ref_a_converting_checkout_reads_no_drift(tmp_path: Path) -> None:
    """The commit holds LF and the tree CRLF: git sees no change, and neither does the check."""
    root = project.build(tmp_path / "proj", converting_checkout=True)
    reindex(root)
    assert _check_since(root) == _all_ok()


def test_since_a_ref_a_line_ending_conversion_is_drift(tmp_path: Path) -> None:
    """Without a converting checkout, git sees the conversion, and so does the check."""
    root = project.build(tmp_path / "proj")
    reindex(root)
    _convert(root, project.UNANNOTATED, project.to_lf)
    assert project.git(root, "status", "--porcelain").strip() == f"M {project.UNANNOTATED}"
    assert (project.UNANNOTATED, "stale", "hash_changed") in _check_since(root)
