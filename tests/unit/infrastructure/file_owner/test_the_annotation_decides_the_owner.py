"""One owner per file: the annotation decides over the enclosing source (BDL-UX #342).

``beadloom-kela``. The rule the pairing, the import edges and ``doctor`` read is one pure
function over a file's path, the nodes its module-level annotation names and every node's
source, so each case here is a table row rather than an index.
"""

from __future__ import annotations

import pytest

from beadloom.infrastructure.file_owner import FileClaim, claim_of, file_annotation

ENTRIES = "backend/src/file_history/entries.py"

#: The monorepo fixture's two backend nodes and the node an annotation names.
SOURCES = {
    "backend": "backend/src/",
    "file-history": "backend/src/file_history/",
    "fh-auth": "backend/src/fh_auth.py",
    "annotation-only": "",
}


def test_an_annotation_naming_a_node_whose_source_does_not_hold_the_file_decides() -> None:
    claim = claim_of(ENTRIES, {"fh-auth"}, SOURCES)

    assert claim == FileClaim(ENTRIES, "file-history", ("fh-auth",))
    assert claim.decided
    assert claim.owner == "fh-auth"


def test_an_annotation_naming_the_directorys_node_agrees_and_claims_nothing() -> None:
    # The domain-and-feature convention: `domain=graph` beside `feature=import-resolver`.
    assert claim_of(ENTRIES, {"file-history", "fh-auth"}, SOURCES) is None


def test_an_annotation_naming_a_container_of_the_owner_agrees_and_claims_nothing() -> None:
    assert claim_of(ENTRIES, {"backend"}, SOURCES) is None


def test_two_nodes_an_annotation_names_decide_nothing_and_the_directory_keeps_the_file() -> None:
    claim = claim_of(ENTRIES, {"fh-auth", "annotation-only"}, SOURCES)

    assert claim == FileClaim(ENTRIES, "file-history", ("annotation-only", "fh-auth"))
    assert not claim.decided
    assert claim.owner == "file-history"


def test_a_name_that_is_no_node_claims_nothing() -> None:
    assert claim_of(ENTRIES, {"fh-auht"}, SOURCES) is None


def test_a_file_no_source_holds_is_owned_by_the_node_its_annotation_names() -> None:
    claim = claim_of("tools/probe.py", {"annotation-only"}, SOURCES)

    assert claim == FileClaim("tools/probe.py", None, ("annotation-only",))
    assert claim.owner == "annotation-only"


@pytest.mark.parametrize(
    ("symbols", "expected"),
    [
        pytest.param([], frozenset(), id="no-symbol"),
        pytest.param([{}, {}], frozenset(), id="no-annotation"),
        pytest.param(
            [{"component": "fh-auth"}, {"component": "fh-auth"}],
            frozenset({"fh-auth"}),
            id="module-level",
        ),
        pytest.param(
            [{"domain": "graph", "feature": "rule-engine"}, {"domain": "graph", "feature": "x"}],
            frozenset({"graph", "rule-engine", "x"}),
            id="a-symbol-overrides-one-key",
        ),
        pytest.param(
            [{"component": "cli-commands"}, {"feature": "doctor"}],
            frozenset({"cli-commands", "doctor"}),
            id="symbol-level",
        ),
    ],
)
def test_the_files_annotation_is_every_node_a_symbol_of_it_names(
    symbols: list[dict[str, object]], expected: frozenset[str]
) -> None:
    assert file_annotation(symbols) == expected


def test_a_command_module_annotated_to_the_cli_and_to_a_domain_it_calls_claims_nothing() -> None:
    # services/commands/docsync.py: `component=cli-commands` at the top, the domain
    # `doc-sync` and the component `active-table` above its commands.
    sources = {
        "cli-commands": "src/beadloom/services/commands/",
        "doc-sync": "src/beadloom/doc_sync/",
        "active-table": "src/beadloom/application/active_table/",
    }
    named = file_annotation(
        [
            {"component": "cli-commands", "domain": "doc-sync"},
            {"component": "active-table", "domain": "doc-sync"},
        ]
    )

    assert claim_of("src/beadloom/services/commands/docsync.py", named, sources) is None
