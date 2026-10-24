"""A sync row's line is marked with its own status, never with a neighbour's word.

BDL-083 S4, BDL-UX #394, ``beadloom-9r6o``. ``_row_line`` is the one formatter
``sync-check`` and ``sync-update --check`` print a row through. A status no marker is
written for used to fall back to ``[ok]`` — the way an exempt row read ``[ok]`` before it
had a marker (``beadloom-mr2l.76``) — so the fallback now prints the row's own token. A row
is data in and a line out, so unit.
"""

from __future__ import annotations

from beadloom.services.commands.docsync import _row_line

ROW = {
    "ref_id": "billing",
    "doc_path": "billing.md",
    "code_path": "src/billing.py",
    "reason": "ok",
}


def test_a_status_without_a_marker_prints_its_own_token() -> None:
    line = _row_line({**ROW, "status": "quarantined"})

    assert line == "  [quarantined] billing: billing.md <-> src/billing.py"


def test_an_ok_row_keeps_the_ok_marker() -> None:
    """The control: the fallback is not where an ok row gets its word."""
    assert _row_line({**ROW, "status": "ok"}) == "  [ok] billing: billing.md <-> src/billing.py"
