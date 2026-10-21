# beadloom:domain=graph
# beadloom:feature=import-resolver
"""Whether a derived ``depends_on`` edge comes from tests only, decided and recorded.

BDL-UX #338, ``beadloom-rq15``, the owner's ruling of 2026-10-21. A spec file beside the
code is read by the code scan, so its imports derive ``depends_on`` edges like the code's
do. Before this module the graph could not tell such an edge from the code's own: the layer
rules judged a test's import as the module's, and the adopter's only remedy was to hide the
import from the graph.

**One responsibility:** decide which derived edges only tests import through, and record
that decision in ``edges.from_tests``. Which files are tests is
:func:`~beadloom.infrastructure.repository.read_recorded_tests`, the one reader doc-sync's
pairs and coverage read as well (BDL-UX #338 with #366, ``beadloom-evgb``): the rows of
``test_files``, and every file under a recorded test root, a helper no test pattern matched
included. Nothing here classifies a file a second time.

**The rule.** An edge is from tests when it has at least one importer and every importer
is a recorded test. One importer that is not a test makes it a code edge: the code
dependency exists whatever the tests do, and calling it a test edge would let a rule that
excludes test edges pass over a real one. An edge the graph YAML declares keeps its row
(``INSERT OR IGNORE``) and is never marked, whatever imports also derive it.

What a rule does with the attribute is the rule's: a layer rule includes or excludes test
edges by its ``test_edges:`` key (:mod:`beadloom.graph.rules.layer_reach`).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.infrastructure.db import FROM_TESTS_COLUMN
from beadloom.infrastructure.repository import read_recorded_tests

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Collection, Container, Mapping

#: A derived edge, ``(src_ref_id, dst_ref_id)``.
Edge = tuple[str, str]


def edges_from_tests(
    conn: sqlite3.Connection, importers: Mapping[Edge, Collection[str]]
) -> frozenset[Edge]:
    """The edges of *importers* only the tests the index recorded import through.

    The tests are :func:`~beadloom.infrastructure.repository.read_recorded_tests`, so an
    edge reads the population a document's pairs read. A database error other than the
    missing table of an index built before the test index surfaces from that read rather
    than reading as "no test recorded".
    """
    return edges_from_tests_only(importers, read_recorded_tests(conn))


def edges_from_tests_only(
    importers: Mapping[Edge, Collection[str]], tests: Container[str]
) -> frozenset[Edge]:
    """The edges of *importers* every importing file of which is in *tests*.

    *importers* maps each derived edge to the files whose imports derive it, and *tests*
    answers membership, as a ``RecordedTests`` does. An edge with no importer is not from
    tests: there is nothing a test imported.
    """
    return frozenset(
        edge for edge, files in importers.items() if files and all(path in tests for path in files)
    )


def record_test_edges(
    conn: sqlite3.Connection, from_tests: Collection[Edge], *, derived_by: str
) -> int:
    """Write *from_tests* into ``edges.from_tests`` of the edges derived by *derived_by*.

    Every derived ``depends_on`` edge is written, not only the marked ones, so an edge
    whose last test importer became code, or whose importer stopped being a test, reads
    from code again. A declared edge carries no *derived_by* marker and is left alone.
    Returns the number of edges recorded as from tests.
    """
    derived = "kind = 'depends_on' AND json_extract(extra, '$.derived') = ?"
    conn.execute(
        f"UPDATE edges SET {FROM_TESTS_COLUMN} = 0 WHERE {derived}",  # noqa: S608
        (derived_by,),
    )
    marked = 0
    for src, dst in sorted(from_tests):
        cursor = conn.execute(
            f"UPDATE edges SET {FROM_TESTS_COLUMN} = 1 "  # noqa: S608
            f"WHERE src_ref_id = ? AND dst_ref_id = ? AND {derived}",
            (src, dst, derived_by),
        )
        marked += int(cursor.rowcount or 0)
    conn.commit()
    return marked
