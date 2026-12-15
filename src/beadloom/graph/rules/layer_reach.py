# beadloom:domain=graph
# beadloom:feature=rule-engine
"""How much of its edge set a layer rule actually judged, and how it says so.

``architecture-layers`` is this project's only machine check that dependencies
run in the declared direction, and it ships at ``severity: error``, so what it
evaluates decides whether ``main`` is mergeable. Measured on this repository at
``aa4bfad4`` it judged **16 of 362** live ``depends_on`` edges: it read a node's
OWN tags and passed over every edge whose ends carried none. The green line said
``0 violations, 16 rules evaluated`` — the same words it would say for 362 of
362.

This module is what makes the two readable apart. It counts the edge set the
rule was handed against the layer each end is IN — its own tag, else the nearest
``part_of`` container that declares one, which is what the rule decides on since
BDL-070 B3 — and states the fraction as a finding. Measured on this repository
2026-09-13, after inheritance shipped: **357 of 365**.

**A finding, not a clause in the summary line**, following
:func:`~beadloom.graph.rules.scenario_coverage._population_statement`: the TUI's
lint panel and the debt report call the evaluators directly and never see a
:class:`~beadloom.graph.linter.LintResult`, so a clause in the summary cannot
reach them.

**Always ``warn``, never the rule's declared severity.** ``architecture-layers``
declares ``error`` here and in every project that copied this rules file, and a
statement about a rule's REACH is not a boundary breach. Emitting it at the
declared severity would turn a green Gate red on upgrade for a graph nobody
changed, which is the one thing this epic's release order exists to prevent.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.graph.rules.cycles import _live_lifecycle_clause
from beadloom.graph.rules.layers import layer_of, layer_population, within_scope
from beadloom.graph.rules.node_tags import node_tags
from beadloom.graph.rules.types import TEST_EDGES_EXCLUDE, Violation
from beadloom.infrastructure.db import FROM_TESTS_COLUMN, from_tests_column

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Collection, Mapping, Sequence

    from beadloom.graph.rules.layers import LayerPopulation
    from beadloom.graph.rules.types import LayerRule

#: The rule type a population statement carries. It is NOT ``rule_liveness``:
#: ``lint`` counts a rule with a liveness finding as INERT, and a rule that
#: judged 16 edges is not a rule that could not fire. Two different facts, two
#: different types, so the counter that reports one cannot pick up the other.
LAYER_POPULATION_RULE_TYPE = "layer_population"


@dataclass(frozen=True)
class LayerReach:
    """What one layer rule could see, and how much of it there was.

    ``population`` is what the rule DECIDES on: an edge is judged when both ends
    are in a declared layer, by their own tag or by the nearest ``part_of``
    container that carries one. One population and not two, because since
    BDL-070 B3 there is one predicate — reporting a second figure beside it
    would be a second answer to "how much did the rule judge", which is the
    shape this epic was opened to remove.
    """

    rule_name: str
    edge_kind: str
    population: LayerPopulation
    #: How many of the edges the rule was handed only tests import through
    #: (BDL-UX #338). Zero under ``test_edges: exclude``, which hands it none.
    from_tests: int = 0
    #: How many edges ``test_edges: exclude`` left out of the rule. They are in no
    #: other count here, because the rule was never handed them.
    excluded_tests: int = 0

    def to_dict(self) -> dict[str, object]:
        """JSON-ready mapping for ``lint --format json``.

        Flat, because the common read — "how much did it judge" — is one lookup
        and a nested object would make it two.
        """
        return {
            "rule": self.rule_name,
            "edge_kind": self.edge_kind,
            "evaluated": self.population.evaluated,
            "total": self.population.total,
            "skipped_untagged": self.population.skipped_untagged,
            "from_tests": self.from_tests,
            "excluded_tests": self.excluded_tests,
        }


@dataclass(frozen=True)
class HandedEdges:
    """The edges a layer rule is handed, after its ``test_edges:`` key (BDL-UX #338).

    ``from_tests`` counts the handed edges only tests import through; ``excluded``
    counts the ones ``test_edges: exclude`` kept back. The two cannot both be non-zero.
    """

    edges: tuple[tuple[str, str], ...]
    from_tests: int
    excluded: int


def handed_edges(
    rule: LayerRule,
    edges: Sequence[tuple[str, str]],
    test_edges: Collection[tuple[str, str]],
) -> HandedEdges:
    """Apply *rule*'s ``test_edges:`` to *edges*, given the ones only tests import through.

    Pure, like :func:`reach_of`. Called on an edge set already narrowed to the rule's
    scope, so an edge outside the scope is neither judged nor counted as excluded.
    """
    if rule.test_edges == TEST_EDGES_EXCLUDE:
        kept = tuple(edge for edge in edges if edge not in test_edges)
        return HandedEdges(edges=kept, from_tests=0, excluded=len(edges) - len(kept))
    return HandedEdges(
        edges=tuple(edges),
        from_tests=sum(1 for edge in edges if edge in test_edges),
        excluded=0,
    )


def live_test_edges_of_kind(
    conn: sqlite3.Connection, edge_kind: str
) -> frozenset[tuple[str, str]]:
    """The live edges of *edge_kind* only tests import through (``edges.from_tests``).

    Empty for an index written before the column existed, whose edges are all from
    code until the next reindex records them.
    """
    from_tests = from_tests_column(conn)
    if from_tests != FROM_TESTS_COLUMN:
        return frozenset()
    life_clause, life_params = _live_lifecycle_clause(conn)
    rows = conn.execute(
        f"SELECT src_ref_id, dst_ref_id FROM edges WHERE kind = ? AND {from_tests} = 1"  # noqa: S608
        f"{life_clause}",
        (edge_kind, *life_params),
    ).fetchall()
    return frozenset((str(row[0]), str(row[1])) for row in rows)


def part_of_parents(conn: sqlite3.Connection) -> dict[str, set[str]]:
    """Each node's DIRECT ``part_of`` containers.

    Lifecycle is deliberately not filtered, matching
    :func:`beadloom.graph.import_resolver._part_of_ancestors`: containment is
    structure rather than a live dependency, and two readers filtering it
    differently would be a second answer to "what is this node inside" — the
    exact shape this epic was opened to remove. A node that is ``part_of``
    itself, the convention this project's root service follows, is not its own
    parent.
    """
    parents: dict[str, set[str]] = {}
    for row in conn.execute("SELECT src_ref_id, dst_ref_id FROM edges WHERE kind = 'part_of'"):
        child, parent = str(row[0]), str(row[1])
        if child != parent:
            parents.setdefault(child, set()).add(parent)
    return parents


def live_edges_of_kind(conn: sqlite3.Connection, edge_kind: str) -> list[tuple[str, str]]:
    """The live edges of *edge_kind* — the set a layer rule is handed.

    ``planned`` / ``deprecated`` / ``dead`` edges are intent or history, not a
    live layering violation, and this reads the same set the rule decides over
    so the population and the verdict cannot be taken from different graphs.
    """
    life_clause, life_params = _live_lifecycle_clause(conn)
    rows = conn.execute(
        f"SELECT src_ref_id, dst_ref_id FROM edges WHERE kind = ?{life_clause}",  # noqa: S608
        (edge_kind, *life_params),
    ).fetchall()
    return [(str(row[0]), str(row[1])) for row in rows]


def reach_of(
    rule: LayerRule,
    edges: Sequence[tuple[str, str]],
    parents: Mapping[str, Collection[str]],
    tags: Mapping[str, Collection[str]],
    *,
    test_edges: Collection[tuple[str, str]] = frozenset(),
) -> LayerReach:
    """Count *edges* against the declaration, without reading the graph.

    Pure, so the arithmetic is testable on a shape rather than on a database.

    A scoped rule counts its subtree only (BDL-080 S1b): an edge with an end
    outside the scope is not the rule's to judge, so it is not in the total
    either. *edges* and *tags* are the whole graph's, and are narrowed here by
    :func:`~beadloom.graph.rules.layers.within_scope`; a caller that has
    narrowed them already counts with :func:`scoped_reach` instead, so a
    subtree is walked once per rule (review ``beadloom-m7xq`` finding 5).

    *test_edges* are the edges only tests import through; the rule's ``test_edges:``
    key decides, inside the scope, whether they are handed to it (:func:`handed_edges`).
    """
    scoped_edges, scoped_tags = within_scope(rule.scope, edges, parents, tags)
    handed = handed_edges(rule, scoped_edges, test_edges)
    return scoped_reach(rule, handed, parents, scoped_tags)


def scoped_reach(
    rule: LayerRule,
    handed: HandedEdges,
    parents: Mapping[str, Collection[str]],
    scoped_tags: Mapping[str, Collection[str]],
) -> LayerReach:
    """Count the edges a rule was handed, narrowed by its scope and its ``test_edges:``.

    The evaluator narrows a scoped rule once and hands every statement it makes
    the same edges and tags, so its count is taken here rather than through
    :func:`reach_of`, which would walk the subtree again.
    """
    return LayerReach(
        rule_name=rule.name,
        edge_kind=rule.edge_kind,
        population=layer_population(
            handed.edges, lambda ref_id: layer_of(ref_id, rule.layers, parents, scoped_tags)
        ),
        from_tests=handed.from_tests,
        excluded_tests=handed.excluded,
    )


def layer_rule_reach(conn: sqlite3.Connection, rule: LayerRule) -> LayerReach:
    """The reach of *rule* over the graph in *conn*.

    The entry point for a reader that wants the numbers without running the
    rule — the lint summary, the Gate line, the TUI panel and the agent prime
    header all state a population they do not decide.
    """
    return reach_of(
        rule,
        live_edges_of_kind(conn, rule.edge_kind),
        part_of_parents(conn),
        node_tags(conn).as_mapping(),
        test_edges=live_test_edges_of_kind(conn, rule.edge_kind),
    )


def layer_rule_reaches(
    conn: sqlite3.Connection, rules: Sequence[LayerRule]
) -> list[LayerReach]:
    """The reach of every rule in *rules*, in declaration order.

    The containment map and the tag map are read ONCE for the whole list rather
    than once per rule, which is what :func:`layer_rule_reach` would do called
    in a loop. The two agree rule by rule — they hand the same three inputs to
    :func:`reach_of` — and a test holds that, because "the fast one" and "the
    correct one" being different functions is how a population comes to depend
    on which caller asked.

    Once for the whole list, and a second time inside the evaluation:
    :func:`beadloom.graph.linter._evaluate` calls this and then calls
    ``evaluate_all``, which builds both maps again for
    :func:`~beadloom.graph.rules.evaluators.evaluate_layer_rules`. Two extra
    queries per lint run, stated here because a reader of this docstring alone
    would take "read ONCE" to be a claim about the run.
    """
    if not rules:
        return []
    parents = part_of_parents(conn)
    tags = node_tags(conn).as_mapping()
    return [
        reach_of(
            rule,
            live_edges_of_kind(conn, rule.edge_kind),
            parents,
            tags,
            test_edges=live_test_edges_of_kind(conn, rule.edge_kind),
        )
        for rule in rules
    ]


def population_statement(rule: LayerRule, reach: LayerReach) -> list[Violation]:
    """State how much of its edge set the rule judged — once per rule.

    Silent in two cases, each for its own reason. When the rule was handed no
    edge of its kind there is no population to report, and a rule that can look
    at nothing is already the subject of a liveness finding; saying it twice is
    the affirm-it-twice defect this project has filed before. When the rule
    reached every edge it was handed there is nothing it could not see, and a
    line saying so on every run of every project is the noise that trains a
    reader to skip the one that matters.

    A rule that reached NOTHING is not silent: zero of N is the case where "the
    rule found nothing wrong" and "the rule never looked" are the same output,
    and it is reported once for the rule rather than once for each edge that
    went unjudged.
    """
    if reach.population.total == 0 or reach.population.skipped_untagged == 0:
        return []
    message = (
        f"this rule evaluated {reach.population.evaluated} of {reach.population.total} "
        f"live `{reach.edge_kind}` edge(s) and skipped {reach.population.skipped_untagged} "
        f"for an end in no declared layer"
    )
    return [
        Violation(
            rule_name=rule.name,
            rule_description=rule.description,
            rule_type=LAYER_POPULATION_RULE_TYPE,
            severity="warn",
            file_path=None,
            line_number=None,
            from_ref_id=None,
            to_ref_id=None,
            message=message,
            remediation=(
                f"read the first number as the reach a green result claims: the other "
                f"{reach.population.skipped_untagged} edge(s) were not judged, which is a "
                f"different fact from being clean — tag the ends that carry no layer, or "
                f"place them inside a `part_of` container that declares one"
            ),
        )
    ]


def stated_populations(reaches: Sequence[LayerReach]) -> list[LayerReach]:
    """The reaches there is anything to say about.

    A rule handed no edge of its kind has no denominator: liveness already
    reports that it could not fire, and a second way of saying it is the
    affirm-it-twice shape this project has filed before. Every surface filters
    the same way through this one function, so "nothing to state" cannot mean
    one thing on the Gate line and another in `prime`.
    """
    return [reach for reach in reaches if reach.population.total]


def population_phrase(reach: LayerReach) -> str:
    """One reach as a clause, for a surface that states it in passing.

    The short form, as distinct from the finding's message: a clause that sits
    on a line somebody is already reading names the rule, the fraction and the
    edge kind and stops, while the finding has room to say what the unjudged
    edges mean and what to do about them.

    It names the edges only tests import through and the ones ``test_edges:
    exclude`` left out on every run, zero included (BDL-UX #338, the owner's
    ruling of 2026-10-21): a count printed only above zero cannot be told from a
    count nobody took.

    Written ONCE because six surfaces state it — the rich summary line, the
    GitHub notice, the Gate's lint step, `prime`'s health line, the debt report
    and the MCP tool's JSON. Six wordings of one fact is the shape this epic
    exists to remove, at the scale of a sentence.
    """
    return (
        f"{reach.rule_name} judged {reach.population.evaluated} of "
        f"{reach.population.total} live {reach.edge_kind} edge(s), "
        f"{reach.from_tests} from tests only, {reach.excluded_tests} test edge(s) excluded"
    )
