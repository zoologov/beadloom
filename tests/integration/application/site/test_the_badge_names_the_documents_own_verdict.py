"""The published-docs badge names the document's own verdict (BDL-083 S4, ``beadloom-ky4s``).

BDL-UX #390, the owner's rule of 2026-10-24, amended after #392: the badge of a document under
``docs/`` names its worst recorded verdict, in the order missing > stale > incomplete >
unverified > doc_changed > ok; ``exempt`` is named as exempt; ``reference`` is only for a
document tied to no code; and the badge reads ``check_sync`` with the section requirements
``sync-check`` passes, so the badge and the command are one code path.

Measured on HEAD f990f5f3 over :mod:`tests.support.every_verdict_project`: the documents whose
pair is missing, unverified, exempt or changed after the index were badged ``reference``, the
document lacking a required section was badged ``fresh``, and a document's badge depended on
the order of its rows (a ``missing`` row before an ``ok`` row read ``reference``, after it
``fresh``).
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING, Any

import pytest

from beadloom.application.site.published_docs import BADGE_END, BADGE_START, publish_docs
from beadloom.infrastructure.db import create_schema
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

#: The word each verdict's badge names it by.
WORDS = {
    "ok": "fresh",
    "stale": "stale",
    "missing": "missing",
    "unverified": "not verified",
    "exempt": "exempt",
    "incomplete": "incomplete",
    "doc_changed": "doc changed",
}

#: What follows the word: the reason token a row of that verdict carries in the fixture.
REASONS = {
    "stale": "hash_changed",
    "missing": "code_missing",
    "unverified": "no_baseline",
    "exempt": "working_space",
    "incomplete": "missing_sections",
}

_GUIDE = "guide.md"


def _connect(root: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    conn.row_factory = sqlite3.Row
    return conn


def _badge(site: Path, doc_path: str) -> str:
    text = (site / "docs" / doc_path).read_text(encoding="utf-8")
    assert BADGE_START in text, text
    return text.split(BADGE_START, 1)[1].split(BADGE_END, 1)[0].strip()


def _head(badge: str) -> str:
    return badge.splitlines()[0]


@pytest.fixture(scope="module")
def published(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[Path, Path]]:
    """One project in every verdict plus a guide no node declares, and its published docs."""
    base = tmp_path_factory.mktemp("every-verdict-badge")
    root = project.build(base / "proj")
    (root / "docs" / _GUIDE).write_text("# Guide\n\nAn overview.\n", encoding="utf-8")
    conn = _connect(root)
    try:
        publish_docs(conn, base / "site", project_root=root)
    finally:
        conn.close()
    yield root, base / "site"


@pytest.mark.parametrize("verdict", sorted(project.REFS))
def test_each_verdicts_badge_names_that_verdict(
    published: tuple[Path, Path], verdict: str
) -> None:
    _, site = published
    head = _head(_badge(site, project.doc_path(project.REFS[verdict])))

    assert f"**{WORDS[verdict]}**" in head, head
    assert "reference" not in head
    reason = REASONS.get(verdict)
    if reason is not None:
        assert head.endswith(f" — {reason}"), head


def test_a_document_changed_after_the_index_names_the_reindex_in_sync_checks_words(
    published: tuple[Path, Path],
) -> None:
    """The badge's sentence is the details ``sync-check``'s ``[doc changed]`` row prints."""
    from beadloom.doc_sync.engine import DOC_CHANGED_DETAILS

    _, site = published
    head = _head(_badge(site, project.doc_path(project.DOC_CHANGED)))

    assert head.endswith(f"**doc changed** — {DOC_CHANGED_DETAILS}"), head
    assert "`beadloom reindex`" in head


def test_the_badge_words_are_sync_checks_markers() -> None:
    """A verdict sync-check marks with its own word is badged with that word.

    ``ok`` keeps the portal's ``fresh`` and ``incomplete`` is named by its verdict, since
    ``sync-check`` marks it ``[warn]``, which names a severity rather than a verdict.
    """
    from beadloom.services.commands.docsync import _STATUS_MARKER

    for verdict, word in WORDS.items():
        if verdict in ("ok", "incomplete"):
            continue
        assert _STATUS_MARKER[verdict] == f"[{word}]", verdict


def test_only_a_document_tied_to_no_code_is_badged_reference(
    published: tuple[Path, Path],
) -> None:
    _, site = published
    guide = _badge(site, _GUIDE)

    assert "**reference**" in _head(guide)
    assert "not tied to a code symbol" in _head(guide)
    assert "coverage" not in guide
    for ref_id in project.REFS.values():
        assert "**reference**" not in _badge(site, project.doc_path(ref_id)), ref_id


def test_the_badge_reads_the_section_requirements_sync_check_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The badge's ``check_sync`` call carries what ``sync-check`` passes, not ``None``."""
    import beadloom.doc_sync.engine as engine
    from beadloom.application.doc_shape import section_requirements

    root = project.build(tmp_path / "proj")
    calls: list[dict[str, Any]] = []
    real = engine.check_sync

    def spy(conn: sqlite3.Connection, *args: Any, **kwargs: Any) -> list[dict[str, Any]]:
        calls.append(kwargs)
        return real(conn, *args, **kwargs)

    monkeypatch.setattr(engine, "check_sync", spy)
    conn = _connect(root)
    try:
        publish_docs(conn, tmp_path / "site", project_root=root)
    finally:
        conn.close()

    expected = section_requirements(root)
    assert expected
    assert [call.get("section_requirements") for call in calls] == [expected]


# ---------------------------------------------------------------------------
# Row order: a document's badge does not depend on the order of its rows.
# ---------------------------------------------------------------------------

_DOC = "a.md"


def _row(status: str, reason: str, *, details: str = "", code_path: str = "") -> dict[str, Any]:
    return {
        "doc_path": _DOC,
        "code_path": code_path,
        "ref_id": "a",
        "status": status,
        "reason": reason,
        "details": details,
    }


def _rows() -> dict[str, dict[str, Any]]:
    from beadloom.doc_sync.engine import DOC_CHANGED_DETAILS

    return {
        "ok": _row("ok", "ok", code_path="src/a/one.py"),
        "stale": _row("stale", "hash_changed", code_path="src/a/two.py"),
        "missing": _row("missing", "code_missing", code_path="src/a/two.py"),
        "unverified": _row("unverified", "no_baseline", code_path="src/a/two.py"),
        "doc_changed": _row(
            "doc_changed", "doc_changed", details=DOC_CHANGED_DETAILS, code_path="src/a/two.py"
        ),
        "exempt": _row("exempt", "working_space", code_path="src/a/two.py"),
        "incomplete": _row("incomplete", "missing_sections", details="Features"),
    }


def _badge_over(
    rows: list[dict[str, Any]], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> str:
    """The badge of ``docs/a.md`` when the check returns *rows*, in that order."""
    import beadloom.doc_sync.engine as engine

    root = tmp_path / "proj"
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "docs" / _DOC).write_text("# A\n", encoding="utf-8")
    monkeypatch.setattr(engine, "check_sync", lambda conn, *a, **k: [dict(r) for r in rows])
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    create_schema(conn)
    site = tmp_path / "site"
    publish_docs(conn, site, project_root=root)
    return _badge(site, _DOC)


_NOT_OK = ("stale", "missing", "unverified", "doc_changed", "exempt", "incomplete")


@pytest.mark.parametrize("verdict", _NOT_OK)
def test_a_row_after_an_ok_row_names_its_verdict(
    verdict: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rows = _rows()
    badge = _badge_over([rows["ok"], rows[verdict]], tmp_path, monkeypatch)

    assert f"**{WORDS[verdict]}**" in _head(badge), badge


@pytest.mark.parametrize("verdict", _NOT_OK)
def test_an_ok_row_after_a_row_gives_the_same_badge(
    verdict: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    rows = _rows()
    after = _badge_over([rows["ok"], rows[verdict]], tmp_path / "after", monkeypatch)
    before = _badge_over([rows[verdict], rows["ok"]], tmp_path / "before", monkeypatch)

    assert before == after
    assert f"**{WORDS[verdict]}**" in _head(before), before


def test_the_worst_of_several_verdicts_names_the_badge(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """missing > stale > incomplete > unverified > doc_changed > exempt > ok, in any order."""
    rows = _rows()
    order = ["missing", "stale", "incomplete", "unverified", "doc_changed", "exempt", "ok"]
    for index, worst in enumerate(order):
        held = [rows[verdict] for verdict in reversed(order[index:])]
        badge = _badge_over(held, tmp_path / worst, monkeypatch)
        assert f"**{WORDS[worst]}**" in _head(badge), (worst, badge)


def test_two_stale_reasons_are_both_named_in_any_order(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    one = _row("stale", "symbols_changed", code_path="src/a/one.py")
    two = _row("stale", "hash_changed", code_path="src/a/two.py")

    forward = _badge_over([one, two], tmp_path / "forward", monkeypatch)
    backward = _badge_over([two, one], tmp_path / "backward", monkeypatch)

    assert forward == backward
    assert _head(forward).endswith("**stale** — hash_changed, symbols_changed"), forward


def test_a_document_whose_only_row_is_incomplete_is_not_a_reference(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A node document with no pair still has a verdict when the shape check reads it."""
    badge = _badge_over([_rows()["incomplete"]], tmp_path, monkeypatch)

    assert _head(badge).endswith("**incomplete** — missing_sections"), badge


def test_a_verdict_the_order_does_not_hold_ranks_worst_under_its_own_token(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A verdict added to the engine later is never hidden behind a known one."""
    rows = _rows()
    unknown = _row("quarantined", "held_back", code_path="src/a/two.py")

    badge = _badge_over([rows["missing"], unknown, rows["ok"]], tmp_path, monkeypatch)

    assert _head(badge).endswith("**quarantined** — held_back"), badge
