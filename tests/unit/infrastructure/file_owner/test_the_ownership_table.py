"""The ownership table: every file's owner, read from the index once per run.

``beadloom-swov``, the S4R verdict's Minor 3 and Minor 4 on ``beadloom-kela`` (BDL-UX #342).
The per-file lookup re-read every node and the file's annotations on each call, 4446 times
in one full reindex of this repository; the import resolver, the coverage checks and
``doctor`` now ask one table built once. The table answers by the rule of
:func:`~beadloom.infrastructure.file_owner.claim_of` and, for the ``part_of`` relation, by
the rule of #347: a file a part owns is its container's concern too, and a part's claim
inside its container's source refines the container rather than contradicting it.
"""

from __future__ import annotations

from beadloom.infrastructure.file_owner import FileOwnership, claim_of

ENTRIES = "backend/src/file_history/entries.py"
SECTIONS = "backend/src/digest/sections.py"

#: The monorepo fixture's backend nodes, the annotated node and one with no source.
SOURCES = {
    "backend": "backend/src/",
    "file-history": "backend/src/file_history/",
    "digest": "backend/src/digest/",
    "fh-auth": "backend/src/fh_auth.py",
    "annotation-only": "",
}


def _table(*claims: tuple[str, set[str]], parts: dict[str, tuple[str, ...]]) -> FileOwnership:
    found = {path: claim_of(path, named, SOURCES) for path, named in claims}
    return FileOwnership(
        SOURCES, {path: claim for path, claim in found.items() if claim is not None}, parts
    )


def test_a_file_one_annotation_claims_is_owned_by_the_claimant() -> None:
    table = _table((ENTRIES, {"fh-auth"}), parts={})

    assert table.owner_of(ENTRIES) == "fh-auth"


def test_a_file_two_annotations_claim_stays_with_the_source_that_holds_it() -> None:
    table = _table((ENTRIES, {"fh-auth", "annotation-only"}), parts={})

    assert table.owner_of(ENTRIES) == "file-history"


def test_an_unclaimed_file_is_owned_by_the_most_specific_source() -> None:
    table = _table(parts={})

    assert table.owner_of(SECTIONS) == "digest"
    assert table.owner_of("frontend/src/app.ts") is None


def test_the_decided_claims_are_the_files_the_source_no_longer_decides() -> None:
    table = _table((ENTRIES, {"fh-auth"}), (SECTIONS, {"fh-auth", "annotation-only"}), parts={})

    assert table.decided == {ENTRIES: "fh-auth"}


def test_a_file_belongs_within_its_owner_and_the_node_its_owner_is_part_of() -> None:
    table = _table((ENTRIES, {"fh-auth"}), parts={"file-history": ("fh-auth",)})

    assert table.owned_within("fh-auth", ENTRIES)
    assert table.owned_within("file-history", ENTRIES)
    assert not table.owned_within("backend", ENTRIES)
    assert not table.owned_within("digest", ENTRIES)


def test_a_parts_claim_inside_its_containers_source_refines_it() -> None:
    table = _table((ENTRIES, {"fh-auth"}), parts={"file-history": ("fh-auth",)})

    assert table.refines(table.claims[ENTRIES])


def test_a_siblings_claim_inside_another_nodes_source_does_not_refine_it() -> None:
    table = _table((ENTRIES, {"fh-auth"}), parts={"backend": ("fh-auth", "file-history")})

    assert not table.refines(table.claims[ENTRIES])


def test_a_claim_no_one_annotation_decides_refines_nothing() -> None:
    table = _table(
        (ENTRIES, {"fh-auth", "annotation-only"}),
        parts={"file-history": ("fh-auth", "annotation-only")},
    )

    assert not table.refines(table.claims[ENTRIES])


def test_a_claim_on_a_file_no_source_holds_refines_nothing() -> None:
    table = _table(("tools/probe.py", {"annotation-only"}), parts={})

    assert not table.refines(table.claims["tools/probe.py"])
