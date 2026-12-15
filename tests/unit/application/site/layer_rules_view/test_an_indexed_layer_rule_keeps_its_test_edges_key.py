"""A layer rule's ``test_edges:`` key reaches the index and the view reads it back.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``. The architecture view reads its layer rules from
the index and asks each which edges to draw red. A ``test_edges: exclude`` dropped on the way
in would leave the portal flagging a test edge the Gate excludes, so the reindex writes the
key, and writes it only when declared, so the index of a project that declares none is
unchanged. A value the view does not know reads as ``include``: the loader refused it before
it could be indexed, and including is what the rule did before the key existed.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from beadloom.application.reindex.rules_loader import _serialize_rule
from beadloom.application.site.layer_rules_view import declared_layer_rules
from beadloom.graph.rules.types import TEST_EDGES_EXCLUDE, TEST_EDGES_INCLUDE, LayerDef, LayerRule
from beadloom.infrastructure.db import create_schema, open_db

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterator
    from pathlib import Path


def _rule(test_edges: str) -> LayerRule:
    return LayerRule(
        name="fsd-layers",
        description="",
        layers=(LayerDef(name="app", tag="fsd-app"), LayerDef(name="shared", tag="fsd-shared")),
        enforce="top-down",
        edge_kind="depends_on",
        test_edges=test_edges,
    )


@pytest.fixture()
def conn(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    connection = open_db(tmp_path / "index.db")
    create_schema(connection)
    yield connection
    connection.close()


def _index(conn: sqlite3.Connection, definition: dict[str, object]) -> None:
    conn.execute(
        "INSERT INTO rules (name, description, rule_type, rule_json) "
        "VALUES ('fsd-layers', '', 'layers', ?)",
        (json.dumps(definition),),
    )
    conn.commit()


def test_an_excluding_rule_is_indexed_with_its_key_and_read_back(
    conn: sqlite3.Connection,
) -> None:
    rule_type, definition = _serialize_rule(_rule(TEST_EDGES_EXCLUDE))
    assert (rule_type, definition["test_edges"]) == ("layers", TEST_EDGES_EXCLUDE)

    _index(conn, definition)

    [read] = declared_layer_rules(conn)
    assert read.test_edges == TEST_EDGES_EXCLUDE


def test_an_including_rule_writes_no_key(conn: sqlite3.Connection) -> None:
    _rule_type, definition = _serialize_rule(_rule(TEST_EDGES_INCLUDE))
    assert "test_edges" not in definition

    _index(conn, definition)

    [read] = declared_layer_rules(conn)
    assert read.test_edges == TEST_EDGES_INCLUDE


def test_a_value_the_view_does_not_know_reads_as_include(conn: sqlite3.Connection) -> None:
    _rule_type, definition = _serialize_rule(_rule(TEST_EDGES_INCLUDE))
    _index(conn, {**definition, "test_edges": "sometimes"})

    [read] = declared_layer_rules(conn)
    assert read.test_edges == TEST_EDGES_INCLUDE
