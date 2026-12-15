"""The badge's coverage figure counts the files the index holds for the node (``beadloom-ect0``).

BDL-UX #413, from the ``beadloom-ndzb`` hand-back of 2026-10-24 (finding 1). The figure counted
the ``*.py`` files directly in the node's source directory on the disk, and read 100% when it
found none, so a node whose code is Vue or TypeScript, sits a folder down or is absent read
``coverage 100%`` on every badge that shows the figure.

Measured at ``2ea2b7cb`` (code ``5f0e9d65``) over a project of four nodes after a reindex: the
node whose two Python files sit in ``src/nested/pkg/`` and the node of one ``.vue`` and one
``.ts`` file both read ``coverage 100% (`<ref>`)``, a figure over no file at all.

The rule (the #181/#187 wording rule): the figure is computed over the files the index holds
for the node, in every language it reads and at any depth; its label names that population;
and a node the index holds no file for has no figure, and the badge says so.
"""

from __future__ import annotations

import json
import sqlite3
from typing import TYPE_CHECKING, Any

from beadloom.application.site.published_docs import (
    BADGE_END,
    BADGE_START,
    build_published_docs,
    publish_docs,
)
from beadloom.infrastructure.db import create_schema

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

    import pytest

_DOC = "a.md"
_SYNCED_AT = "2026-10-24T00:00:00+00:00"


def _index(
    root: Path,
    *,
    files: Iterable[str],
    documented: Iterable[str] = (),
    source: str | None = "src/a/",
    tests: Iterable[str] = (),
) -> sqlite3.Connection:
    """An index holding node ``a`` over *source*, *files* read as code, *documented* paired.

    Every file is written to the disk as well, so a figure read from the disk and one read from
    the index are measured over the same tree.
    """
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    create_schema(conn)
    conn.execute(
        "INSERT INTO nodes (ref_id, kind, summary, source) VALUES ('a', 'domain', 'a', ?)",
        (source,),
    )
    for path in files:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text("x = 1\n", encoding="utf-8")
        conn.execute(
            "INSERT INTO file_index (path, hash, kind, indexed_at) VALUES (?, 'h', 'code', ?)",
            (path, _SYNCED_AT),
        )
    for path in documented:
        conn.execute(
            "INSERT INTO sync_state (doc_path, code_path, ref_id, code_hash_at_sync, "
            "doc_hash_at_sync, synced_at, status) VALUES (?, ?, 'a', 'h', 'dh', ?, 'ok')",
            (_DOC, path, _SYNCED_AT),
        )
    for path in tests:
        conn.execute(
            "INSERT INTO test_files (path, kind, ref_id, placement, test_count, file_hash) "
            "VALUES (?, 'pytest', 'a', 'beside', 1, 'h')",
            (path,),
        )
    conn.commit()
    return conn


def _ok_row() -> dict[str, Any]:
    return {
        "doc_path": _DOC,
        "code_path": "src/a/one.py",
        "ref_id": "a",
        "status": "ok",
        "reason": "ok",
    }


def _badge(
    root: Path,
    conn: sqlite3.Connection,
    monkeypatch: pytest.MonkeyPatch,
    *,
    rows: list[dict[str, Any]] | None = None,
) -> tuple[str, Any]:
    """The badge of ``docs/a.md`` and its ``PublishedDoc``, over one row of the check."""
    import beadloom.doc_sync.engine as engine

    held = [_ok_row()] if rows is None else rows
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "docs" / _DOC).write_text("# A\n", encoding="utf-8")
    monkeypatch.setattr(engine, "check_sync", lambda conn, *a, **k: [dict(r) for r in held])
    monkeypatch.setattr(engine, "find_unchecked_doc_nodes", lambda conn: [])
    (doc,) = build_published_docs(conn, project_root=root)
    site = root.parent / "site"
    publish_docs(conn, site, project_root=root)
    text = (site / "docs" / _DOC).read_text(encoding="utf-8")
    return text.split(BADGE_START, 1)[1].split(BADGE_END, 1)[0].strip(), doc


def test_a_python_node_a_folder_down_counts_its_files_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "proj"
    conn = _index(
        root, files=("src/a/pkg/one.py", "src/a/pkg/two.py"), documented=("src/a/pkg/one.py",)
    )

    badge, doc = _badge(root, conn, monkeypatch)

    assert "coverage 50% — 1 of 2 indexed files documented (`a`)" in badge, badge
    assert (doc.coverage.documented, doc.coverage.indexed, doc.coverage.pct) == (1, 2, 50.0)


def test_a_node_of_vue_and_typescript_counts_those_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "proj"
    conn = _index(root, files=("src/a/App.vue", "src/a/main.ts"), documented=("src/a/main.ts",))

    badge, doc = _badge(root, conn, monkeypatch)

    assert "coverage 50% — 1 of 2 indexed files documented (`a`)" in badge, badge
    assert doc.coverage.pct == 50.0


def test_a_node_the_index_holds_no_file_for_has_no_figure_and_says_why(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "proj"
    (root / "src" / "a").mkdir(parents=True)
    conn = _index(root, files=())
    missing = {**_ok_row(), "status": "missing", "reason": "missing_code"}

    badge, doc = _badge(root, conn, monkeypatch, rows=[missing])

    assert "coverage — no indexed files (`a`)" in badge, badge
    assert "100%" not in badge, badge
    assert doc.coverage.pct is None
    assert (doc.coverage.documented, doc.coverage.indexed) == (0, 0)


def test_a_python_node_with_every_file_at_depth_0_keeps_its_percentage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The guard: where the old population and the new are one set, the figure is unchanged.

    It passes before the change and after it; the boilerplate ``__init__.py`` stays out of the
    count, as it did.
    """
    root = tmp_path / "proj"
    conn = _index(
        root,
        files=("src/a/__init__.py", "src/a/one.py", "src/a/two.py"),
        documented=("src/a/one.py",),
    )

    badge, _ = _badge(root, conn, monkeypatch)

    assert "coverage 50%" in badge, badge


def test_a_test_beside_the_code_is_not_counted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A test pairs with no document (BDL-UX #349), so counting it would read as undocumented."""
    root = tmp_path / "proj"
    conn = _index(
        root,
        files=("src/a/one.py", "src/a/test_one.py"),
        documented=("src/a/one.py",),
        tests=("src/a/test_one.py",),
    )

    badge, _ = _badge(root, conn, monkeypatch)

    assert "coverage 100% — 1 of 1 indexed files documented (`a`)" in badge, badge


def test_a_file_another_nodes_annotation_claims_is_that_nodes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One owner per file (BDL-UX #342): the claimed file is counted for the node it names."""
    root = tmp_path / "proj"
    conn = _index(root, files=("src/a/one.py", "src/a/other.py"), documented=("src/a/one.py",))
    conn.execute(
        "INSERT INTO nodes (ref_id, kind, summary, source) VALUES ('b', 'domain', 'b', 'src/b/')"
    )
    conn.execute(
        "INSERT INTO code_symbols (file_path, symbol_name, kind, line_start, line_end, "
        "annotations, file_hash) VALUES ('src/a/other.py', 'other', 'function', 1, 2, ?, 'h')",
        (json.dumps({"domain": "b"}),),
    )
    conn.commit()

    badge, _ = _badge(root, conn, monkeypatch)

    assert "coverage 100% — 1 of 1 indexed files documented (`a`)" in badge, badge


def test_a_node_without_a_source_counts_the_files_its_annotation_names(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The index holds a file for a node by its source or by an annotation naming it."""
    root = tmp_path / "proj"
    conn = _index(root, files=("src/shared/one.py",), source=None)
    conn.execute(
        "INSERT INTO code_symbols (file_path, symbol_name, kind, line_start, line_end, "
        "annotations, file_hash) VALUES ('src/shared/one.py', 'one', 'function', 1, 2, ?, 'h')",
        (json.dumps({"domain": "a"}),),
    )
    conn.commit()

    badge, _ = _badge(root, conn, monkeypatch)

    assert "coverage 100% — 1 of 1 indexed files documented (`a`)" in badge, badge


def test_boilerplate_the_document_is_held_to_is_counted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A package whose one file is ``__init__.py`` holds a file its document is paired with.

    Measured over this repository: the ``beadloom`` service owns ``src/beadloom/__init__.py`` and
    its documents are paired with it, so 'no indexed files' would be false beside it.
    """
    root = tmp_path / "proj"
    conn = _index(root, files=("src/a/__init__.py",), documented=("src/a/__init__.py",))

    badge, _ = _badge(root, conn, monkeypatch)

    assert "coverage 100% — 1 of 1 indexed files documented (`a`)" in badge, badge
