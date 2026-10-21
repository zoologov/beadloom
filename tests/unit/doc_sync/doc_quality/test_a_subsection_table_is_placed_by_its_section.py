"""A table under a subsection is placed by the declared section enclosing it (BDL-UX #367).

Measured on 2026-10-21 at ``0ffcb435``: BDL-083's RFC holds its ``## Axes`` tables under 18
``###`` subsections, one per derivation target, and ``decision-reason`` reported all 18
(939 rows) ``not classified`` because a table was placed by its own heading's title, and a
subsection's title is a target path. The flat table under ``## Axes`` was judged.

The owner's ruling of 2026-10-21: a table under a heading inside a declared section is placed by
the nearest declared heading above it, the section's own; a subsection declares nothing of its
own. These cases pin the rule's two edges as well as its middle: the enclosure ends where the
section ends, and a heading encloses only when it IS a declared section, so a document title
that mentions axes places nothing.
"""

from __future__ import annotations

from beadloom.doc_sync.doc_quality import (
    DECISION_REASON,
    check_document,
    is_declared_section,
    placing_heading,
)

#: The three sections this repository's composed templates declare, as
#: :func:`beadloom.application.doc_shape.shipped_decision_sections` derives them.
DECLARED = ("architectural decisions", "axes", "non-behavioural declaration")

_REASONS = "| Item | Reason |\n|---|---|\n"


def _report(text: str) -> object:
    return check_document(text, path="RFC.md", decision_sections=DECLARED)


class TestTheEnclosingSectionPlacesTheTable:
    def test_a_table_two_headings_below_axes_is_the_sections(self) -> None:
        text = (
            "## Axes\n\n### `src/pkg/one.py`\n\n#### the callers\n\n" + _REASONS + "| a row | |\n"
        )
        report = _report(text)
        assert [(f.check, f.line) for f in report.findings] == [(DECISION_REASON, 9)]
        assert report.unclassified == ()
        assert (report.decision_tables, report.enclosed_tables) == (1, 1)

    def test_a_numbered_axes_heading_encloses_its_subsections(self) -> None:
        text = "## 3. Axes\n\n### `src/pkg/one.py`\n\n" + _REASONS + "| a row | why |\n"
        report = _report(text)
        assert report.applicable[DECISION_REASON] == 1
        assert report.unclassified == ()

    def test_a_subsection_of_architectural_decisions_is_placed_the_same_way(self) -> None:
        """The rule names the nearest declared heading; Axes is one declared section of three."""
        text = "## Architectural Decisions\n\n### D1 — storage\n\n" + _REASONS + "| sqlite | |\n"
        report = _report(text)
        assert [f.check for f in report.findings] == [DECISION_REASON]
        assert report.enclosed_tables == 1

    def test_the_flat_section_s_table_is_placed_by_its_own_heading(self) -> None:
        text = "## Axes\n\n" + _REASONS + "| a row | why |\n"
        report = _report(text)
        assert (report.decision_tables, report.enclosed_tables) == (1, 0)


class TestTheEnclosureEndsWhereTheSectionEnds:
    def test_a_sibling_heading_after_axes_encloses_nothing(self) -> None:
        text = (
            "## Axes\n\n### `src/pkg/one.py`\n\n"
            + _REASONS
            + "| a row | why |\n\n## Notes\n\n### Deviations\n\n"
            + _REASONS
            + "| the fixture | |\n"
        )
        report = _report(text)
        assert report.findings == ()
        assert [(t.section, t.line) for t in report.unclassified] == [("Deviations", 13)]

    def test_a_deeper_heading_of_axes_depth_ends_it_too(self) -> None:
        text = (
            "# KEY-1\n\n### Axes\n\n#### a\n\n"
            + _REASONS
            + "| a row | why |\n\n### Notes\n\n#### b\n\n"
            + _REASONS
            + "| other | |\n"
        )
        report = _report(text)
        assert report.applicable[DECISION_REASON] == 1
        assert [t.section for t in report.unclassified] == ["b"]


class TestOnlyADeclaredSectionEncloses:
    def test_a_document_title_mentioning_axes_places_nothing(self) -> None:
        """The shape of BDL-083's ``axes.md``: ``# BDL-083 — the derived axes, undecided``."""
        text = (
            "# BDL-083 — the derived axes, undecided\n\n## `src/pkg/one.py`\n\n"
            + _REASONS
            + "| a row | |\n"
        )
        report = _report(text)
        assert report.findings == ()
        assert [t.section for t in report.unclassified] == ["`src/pkg/one.py`"]
        assert (report.decision_tables, report.enclosed_tables) == (0, 0)

    def test_no_declared_sections_place_nothing(self) -> None:
        text = "## Axes\n\n### a\n\n" + _REASONS + "| a row | |\n"
        report = check_document(text, path="RFC.md")
        assert report.findings == ()
        assert len(report.unclassified) == 1

    def test_the_whole_title_is_the_test_for_an_enclosing_heading(self) -> None:
        assert is_declared_section("Axes", DECLARED)
        assert is_declared_section("5. Architectural Decisions", DECLARED)
        assert not is_declared_section("Axes: BDL-078 (Explore output)", DECLARED)
        assert not is_declared_section("BDL-082 — axes and measured gaps", DECLARED)


class TestPlacingHeading:
    def test_the_own_heading_comes_first(self) -> None:
        placed = placing_heading("Axes", ("KEY-1",), ["Item", "Why"], declared_sections=DECLARED)
        assert placed == "Axes"

    def test_the_nearest_declared_enclosing_heading_is_named(self) -> None:
        placed = placing_heading(
            "`src/pkg/one.py`", ("Axes", "KEY-1"), ["Item", "Why"], declared_sections=DECLARED
        )
        assert placed == "Axes"

    def test_a_decision_column_places_the_table_wherever_it_sits(self) -> None:
        placed = placing_heading("Notes", (), ["Decision", "Why"], declared_sections=())
        assert placed == "Notes"

    def test_nothing_places_an_undeclared_table(self) -> None:
        assert placing_heading("Notes", ("KEY-1",), ["Item", "Why"]) is None
