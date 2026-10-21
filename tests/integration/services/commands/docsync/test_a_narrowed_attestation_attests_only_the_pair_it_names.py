"""``sync-update --pair <doc> --code <file>`` attests the pair it names and no other (#372).

BDL-083 S4, ``beadloom-e8ds``. Observed twice on this repository's tree on 2026-10-21: a
narrowed attestation of one pair of a document turned the document's other pairs, stale by
``symbols_changed``, to ok, and printed only the pair it was asked for. Measured on the
monorepo fixture before the fix: both pairs of ``backend/digest.md`` stale, the narrowed run
printed ``attested 1 pair(s)``, and afterwards both read ok and ``sync-check`` exited 0.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support import two_stale_symbol_pairs_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _verdicts(root: Path) -> dict[str, tuple[str, str]]:
    """``code_path -> (status, reason)`` for the document's pairs, as ``sync-check`` reads them."""
    pairs = json.loads(_cli(root, "sync-check", "--json").stdout)["pairs"]
    return {
        p["code_path"]: (p["status"], p["reason"])
        for p in pairs
        if p["ref_id"] == fixture.REF and p["doc_path"] == fixture.DOC
    }


def _attest(root: Path, code_path: str) -> Any:
    result = _cli(
        root, "sync-update", fixture.REF, "--yes", "--pair", fixture.DOC, "--code", code_path
    )
    assert result.exit_code == 0, result.output
    return result


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    checkout = fixture.two_stale_symbol_pairs_checkout(tmp_path)
    assert _verdicts(checkout) == {
        fixture.READ: ("stale", "symbols_changed"),
        fixture.UNREAD: ("stale", "symbols_changed"),
    }
    return checkout


def test_the_pair_nobody_named_stays_stale(root: Path) -> None:
    _attest(root, fixture.READ)

    assert _verdicts(root) == {
        fixture.READ: ("ok", "ok"),
        fixture.UNREAD: ("stale", "symbols_changed"),
    }
    assert _cli(root, "sync-check").exit_code == 2


def test_the_pair_nobody_named_stays_stale_across_a_reindex(root: Path) -> None:
    """A rebuild carries each pair's own baseline, not one pair's for the whole node."""
    _attest(root, fixture.READ)
    assert _cli(root, "reindex").exit_code == 0

    assert _verdicts(root)[fixture.UNREAD] == ("stale", "symbols_changed")


def test_the_output_states_the_documents_population(root: Path) -> None:
    result = _attest(root, fixture.READ)

    assert f"  {fixture.DOC}: 1 of its 2 pair(s) attested, 1 left as they were" in (
        result.output.splitlines()
    )
    assert f"{fixture.REF}: {fixture.DOC} <-> {fixture.UNREAD} (symbols_changed" in result.output


def test_attesting_the_second_pair_too_closes_the_document(root: Path) -> None:
    _attest(root, fixture.READ)
    result = _attest(root, fixture.UNREAD)

    assert f"  {fixture.DOC}: 1 of its 2 pair(s) attested, 1 left as they were" in (
        result.output.splitlines()
    )
    assert set(_verdicts(root).values()) == {("ok", "ok")}
    assert _cli(root, "sync-check").exit_code == 0
