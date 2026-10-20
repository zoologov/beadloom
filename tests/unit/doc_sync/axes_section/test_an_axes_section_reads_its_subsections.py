"""BDL-083 S4, BDL-UX #316 (``beadloom-zuby``): the ``## Axes`` section and its subsections.

Measured on 2026-10-21 at ``ff7f4bcd``: BDL-083's RFC holds its axes tables under seventeen
``###`` subsections and the reader ended the section at the first of them, so every reader of
the section — ``scope-check``, ``waves``, ``docs quality`` — read zero rows and said nothing.
The rule is the entry's Expected: the section reads the tables of its subsections, each
subsection keeps its own derivation block, and a section that reads as zero rows is an
``empty-section`` finding.
"""

from __future__ import annotations

from beadloom.doc_sync.axes_section import (
    AXES_HEADING,
    AxesSection,
    check_axes_section,
    derived_targets,
    read_axes_section,
    refs_line,
)
from beadloom.doc_sync.doc_shape import EMPTY_SECTION
from tests.support.axes_subsections import (
    FIRST_SEED,
    SECOND_SEED,
    axes_without_rows,
    flat_axes,
    subsection_axes,
)

_AXES_HEADER = "| Axis | Node | Sites | In scope | Why |\n|---|---|---|---|---|\n"


def _section(text: str) -> AxesSection:
    section = read_axes_section(text)
    assert section is not None
    return section


class TestTheSubsectionsAreRead:
    def test_every_row_under_every_subsection_is_read(self) -> None:
        section = _section(subsection_axes())
        assert [axis.node for axis in section.axes] == ["sync-check", "scanner", "rule-engine"]

    def test_the_tables_read_are_counted(self) -> None:
        assert _section(subsection_axes()).tables == 2

    def test_a_row_points_at_its_own_line(self) -> None:
        text = subsection_axes()
        lines = text.splitlines()
        for axis in _section(text).axes:
            assert f"| {axis.node} |" in lines[axis.line - 1]

    def test_the_kept_rows_of_every_subsection_generate_the_refs(self) -> None:
        assert refs_line(_section(subsection_axes())) == "refs: sync-check, rule-engine"

    def test_every_subsection_s_targets_are_derivation_targets(self) -> None:
        assert derived_targets(_section(subsection_axes())) == (
            "src/pkg/one.py",
            "src/pkg",
            "src/pkg/three.py",
        )

    def test_a_deeper_heading_inside_a_subsection_is_read_too(self) -> None:
        text = subsection_axes().replace("### `src/pkg/three.py`", "#### `src/pkg/three.py`")
        assert [axis.node for axis in _section(text).axes][-1] == "rule-engine"

    def test_the_section_ends_at_the_next_heading_of_its_own_depth(self) -> None:
        text = subsection_axes() + (
            "\n## Appendix\n\n### more\n\n"
            + _AXES_HEADER
            + "| callers | graph | 1 | yes | outside the section |\n"
        )
        assert "graph" not in [axis.node for axis in _section(text).axes]


class TestEachSubsectionKeepsItsOwnBlock:
    def test_one_block_per_heading_in_document_order(self) -> None:
        blocks = _section(subsection_axes()).blocks
        assert [block.heading for block in blocks] == [
            AXES_HEADING,
            "`src/pkg/one.py`",
            "`src/pkg/three.py`",
        ]

    def test_each_block_carries_its_own_seed_and_unresolved(self) -> None:
        blocks = _section(subsection_axes()).blocks
        assert [(block.seed, block.unresolved) for block in blocks[1:]] == [
            (FIRST_SEED, "none"),
            (SECOND_SEED, "1 unresolved-terminator-name"),
        ]

    def test_each_block_carries_its_own_rows(self) -> None:
        blocks = _section(subsection_axes()).blocks
        assert [[axis.node for axis in block.axes] for block in blocks] == [
            [],
            ["sync-check", "scanner"],
            ["rule-engine"],
        ]

    def test_the_section_s_fields_are_the_union_of_its_blocks(self) -> None:
        section = _section(subsection_axes())
        assert section.seed == f"{FIRST_SEED} {SECOND_SEED}"
        assert section.names_a_seed

    def test_a_field_does_not_run_on_into_the_next_subsection(self) -> None:
        text = subsection_axes().replace("> **Unresolved:** none\n\n", "> **Unresolved:** none\n")
        assert _section(text).blocks[1].unresolved == "none"


class TestWhichSubsectionTablesAreAxes:
    def test_a_table_listing_changes_is_not_read_as_axes(self) -> None:
        section = _section(subsection_axes(changes_table=True))
        assert [axis.node for axis in section.axes] == ["sync-check", "scanner", "rule-engine"]
        assert section.tables == 2

    def test_a_table_naming_the_node_and_its_scope_decision_is_read(self) -> None:
        text = flat_axes().replace(
            "## Decisions",
            "### a hand-ruled table\n\n| Node | In scope | Why |\n|---|---|---|\n"
            "| graph | yes | hand-ruled |\n\n## Decisions",
        )
        assert [axis.node for axis in _section(text).axes][-1] == "graph"

    def test_the_section_s_own_body_reads_every_table_as_before(self) -> None:
        text = flat_axes().replace(
            "\n## Decisions",
            "\n| Change | Node |\n|---|---|\n| a rename | graph |\n\n## Decisions",
        )
        assert [axis.node for axis in _section(text).axes] == ["sync-check", "scanner", "graph"]


class TestAFlatSectionReadsAsItDid:
    def test_its_rows_seed_and_table_count(self) -> None:
        section = _section(flat_axes())
        assert [axis.node for axis in section.axes] == ["sync-check", "scanner"]
        assert section.seed == FIRST_SEED
        assert section.tables == 1

    def test_it_is_one_block(self) -> None:
        assert [block.heading for block in _section(flat_axes()).blocks] == [AXES_HEADING]

    def test_it_is_no_empty_section(self) -> None:
        assert EMPTY_SECTION not in [f.check for f in check_axes_section("RFC.md", flat_axes())]


class TestASectionReadAsZeroRows:
    def test_is_an_empty_section_finding_on_its_heading(self) -> None:
        findings = check_axes_section("RFC.md", axes_without_rows())
        assert [(f.check, f.path, f.line) for f in findings] == [(EMPTY_SECTION, "RFC.md", 3)]

    def test_the_finding_states_what_was_read(self) -> None:
        (finding,) = check_axes_section("RFC.md", axes_without_rows())
        assert finding.excerpt == "## Axes: 0 table(s), 0 row(s) read over 2 heading(s)"

    def test_a_header_with_no_row_under_it_is_zero_rows(self) -> None:
        text = axes_without_rows().replace(
            "Nothing derived yet.\n", "Nothing derived yet.\n\n" + _AXES_HEADER
        )
        (finding,) = check_axes_section("RFC.md", text)
        assert finding.excerpt == "## Axes: 1 table(s), 0 row(s) read over 2 heading(s)"

    def test_a_document_with_no_section_is_not_this_check_s(self) -> None:
        assert check_axes_section("RFC.md", "# RFC\n\n## Summary\n\ntext.\n") == ()

    def test_a_section_with_rows_under_its_subsections_is_not_empty(self) -> None:
        checks = [f.check for f in check_axes_section("RFC.md", subsection_axes())]
        assert EMPTY_SECTION not in checks
