"""BDL-083 S4, BDL-UX #369 (``beadloom-jbbi``): every row names the table it was read from.

A reader that counts how many tables ruled a node out needs the row's table, and the section
is the union of its blocks, so the number runs over the whole section rather than restarting
in each subsection.
"""

from __future__ import annotations

from beadloom.doc_sync.axes_section import read_axes_section
from tests.support.axes_subsections import flat_axes, subsection_axes
from tests.support.ruled_out_axes import ruled_out_by_one_row, ruled_out_by_two_tables


def _tables(text: str) -> list[int]:
    section = read_axes_section(text)
    assert section is not None
    return [axis.table for axis in section.axes]


class TestARowNamesItsTable:
    def test_the_number_runs_over_every_subsection(self) -> None:
        assert _tables(ruled_out_by_two_tables()) == [1, 1, 1, 2, 2, 2]

    def test_the_subsection_tables_of_the_316_fixture(self) -> None:
        section = read_axes_section(subsection_axes())
        assert section is not None
        assert sorted({axis.table for axis in section.axes}) == list(range(1, section.tables + 1))

    def test_a_flat_section_of_one_table(self) -> None:
        assert set(_tables(flat_axes())) == {1}

    def test_two_tables_under_one_heading_are_two_tables(self) -> None:
        # A slice appends its own table under the section's own body; each is its own table.
        text = ruled_out_by_one_row()
        second = text[text.index("| Axis") :]
        assert _tables(text + "\n" + second) == [1, 1, 2, 2]
