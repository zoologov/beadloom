"""``sync-update`` names every pair it attests, under the count (BDL-UX #349).

``beadloom-fvi6``. Measured on the monorepo fixture: ``sync-update <ref> --yes --pair
<doc>`` printed ``attested 3 pair(s)`` and named none, so the reader could not see that a
spec file was among the three. An attestation is data in and lines out, so unit.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.doc_sync.engine import Attestation
from beadloom.services.commands.docsync import _report_attestation

if TYPE_CHECKING:
    import pytest

REF = "widgets-kpi-panel"
DOC = "frontend/widgets-kpi-panel.md"
INDEX = "frontend/src/widgets/kpi-panel/index.ts"
CODE = "frontend/src/widgets/kpi-panel/ui/KpiPanel.ts"


def test_each_attested_pair_is_named_on_a_line_of_its_own(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _report_attestation(
        REF, Attestation(attested=((DOC, INDEX), (DOC, CODE)), carried=()), unclaimed=()
    )

    lines = capsys.readouterr().out.splitlines()
    assert lines[:3] == [
        f"Re-baselined {REF}: attested 2 pair(s).",
        f"  attested: {DOC} <-> {INDEX}",
        f"  attested: {DOC} <-> {CODE}",
    ]


def test_the_unclaimed_pairs_are_still_counted_after_the_named_ones(
    capsys: pytest.CaptureFixture[str],
) -> None:
    _report_attestation(
        REF,
        Attestation(attested=((DOC, CODE),), carried=((DOC, INDEX),)),
        unclaimed={(DOC, INDEX)},
    )

    lines = capsys.readouterr().out.splitlines()
    assert lines[:2] == [
        f"Re-baselined {REF}: attested 1 pair(s).",
        f"  attested: {DOC} <-> {CODE}",
    ]
    assert lines[-1].startswith("  Left unclaimed: 1 stale or unverified pair(s) nobody named")
    assert INDEX not in "\n".join(lines)


def test_nothing_attested_names_no_pair(capsys: pytest.CaptureFixture[str]) -> None:
    _report_attestation(REF, Attestation(attested=(), carried=((DOC, CODE),)), unclaimed=())

    out = capsys.readouterr().out
    assert out.startswith(f"Nothing to attest for {REF}")
    assert "  attested: " not in out
