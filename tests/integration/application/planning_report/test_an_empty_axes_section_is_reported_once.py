"""BDL-083 S4, BDL-UX #316 (``beadloom-zuby``): one ``empty-section`` finding per empty heading.

The axes reader now reports an ``## Axes`` section that reads as zero rows as ``empty-section``,
and the structural check already reports a required heading with nothing under it under the
same name. A heading with nothing under it is both, and one fault is reported once.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.planning_report import planning_report
from beadloom.doc_sync.doc_shape import EMPTY_SECTION
from tests.support.axes_subsections import axes_without_rows

if TYPE_CHECKING:
    from pathlib import Path


def _report_over(tmp_path: Path, text: str) -> list[tuple[str, int]]:
    folder = tmp_path / ".claude" / "development" / "docs" / "features" / "KEY-1"
    folder.mkdir(parents=True)
    document = folder / "RFC.md"
    document.write_text(text, encoding="utf-8")
    report = planning_report([document], project_root=tmp_path)
    return [(f.path, f.line) for f in report.findings if f.check == EMPTY_SECTION]


def test_a_section_with_prose_and_no_row_is_one_finding(tmp_path: Path) -> None:
    assert _report_over(tmp_path, axes_without_rows()) == [
        (".claude/development/docs/features/KEY-1/RFC.md", 3)
    ]


def test_a_heading_with_nothing_under_it_is_one_finding(tmp_path: Path) -> None:
    text = "# RFC: KEY-1\n\n## Axes\n\n## Decisions\n\nnone.\n"
    assert _report_over(tmp_path, text) == [(".claude/development/docs/features/KEY-1/RFC.md", 3)]
