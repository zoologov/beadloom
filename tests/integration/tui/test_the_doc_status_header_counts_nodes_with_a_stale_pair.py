"""The doc-status header names the nodes it counts (BDL-UX #362).

BDL-083 S4, ``beadloom-r9t5``; the owner's ruling of 2026-10-20, decision (c). The header
printed ``{n} stale`` over ``compute_coverage_stats``' rows — one per NODE, a node being
stale if any of its pairs is — beside a coverage percentage over nodes, while the status
bar on the same screen counts pairs. The header is about nodes, and says so with name 3 of
Rule A. The rows come from ``check_sync`` run by the sync provider, so the number is a
computed one and carries no ``recorded``.
"""

from __future__ import annotations

import pytest

textual = pytest.importorskip("textual", reason="the terminal dashboard needs the `tui` extra")

from beadloom.tui.widgets.doc_health import (  # noqa: E402 - after the guard
    LABEL_FRESH,
    LABEL_STALE,
    coverage_header,
)


def test_the_header_counts_nodes_with_a_stale_pair() -> None:
    rows = [
        {"status_label": LABEL_STALE},
        {"status_label": LABEL_STALE},
        {"status_label": LABEL_FRESH},
        {"status_label": LABEL_FRESH},
    ]
    assert coverage_header(rows) == (
        "Documentation Health — 100% covered, 2 node(s) with a stale pair, 4 total"
    )
