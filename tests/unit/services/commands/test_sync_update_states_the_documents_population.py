"""``sync-update`` states each document's population beside the pairs it attests (#372).

BDL-083 S4, ``beadloom-e8ds``. A narrowed attestation printed ``attested 1 pair(s)`` and nothing
about the document's other pairs, so nobody could see from the output that they had turned ok
too. The output now says, for every document it attested a pair of, how many of the document's
pairs it attested and how many it left as they were, zero included, and the count of the pairs
the ref left unclaimed whatever it is. An attestation is data in and lines out, so unit.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.doc_sync.engine import Attestation
from beadloom.services.commands.docsync import _report_attestation

if TYPE_CHECKING:
    import pytest

REF = "digest"
DOC = "backend/digest.md"
GUIDE = "backend/digest-guide.md"
READ = "backend/src/digest/sections.py"
UNREAD = "backend/src/digest/__init__.py"


def _lines(
    capsys: pytest.CaptureFixture[str],
    attestation: Attestation,
    documents: tuple[str, ...] = (),
    nothing: str | None = None,
) -> list[str]:
    _report_attestation(REF, attestation, unclaimed=(), documents=documents, nothing=nothing)
    return capsys.readouterr().out.splitlines()


def test_a_narrowed_attestation_states_what_it_left(
    capsys: pytest.CaptureFixture[str],
) -> None:
    lines = _lines(capsys, Attestation(attested=((DOC, READ),), carried=((DOC, UNREAD),)))

    assert f"  {DOC}: 1 of its 2 pair(s) attested, 1 left as they were" in lines


def test_zero_left_is_stated(capsys: pytest.CaptureFixture[str]) -> None:
    lines = _lines(capsys, Attestation(attested=((DOC, READ), (DOC, UNREAD)), carried=()))

    assert f"  {DOC}: 2 of its 2 pair(s) attested, 0 left as they were" in lines
    assert lines[-1] == "  Left unclaimed: 0 pair(s): every stale or unverified pair was attested."


def test_each_document_attested_has_a_line_and_one_attested_nothing_of_has_none(
    capsys: pytest.CaptureFixture[str],
) -> None:
    lines = _lines(
        capsys,
        Attestation(attested=((DOC, READ),), carried=((DOC, UNREAD), (GUIDE, READ))),
    )

    assert f"  {DOC}: 1 of its 2 pair(s) attested, 1 left as they were" in lines
    assert not any(line.startswith(f"  {GUIDE}:") for line in lines)


def test_a_document_the_run_named_is_stated_with_zero_attested(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """``--pair`` and ``--code`` whose pairs do not meet name a document and attest nothing."""
    lines = _lines(
        capsys,
        Attestation(attested=(), carried=((DOC, READ), (DOC, UNREAD))),
        documents=(DOC,),
        nothing="no pair it owns is both on --pair and on --code.",
    )

    assert lines[0] == (
        f"Nothing attested for {REF}: no pair it owns is both on --pair and on --code."
    )
    assert f"  {DOC}: 0 of its 2 pair(s) attested, 2 left as they were" in lines


def test_a_pair_given_only_the_node_surface_is_counted_apart(
    capsys: pytest.CaptureFixture[str],
) -> None:
    lines = _lines(
        capsys,
        Attestation(
            attested=((DOC, READ),),
            carried=((DOC, UNREAD),),
            refreshed=((DOC, UNREAD),),
        ),
    )

    assert (
        f"  {DOC}: 1 of its 2 pair(s) attested, 0 left as they were, "
        "1 given only the node's current symbol surface"
    ) in lines
