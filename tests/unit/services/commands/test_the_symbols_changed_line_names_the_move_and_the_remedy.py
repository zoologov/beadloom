"""The plain ``sync-check`` line for ``symbols_changed`` names the move and what clears it.

BDL-UX #346: the plain output printed ``(symbols_changed)`` and nothing else, so the
author of the document could not know which symbols to describe, nor that describing
them does not clear the reason. A row is data in and a line out, so unit.
"""

from __future__ import annotations

from beadloom.services.commands.docsync import _symbols_changed_line

ROW = {
    "ref_id": "entities-metric",
    "doc_path": "frontend/entities-metric.md",
    "code_path": "frontend/src/entities/metric/model/metric.ts",
    "status": "stale",
    "reason": "symbols_changed",
}


def test_the_line_names_the_symbols_that_moved() -> None:
    line = _symbols_changed_line({**ROW, "details": "added under"})
    assert "(symbols_changed: added under)" in line


def test_the_line_names_the_command_that_clears_the_reason() -> None:
    line = _symbols_changed_line({**ROW, "details": "added under"})
    assert "editing the document does not clear it" in line
    assert "`beadloom sync-update entities-metric --yes`" in line
    assert "`--pair frontend/entities-metric.md`" in line


def test_a_baseline_that_recorded_no_symbols_names_none_and_still_the_remedy() -> None:
    line = _symbols_changed_line(ROW)
    assert line.startswith(f"{ROW['doc_path']} <-> {ROW['code_path']} (symbols_changed) — ")
    assert "`beadloom sync-update entities-metric --yes`" in line
