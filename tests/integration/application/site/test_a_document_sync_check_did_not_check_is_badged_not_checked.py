"""The portal badges a document ``sync-check`` did not check in its words (``beadloom-ndzb``).

BDL-UX #409, from the ``beadloom-d5i5`` review of 2026-10-24 (Major 1), under the owner's #390
ruling: the badge and ``sync-check`` are one code path, and ``reference`` is only for a
document tied to no code. A document whose node declares a source with no indexed code under
it is named by :func:`beadloom.doc_sync.engine.find_unchecked_doc_nodes`, and ``sync-check``
prints it as ``[warn] <ref>: <doc> (not checked: <reason>)``; the badge read the check's pair
rows only and called it ``reference``.

Measured on HEAD 843826b6 over :mod:`tests.support.every_verdict_project` after a reindex:
``sync-check`` printed ``[warn] gone: gone.md (not checked: no indexed code under
'src/gone/')`` and the badge of ``gone.md`` read ``📘 reference — overview/guide, not tied to
a code symbol``.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING, Any

import pytest

from beadloom.application.site.published_docs import (
    BADGE_END,
    BADGE_START,
    VERDICTS_WORST_FIRST,
    build_published_docs,
    publish_docs,
)
from beadloom.infrastructure.db import create_schema

if TYPE_CHECKING:
    from pathlib import Path

_DOC = "a.md"

#: Each reason ``find_unchecked_doc_nodes`` gives a node with a source, and the sentence
#: ``sync-check`` prints after ``not checked:`` for it, as 9.0.0 printed it.
SENTENCES = {
    "no_indexed_code": "no indexed code under 'src/a/'",
    "files_owned_by_nested_nodes": "every file under 'src/a/' belongs to a nested node",
    "only_test_files": "every file under 'src/a/' is a test, and a test pairs with no document",
}


def _unchecked(reason: str, *, details: str = "src/a/") -> dict[str, str]:
    return {"ref_id": "a", "doc_path": _DOC, "reason": reason, "details": details}


def _row(status: str, reason: str, *, details: str = "") -> dict[str, Any]:
    return {
        "doc_path": _DOC,
        "code_path": "src/a/one.py",
        "ref_id": "a",
        "status": status,
        "reason": reason,
        "details": details,
    }


def _published(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    rows: list[dict[str, Any]],
    unchecked: list[dict[str, str]],
) -> tuple[str, Any]:
    """The badge of ``docs/a.md`` and its ``PublishedDoc``, over the given rows of the check."""
    import beadloom.doc_sync.engine as engine

    root = tmp_path / "proj"
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "docs" / _DOC).write_text("# A\n", encoding="utf-8")
    monkeypatch.setattr(engine, "check_sync", lambda conn, *a, **k: [dict(r) for r in rows])
    monkeypatch.setattr(
        engine, "find_unchecked_doc_nodes", lambda conn: [dict(u) for u in unchecked]
    )
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    create_schema(conn)
    site = tmp_path / "site"
    (doc,) = build_published_docs(conn, project_root=root)
    publish_docs(conn, site, project_root=root)
    text = (site / "docs" / _DOC).read_text(encoding="utf-8")
    return text.split(BADGE_START, 1)[1].split(BADGE_END, 1)[0].strip(), doc


@pytest.mark.parametrize("reason", sorted(SENTENCES))
def test_an_unchecked_document_is_badged_not_checked_with_sync_checks_reason(
    reason: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    badge, doc = _published(tmp_path, monkeypatch, rows=[], unchecked=[_unchecked(reason)])

    assert badge.splitlines()[0] == f"> ⚠️ **not checked** — {SENTENCES[reason]}", badge
    assert doc.status == "unchecked"
    assert doc.reason == SENTENCES[reason]
    assert doc.ref_id == "a"


@pytest.mark.parametrize("reason", sorted(SENTENCES))
def test_sync_check_and_the_badge_read_one_sentence(reason: str) -> None:
    """The sentence ``sync-check`` prints is the function's, which the badge reads too."""
    from beadloom.doc_sync.engine import why_not_checked

    assert why_not_checked(_unchecked(reason)) == SENTENCES[reason]


def test_the_command_prints_the_sentence_through_the_same_function(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``sync-check``'s row is built from :func:`why_not_checked`, not a table of its own."""
    import beadloom.doc_sync.engine as engine
    from tests.support import every_verdict_project as project

    root = project.build(tmp_path / "proj", verdicts=("ok",))
    monkeypatch.setattr(engine, "why_not_checked", lambda row: "the sentence under test")
    monkeypatch.setattr(
        engine,
        "find_unchecked_doc_nodes",
        lambda conn: [
            {"ref_id": "a", "doc_path": _DOC, "reason": "no_indexed_code", "details": "src/a/"}
        ],
    )
    from click.testing import CliRunner

    from beadloom.services.cli import main

    result = CliRunner().invoke(main, ["sync-check", "--project", str(root)])

    assert f"  [warn] a: {_DOC} (not checked: the sentence under test)" in result.output, (
        result.output
    )


def test_a_document_whose_node_declares_no_source_stays_a_reference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    badge, doc = _published(
        tmp_path, monkeypatch, rows=[], unchecked=[_unchecked("no_source", details="")]
    )

    assert "**reference**" in badge.splitlines()[0], badge
    assert doc.status == "reference"


def test_a_not_checked_badge_carries_no_coverage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """No code is indexed under the source, so a coverage figure has nothing to count."""
    badge, _ = _published(
        tmp_path, monkeypatch, rows=[], unchecked=[_unchecked("no_indexed_code")]
    )

    assert "coverage" not in badge, badge


def test_not_checked_stands_beside_incomplete_in_the_order() -> None:
    """``sync-check`` marks both rows ``[warn]``; ``not checked`` follows ``incomplete``."""
    assert VERDICTS_WORST_FIRST == (
        "missing",
        "stale",
        "incomplete",
        "unchecked",
        "unverified",
        "doc_changed",
        "exempt",
        "ok",
    )


def test_an_incomplete_row_outranks_not_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    badge, _ = _published(
        tmp_path,
        monkeypatch,
        rows=[_row("incomplete", "missing_sections", details="Features")],
        unchecked=[_unchecked("no_indexed_code")],
    )

    assert badge.splitlines()[0].endswith("**incomplete** — missing_sections"), badge


def test_not_checked_outranks_an_unverified_row(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    badge, _ = _published(
        tmp_path,
        monkeypatch,
        rows=[_row("unverified", "no_baseline")],
        unchecked=[_unchecked("no_indexed_code")],
    )

    assert "**not checked**" in badge.splitlines()[0], badge
