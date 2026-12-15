"""A code file's annotated symbol surface: read, recorded and compared (BDL-UX #346).

``sync_state`` stored only a HASH of each file's surface, so a verdict could say that a
file's symbols moved and could not say which, and an empty surface stored as ``''`` read
as a fact nobody recorded. These cases pin the three things the module answers: what a
file declares under a node, how that is written into a baseline so that empty is a value,
and how a move between two surfaces is put into words a document's author can act on.
The surfaces here are data, so these cases are unit; reading one out of an index is in
``tests/integration/doc_sync/test_symbol_surface.py``.
"""

from __future__ import annotations

from beadloom.doc_sync.symbol_surface import (
    NOT_RECORDED,
    describe_move,
    read_recorded,
    record,
)


class TestTheRecordedSurface:
    def test_an_empty_surface_is_recorded_as_a_value_and_not_as_nothing(self) -> None:
        assert record(()) != NOT_RECORDED
        assert read_recorded(record(())) == ()

    def test_a_surface_survives_being_recorded(self) -> None:
        surface = (("Metric", "type"), ("onTarget", "function"))
        assert read_recorded(record(surface)) == surface

    def test_nothing_recorded_reads_as_unknown(self) -> None:
        assert read_recorded(NOT_RECORDED) is None

    def test_a_value_that_is_not_a_surface_reads_as_unknown(self) -> None:
        assert read_recorded("not json") is None
        assert read_recorded('{"a": 1}') is None
        assert read_recorded('[["only-a-name"]]') is None


class TestAMoveInWords:
    def test_an_added_symbol_is_named(self) -> None:
        before = (("onTarget", "function"),)
        after = (("onTarget", "function"), ("under", "function"))
        assert describe_move(before, after) == "added under"

    def test_a_removed_symbol_is_named(self) -> None:
        assert describe_move((("old", "function"),), ()) == "removed old"

    def test_a_symbol_that_changed_kind_is_named_once(self) -> None:
        assert describe_move((("Metric", "type"),), (("Metric", "class"),)) == (
            "changed kind of Metric"
        )

    def test_every_kind_of_move_is_named_in_one_sentence(self) -> None:
        before = (("a", "function"), ("c", "function"), ("k", "type"))
        after = (("b", "function"), ("d", "function"), ("k", "class"))
        assert describe_move(before, after) == ("added b, d; removed a, c; changed kind of k")

    def test_no_move_has_no_words(self) -> None:
        assert describe_move((("a", "function"),), (("a", "function"),)) == ""
