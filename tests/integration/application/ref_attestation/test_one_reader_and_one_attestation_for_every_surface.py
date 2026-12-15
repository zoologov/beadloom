"""``sync-update`` and the MCP ``mark_synced`` tool read and attest through one function each.

BDL-083 S4, BDL-UX #403, ``beadloom-9xb1``: the owner's #395 rule says one reader and one
attesting function for every surface. The CLI's reader and its attesting function lived in
``services/commands/docsync.py``, where the MCP server, a peer service, may not import them,
and the tool called ``mark_synced_by_ref`` instead: it raised over a missing pair and attested
exempt and doc_changed pairs as current. Both now live in the application layer, and each
surface holds the very same function objects, so a third surface cannot read or attest any
other way without a test going red.
"""

from __future__ import annotations

import pytest

from beadloom.application import ref_attestation
from beadloom.services import mcp_server
from beadloom.services.commands import docsync

#: The name each surface binds a shared function under, by the function's own name.
SHARED = {
    "read_pairs": ("_read_pairs", "read_pairs"),
    "attest_ref_rows": ("attest_ref_rows", "attest_ref_rows"),
    "why_named": ("_why_named", "why_named"),
    "closing_line": ("closing_line", "closing_line"),
    "population_line": ("_population_line", "population_line"),
}


@pytest.mark.parametrize("name", sorted(SHARED))
def test_the_cli_holds_the_shared_function(name: str) -> None:
    cli_name, _ = SHARED[name]

    assert getattr(docsync, cli_name) is getattr(ref_attestation, name)


@pytest.mark.parametrize("name", ["read_pairs", "attest_ref_rows", "why_named", "closing_line"])
def test_the_mcp_server_holds_the_shared_function(name: str) -> None:
    assert getattr(mcp_server, name) is getattr(ref_attestation, name)


def test_the_attestable_verdicts_are_stale_and_unverified() -> None:
    assert frozenset({"stale", "unverified"}) == ref_attestation.ATTESTABLE
