"""``beadloom export`` carries ``from_tests`` on an edge only tests import through.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``, the owner's ruling of 2026-10-21: the attribute
is a field of the federation export. Additive, as ``via`` and ``contract`` are: an edge from
code has no ``from_tests`` key, so the export of a project without test edges is
byte-identical to before. The hub tolerates the field and carries it onto the federated
edge, so a federated graph tells a satellite's test edge from its code edge as well.
"""

from __future__ import annotations

import sqlite3

from beadloom.graph.federation import aggregate_exports, build_export
from tests.support.in_memory_graph import add_node, open_graph


def _graph(repo_prefix: str) -> sqlite3.Connection:
    conn = open_graph()
    for ref_id in ("styles", "metric", "panel"):
        add_node(conn, f"{repo_prefix}{ref_id}", "component")
    for src, dst, from_tests in (("styles", "metric", 1), ("panel", "metric", 0)):
        conn.execute(
            "INSERT INTO edges (src_ref_id, dst_ref_id, kind, extra, from_tests) "
            "VALUES (?, ?, 'depends_on', '{\"derived\": \"imports\"}', ?)",
            (f"{repo_prefix}{src}", f"{repo_prefix}{dst}", from_tests),
        )
    return conn


def _export(conn: sqlite3.Connection, repo: str) -> dict[str, object]:
    return build_export(
        conn, repo=repo, commit_sha=None, exported_at="2026-10-21", generator="test"
    )


def _edges_by_src(export: dict[str, object]) -> dict[str, dict[str, object]]:
    edges = export["edges"]
    assert isinstance(edges, list)
    return {str(edge["src"]): edge for edge in edges}


def test_an_edge_only_tests_import_through_exports_from_tests_true() -> None:
    by_src = _edges_by_src(_export(_graph(""), "probe"))

    assert by_src["styles"]["from_tests"] is True


def test_an_edge_from_code_exports_no_from_tests_key() -> None:
    by_src = _edges_by_src(_export(_graph(""), "probe"))

    assert set(by_src["panel"]) == {"src", "dst", "kind", "lifecycle"}


def test_an_index_without_the_column_exports_every_edge_as_from_code() -> None:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE nodes (ref_id, kind, summary, source, lifecycle)")
    conn.execute("CREATE TABLE edges (src_ref_id, dst_ref_id, kind, extra, lifecycle)")
    conn.execute("INSERT INTO edges VALUES ('a', 'b', 'depends_on', '{}', 'active')")

    [edge] = _edges_by_src(_export(conn, "probe")).values()

    assert "from_tests" not in edge


def test_the_hub_carries_from_tests_onto_the_federated_edge() -> None:
    federated = aggregate_exports(
        [_export(_graph(""), "web"), _export(_graph(""), "api")], now="2026-10-21T00:00:00Z"
    )

    marked = {
        (str(edge["src"]), str(edge["dst"]))
        for edge in federated.edges
        if edge.get("from_tests") is True
    }
    unmarked = [edge for edge in federated.edges if str(edge["src"]).endswith(":panel")]

    assert marked == {("@web:styles", "@web:metric"), ("@api:styles", "@api:metric")}
    assert unmarked
    assert all("from_tests" not in edge for edge in unmarked)
