"""The reference rows a ``sync-check`` population speaks of: the documents of its own rows.

BDL-083 S4, BDL-UX #445, ``beadloom-f4ij``. The whole project's sentence speaks of every
reference row the project holds. A narrowed one — one ref's rows, a commit's, or both — speaks
of a reference document only when it is the document of one of its own pair rows: a ref's own
declared document that watches a surface belongs to that ref, and the project's overview
belongs to no ref (``beadloom-i72n``, call 1). One rule, read by the report.
"""

from __future__ import annotations

from typing import Any

import pytest

from beadloom.application.ref_attestation import CheckPopulation

#: The ok node's pair row, and a pair row of another node.
STEADY = {"status": "ok", "ref_id": "steady", "doc_path": "steady.md", "code_path": "a.py"}
MOVED = {"status": "stale", "ref_id": "moved", "doc_path": "moved.md", "code_path": "b.py"}


def _reference(doc_path: str, declared_by: str | None, pair_doc_path: str | None) -> Any:
    return {
        "status": "surface_drift",
        "doc_path": doc_path,
        "declared_by": declared_by,
        "pair_doc_path": pair_doc_path,
    }


OWN = _reference("docs/steady.md", "steady", "steady.md")
OTHERS = _reference("docs/moved.md", "moved", "moved.md")
NOBODYS = _reference("docs/overview.md", None, None)
REFERENCES = [OWN, OTHERS, NOBODYS]


@pytest.mark.parametrize(
    ("population", "rows", "expected"),
    [
        (CheckPopulation(), [STEADY, MOVED], REFERENCES),
        (CheckPopulation(ref_id="steady"), [STEADY], [OWN]),
        (CheckPopulation(staged=True), [STEADY], [OWN]),
        (CheckPopulation(staged=True), [STEADY, MOVED], [OWN, OTHERS]),
        (CheckPopulation(ref_id="steady", staged=True), [STEADY], [OWN]),
        (CheckPopulation(ref_id="steady", staged=True), [], []),
        (CheckPopulation(ref_id="lonely"), [], []),
    ],
)
def test_a_population_speaks_of_the_reference_documents_of_its_own_rows(
    population: CheckPopulation, rows: list[dict[str, str]], expected: list[Any]
) -> None:
    assert population.references_of(rows, REFERENCES) == expected


def test_a_reference_row_without_the_declaration_keys_is_the_projects_alone() -> None:
    # A row built before the engine named the declaring ref has no such key: it belongs to no
    # narrowed population, so a narrowed sentence reads it as the project's (#442).
    bare = {"status": "surface_drift", "doc_path": "docs/steady.md"}
    assert CheckPopulation(ref_id="steady").references_of([STEADY], [bare]) == []
    assert CheckPopulation().references_of([STEADY], [bare]) == [bare]
