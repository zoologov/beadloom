"""A layer rule includes or excludes the edges only tests import through, and says which.

BDL-083 S4, BDL-UX #338, ``beadloom-rq15``, the owner's ruling of 2026-10-21:

- a layer rule takes ``test_edges: include | exclude``; any other value is a load error that
  names the rule and both values;
- absent, it includes them, which is the verdict every rule gave before the key existed;
- an excluded edge is not handed to the rule at all, so it is in no count the rule states
  and no finding it makes, and it stays in the graph;
- the population names the edges from tests only and the edges excluded whenever the rule
  is stated, zero included: a green that names its population is a measurement.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.graph.linter import LintResult, format_porcelain
from beadloom.graph.rules.evaluators import evaluate_layer_rules
from beadloom.graph.rules.layer_reach import (
    LayerReach,
    handed_edges,
    layer_rule_reach,
    population_phrase,
    reach_of,
)
from beadloom.graph.rules.layers import LayerPopulation
from beadloom.graph.rules.loader import load_rules
from beadloom.graph.rules.types import (
    LAYER_EDGE_RULE_TYPE,
    TEST_EDGES_EXCLUDE,
    TEST_EDGES_INCLUDE,
    LayerDef,
    LayerRule,
)
from tests.support.in_memory_graph import add_edge, add_node, open_graph

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

TIERS = (LayerDef(name="web", tag="tier-web"), LayerDef(name="store", tag="tier-store"))
TAGS = {"web": {"tier-web"}, "store": {"tier-store"}, "web2": {"tier-web"}}
CODE_EDGE = ("web", "store")
TEST_EDGE = ("web2", "store")
UPWARD_TEST_EDGE = ("store", "web2")

_RULES_HEAD = """version: 3
rules:
  - name: tier-order
    description: web above store
    layers:
      - name: web
        tag: tier-web
      - name: store
        tag: tier-store
    enforce: top-down
    edge_kind: depends_on
"""


def _rule(test_edges: str = TEST_EDGES_INCLUDE) -> LayerRule:
    return LayerRule(
        name="tier-order",
        description="web above store",
        layers=TIERS,
        enforce="top-down",
        edge_kind="depends_on",
        test_edges=test_edges,
    )


def _load(tmp_path: Path, extra: str = "") -> list[object]:
    path = tmp_path / "rules.yml"
    path.write_text(_RULES_HEAD + extra, encoding="utf-8")
    return list(load_rules(path))


class TestTheKey:
    def test_absent_it_includes_test_edges(self, tmp_path: Path) -> None:
        [rule] = _load(tmp_path)
        assert isinstance(rule, LayerRule)
        assert rule.test_edges == TEST_EDGES_INCLUDE

    @pytest.mark.parametrize("value", [TEST_EDGES_INCLUDE, TEST_EDGES_EXCLUDE])
    def test_either_value_is_read(self, tmp_path: Path, value: str) -> None:
        [rule] = _load(tmp_path, f"    test_edges: {value}\n")
        assert isinstance(rule, LayerRule)
        assert rule.test_edges == value

    @pytest.mark.parametrize("value", ["sometimes", "true", "[exclude]", "''"])
    def test_any_other_value_is_a_load_error_naming_the_rule_and_both_values(
        self, tmp_path: Path, value: str
    ) -> None:
        with pytest.raises(ValueError, match="tier-order") as raised:
            _load(tmp_path, f"    test_edges: {value}\n")
        assert "'include'" in str(raised.value)
        assert "'exclude'" in str(raised.value)


class TestTheEdgesARuleIsHanded:
    def test_include_hands_every_edge_and_counts_the_test_edges(self) -> None:
        handed = handed_edges(_rule(), [CODE_EDGE, TEST_EDGE], frozenset({TEST_EDGE}))
        assert (handed.edges, handed.from_tests, handed.excluded) == (
            (CODE_EDGE, TEST_EDGE),
            1,
            0,
        )

    def test_exclude_hands_the_code_edges_and_counts_what_it_left_out(self) -> None:
        handed = handed_edges(
            _rule(TEST_EDGES_EXCLUDE), [CODE_EDGE, TEST_EDGE], frozenset({TEST_EDGE})
        )
        assert (handed.edges, handed.from_tests, handed.excluded) == ((CODE_EDGE,), 0, 1)

    def test_a_test_edge_outside_the_scope_is_neither_judged_nor_excluded(self) -> None:
        reach = reach_of(
            LayerRule(
                name="tier-order",
                description="",
                layers=TIERS,
                enforce="top-down",
                edge_kind="depends_on",
                scope="web",
                test_edges=TEST_EDGES_EXCLUDE,
            ),
            [CODE_EDGE, TEST_EDGE],
            {"store": {"web"}},
            TAGS,
            test_edges=frozenset({TEST_EDGE}),
        )
        assert (reach.population.total, reach.excluded_tests) == (1, 0)


class TestThePopulation:
    def test_the_reach_counts_the_test_edges_it_was_handed(self) -> None:
        reach = reach_of(_rule(), [CODE_EDGE, TEST_EDGE], {}, TAGS, test_edges={TEST_EDGE})
        assert (reach.population.evaluated, reach.from_tests, reach.excluded_tests) == (2, 1, 0)

    def test_the_phrase_names_both_counts_at_zero(self) -> None:
        reach = LayerReach(
            rule_name="tier-order",
            edge_kind="depends_on",
            population=LayerPopulation(evaluated=3, skipped_untagged=0),
        )
        assert population_phrase(reach) == (
            "tier-order judged 3 of 3 live depends_on edge(s), "
            "0 from tests only, 0 test edge(s) excluded"
        )
        assert reach.to_dict()["from_tests"] == 0
        assert reach.to_dict()["excluded_tests"] == 0

    def test_the_porcelain_record_carries_both_counts(self) -> None:
        reach = LayerReach(
            rule_name="tier-order",
            edge_kind="depends_on",
            population=LayerPopulation(evaluated=6, skipped_untagged=2),
            from_tests=0,
            excluded_tests=1,
        )
        result = LintResult(layer_populations=[reach])
        assert format_porcelain(result).splitlines()[0] == (
            "# layer_population:tier-order:depends_on:6:8:2:0:1"
        )


def _graph(*, upward_test_edge: bool = False) -> sqlite3.Connection:
    conn = open_graph()
    for ref_id, tags in TAGS.items():
        add_node(conn, ref_id, "component", *sorted(tags))
    add_edge(conn, *CODE_EDGE, "depends_on")
    test_edge = UPWARD_TEST_EDGE if upward_test_edge else TEST_EDGE
    conn.execute(
        "INSERT INTO edges (src_ref_id, dst_ref_id, kind, from_tests) "
        "VALUES (?, ?, 'depends_on', 1)",
        test_edge,
    )
    return conn


class TestTheVerdict:
    def test_by_default_a_test_edge_against_the_order_is_a_finding(self) -> None:
        conn = _graph(upward_test_edge=True)
        found = [
            (v.from_ref_id, v.to_ref_id)
            for v in evaluate_layer_rules(conn, [_rule()])
            if v.rule_type == LAYER_EDGE_RULE_TYPE
        ]
        assert found == [UPWARD_TEST_EDGE]

    def test_excluded_it_is_no_finding_and_stays_in_the_graph(self) -> None:
        conn = _graph(upward_test_edge=True)
        violations = evaluate_layer_rules(conn, [_rule(TEST_EDGES_EXCLUDE)])
        assert not [v for v in violations if v.rule_type == LAYER_EDGE_RULE_TYPE]
        row = conn.execute(
            "SELECT from_tests FROM edges WHERE src_ref_id = ? AND dst_ref_id = ?",
            UPWARD_TEST_EDGE,
        ).fetchone()
        assert tuple(row) == (1,)

    def test_the_reach_read_from_the_index_counts_what_the_verdict_saw(self) -> None:
        conn = _graph()
        included = layer_rule_reach(conn, _rule())
        excluded = layer_rule_reach(conn, _rule(TEST_EDGES_EXCLUDE))
        assert (included.population.total, included.from_tests, included.excluded_tests) == (
            2,
            1,
            0,
        )
        assert (excluded.population.total, excluded.from_tests, excluded.excluded_tests) == (
            1,
            0,
            1,
        )
