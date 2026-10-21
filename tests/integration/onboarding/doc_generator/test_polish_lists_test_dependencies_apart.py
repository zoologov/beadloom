"""``docs polish`` keeps an edge only tests import through out of a node's code dependencies.

BDL-083 S4, BDL-UX #338 (the third clause), ``beadloom-ba9w.31``: the polish data is what the
tech-writer refreshes a node's document from, and it listed a test edge under ``depends_on``
and ``used_by``, so the refreshed document described a test as a dependency of the code. An
edge whose ``edges.from_tests`` is 1 goes to ``test_depends_on`` / ``test_used_by`` instead,
keys present only when they hold an edge; the text names them on lines of their own; the
instructions ask for a heading of their own only when a node carries one.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING, Any

import yaml

from beadloom.infrastructure.db import create_schema
from beadloom.onboarding.doc_generator import format_polish_text, generate_polish_data

if TYPE_CHECKING:
    from pathlib import Path

#: The three components of the graph, all under one root service.
_NODES = ("styles", "metric", "panel")


def _project(root: Path, *, test_edge: bool = True) -> Path:
    graph_dir = root / ".beadloom" / "_graph"
    graph_dir.mkdir(parents=True)
    graph: dict[str, Any] = {
        "nodes": [
            {"ref_id": "app", "kind": "service", "source": "", "summary": "Root"},
            *(
                {"ref_id": r, "kind": "component", "summary": r, "source": f"src/{r}/"}
                for r in _NODES
            ),
        ],
        "edges": [{"src": r, "dst": "app", "kind": "part_of"} for r in _NODES],
    }
    (graph_dir / "services.yml").write_text(yaml.safe_dump(graph), encoding="utf-8")
    conn = sqlite3.connect(root / ".beadloom" / "beadloom.db")
    create_schema(conn)
    for ref_id in ("app", *_NODES):
        conn.execute(
            "INSERT INTO nodes (ref_id, kind, summary) VALUES (?, 'component', '')", (ref_id,)
        )
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind) VALUES ('panel', 'metric', 'depends_on')"
    )
    if test_edge:
        conn.execute(
            "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
            "VALUES ('styles', 'metric', 'depends_on', 1)"
        )
    conn.commit()
    conn.close()
    return root


def _nodes(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(node["ref_id"]): node for node in data["nodes"]}


def test_a_test_edge_is_kept_out_of_the_code_dependencies(tmp_path: Path) -> None:
    nodes = _nodes(generate_polish_data(_project(tmp_path)))

    assert (nodes["styles"]["depends_on"], nodes["styles"].get("test_depends_on")) == (
        [],
        ["metric"],
    )
    assert (nodes["metric"]["used_by"], nodes["metric"].get("test_used_by")) == (
        ["panel"],
        ["styles"],
    )
    assert "test_depends_on" not in nodes["panel"]
    assert "test_used_by" not in nodes["panel"]


def test_the_text_names_the_test_dependencies_on_lines_of_their_own(tmp_path: Path) -> None:
    text = format_polish_text(generate_polish_data(_project(tmp_path)))

    lines = [line.strip() for line in text.splitlines()]
    assert "Test dependencies: metric" in lines
    assert "Test dependents: styles" in lines
    assert "Used by: panel" in lines


def test_the_instructions_ask_for_a_heading_only_when_a_node_has_test_dependencies(
    tmp_path: Path,
) -> None:
    with_tests = generate_polish_data(_project(tmp_path / "with"))
    without = generate_polish_data(_project(tmp_path / "without", test_edge=False))

    assert "under a heading of their own" in with_tests["instructions"]
    assert "under a heading of their own" not in without["instructions"]
    assert all("test_depends_on" not in node for node in without["nodes"])
    assert "Test dependencies" not in format_polish_text(without)
