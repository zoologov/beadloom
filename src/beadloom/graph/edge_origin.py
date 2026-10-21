# beadloom:domain=graph
# beadloom:feature=import-resolver
"""Whether a derived ``depends_on`` edge comes from tests only, decided and recorded.

BDL-UX #338, ``beadloom-rq15``, the owner's ruling of 2026-10-21. A spec file beside the
code is read by the code scan, so its imports derive ``depends_on`` edges like the code's
do. Before this module the graph could not tell such an edge from the code's own: the layer
rules judged a test's import as the module's, and the adopter's only remedy was to hide the
import from the graph.

**One responsibility:** decide which derived edges only tests import through, and record
that decision in ``edges.from_tests``. Which files are tests is the test index's answer —
the rows of ``test_files``, beside the code, under a test root, or bound by a node's
``tests:`` list — and nothing here classifies a file a second time.

**The rule.** An edge is from tests when it has at least one importer and every importer
is a recorded test. One importer that is not a test makes it a code edge: the code
dependency exists whatever the tests do, and calling it a test edge would let a rule that
excludes test edges pass over a real one. An edge the graph YAML declares keeps its row
(``INSERT OR IGNORE``) and is never marked, whatever imports also derive it.

What a rule does with the attribute is the rule's: a layer rule includes or excludes test
edges by its ``test_edges:`` key (:mod:`beadloom.graph.rules.layer_reach`).
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

from beadloom.infrastructure.db import FROM_TESTS_COLUMN

if TYPE_CHECKING:
    from collections.abc import Collection, Mapping

#: A derived edge, ``(src_ref_id, dst_ref_id)``.
Edge = tuple[str, str]


def recorded_test_paths(conn: sqlite3.Connection) -> frozenset[str]:
    """Every file the test index recorded, by path; empty for an index without the table."""
    try:
        rows = conn.execute("SELECT path FROM test_files").fetchall()
    except sqlite3.OperationalError:
        return frozenset()
    return frozenset(str(row[0]) for row in rows)


def edges_from_tests_only(
    importers: Mapping[Edge, Collection[str]], test_files: Collection[str]
) -> frozenset[Edge]:
    """The edges of *importers* every importing file of which is in *test_files*.

    *importers* maps each derived edge to the files whose imports derive it. An edge with
    no importer is not from tests: there is nothing a test imported.
    """
    return frozenset(
        edge
        for edge, files in importers.items()
        if files and all(path in test_files for path in files)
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
