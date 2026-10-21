# beadloom:domain=application
# beadloom:feature=reindex
"""Reindex rules loading: serialize parsed architecture rules into the DB.

This module owns one responsibility — translating the typed ``Rule`` objects
produced by :mod:`beadloom.graph.rules` into the JSON rows of the ``rules``
table. It serializes each rule type (and its ``NodeMatcher`` operands) to a
JSON-safe dict and inserts them, recording the count on the result.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

    from beadloom.application.reindex.models import ReindexResult


def _serialize_node_matcher(matcher: object) -> dict[str, object]:
    """Serialize a NodeMatcher to a JSON-safe dict (non-None fields only)."""
    from beadloom.graph.rule_engine import NodeMatcher

    assert isinstance(matcher, NodeMatcher)
    result: dict[str, object] = {}
    if matcher.ref_id is not None:
        result["ref_id"] = matcher.ref_id
    if matcher.kind is not None:
        result["kind"] = matcher.kind
    if matcher.tag is not None:
        result["tag"] = matcher.tag
    if matcher.tag_prefix is not None:
        result["tag_prefix"] = matcher.tag_prefix
    if matcher.exclude is not None:
        result["exclude"] = list(matcher.exclude)
    return result


def _serialize_rule(rule: object) -> tuple[str, dict[str, object]]:
    """Serialize a parsed Rule object to (rule_type, rule_json_dict).

    Supports all v3 rule types: DenyRule, RequireRule, CycleRule,
    ImportBoundaryRule, ForbidEdgeRule, LayerRule, CardinalityRule,
    UnregisteredFeatureCandidateRule, ModuleCoverageRule, ScenarioCoverageRule,
    DocAreaCoherenceRule, SummaryFactsRule, the three suite rules
    (TestBindingRule, TestImportBoundaryRule, ScenarioBindingRule) and the two FSD
    slice rules (SlicePublicApiRule, SliceShapeRule).
    """
    from beadloom.graph.rule_engine import (
        TEST_EDGES_INCLUDE,
        CardinalityRule,
        CycleRule,
        DenyRule,
        DocAreaCoherenceRule,
        ForbidEdgeRule,
        ImportBoundaryRule,
        LayerRule,
        ModuleCoverageRule,
        RequireRule,
        ScenarioCoverageRule,
        SummaryFactsRule,
        UnregisteredFeatureCandidateRule,
    )
    from beadloom.graph.rules import (
        ScenarioBindingRule,
        SlicePublicApiRule,
        SliceShapeRule,
        TestBindingRule,
        TestImportBoundaryRule,
    )

    rule_def: dict[str, object]

    if isinstance(rule, DenyRule):
        rule_def = {
            "from": _serialize_node_matcher(rule.from_matcher),
            "to": _serialize_node_matcher(rule.to_matcher),
        }
        if rule.unless_edge:
            rule_def["unless_edge"] = list(rule.unless_edge)
        return ("deny", rule_def)

    if isinstance(rule, RequireRule):
        rule_def = {
            "for": _serialize_node_matcher(rule.for_matcher),
            "has_edge_to": _serialize_node_matcher(rule.has_edge_to),
        }
        if rule.edge_kind is not None:
            rule_def["edge_kind"] = rule.edge_kind
        return ("require", rule_def)

    if isinstance(rule, CycleRule):
        edge_kind: str | list[str] = (
            list(rule.edge_kind) if isinstance(rule.edge_kind, tuple) else rule.edge_kind
        )
        rule_def = {
            "edge_kind": edge_kind,
            "max_depth": rule.max_depth,
        }
        return ("forbid_cycles", rule_def)

    if isinstance(rule, LayerRule):
        rule_def = {
            "layers": [{"name": ld.name, "tag": ld.tag} for ld in rule.layers],
            "enforce": rule.enforce,
            "allow_skip": rule.allow_skip,
            "edge_kind": rule.edge_kind,
        }
        # The same-layer crossings the project has decided about. Carried into
        # the index since BDL-070 B4, because the architecture view reads its
        # layer rule from HERE and asks that rule which edges to draw red:
        # without the entries the site would flag crossings the Gate excuses,
        # and the two instruments would contradict each other in public. Written
        # only when there are entries, so the index of a project that excuses
        # none is unchanged.
        if rule.exempt:
            rule_def["exempt"] = [
                {
                    "from": exemption.from_glob,
                    "to": exemption.to_glob,
                    "reason": exemption.reason,
                    "until": exemption.until,
                }
                for exemption in rule.exempt
            ]
        # The container a scoped rule judges inside (BDL-080 S1b). The view reads
        # its rules from here, so a scope dropped on the way in would be one the
        # linter honours and the portal ignores. Written only when declared, so
        # the index of a project that declares none is unchanged.
        if rule.scope is not None:
            rule_def["scope"] = rule.scope
        # The name the portal shows the rule by (BDL-080 S1e), read by the view
        # from here like the scope; written only when declared, for the same reason.
        if rule.title is not None:
            rule_def["title"] = rule.title
        # Whether the rule judges the edges only tests import through (BDL-UX #338).
        # The view asks the indexed rule which edges to draw red, so an `exclude`
        # dropped here would be honoured by the Gate and ignored by the portal.
        # Written only when it is not the default, for the reason the scope is.
        if rule.test_edges != TEST_EDGES_INCLUDE:
            rule_def["test_edges"] = rule.test_edges
        return ("layers", rule_def)

    if isinstance(rule, CardinalityRule):
        rule_def = {
            "for": _serialize_node_matcher(rule.for_matcher),
        }
        if rule.max_symbols is not None:
            rule_def["max_symbols"] = rule.max_symbols
        if rule.max_files is not None:
            rule_def["max_files"] = rule.max_files
        if rule.min_doc_coverage is not None:
            rule_def["min_doc_coverage"] = rule.min_doc_coverage
        return ("cardinality", rule_def)

    if isinstance(rule, ImportBoundaryRule):
        rule_def = {
            "from_glob": rule.from_glob,
            "to_glob": rule.to_glob,
        }
        if rule.exempt:
            # Stored so the indexed rule is the whole rule: an exemption is part of
            # what the boundary currently means, and a reader of the `rules` table
            # must not see a stricter rule than the one that runs.
            rule_def["exempt"] = [
                {
                    "from": e.from_glob,
                    "to": e.to_glob,
                    "reason": e.reason,
                    "until": e.until,
                }
                for e in rule.exempt
            ]
        return ("forbid_import", rule_def)

    if isinstance(rule, ForbidEdgeRule):
        rule_def = {
            "from": _serialize_node_matcher(rule.from_matcher),
            "to": _serialize_node_matcher(rule.to_matcher),
        }
        if rule.edge_kind is not None:
            rule_def["edge_kind"] = rule.edge_kind
        return ("forbid_edge", rule_def)

    if isinstance(rule, UnregisteredFeatureCandidateRule):
        rule_def = {
            "for": _serialize_node_matcher(rule.for_matcher),
            "min_symbols": rule.min_symbols,
        }
        if rule.exclude:
            rule_def["exclude"] = list(rule.exclude)
        return ("unregistered_feature_candidate", rule_def)

    if isinstance(rule, ModuleCoverageRule):
        rule_def = {
            "source_root": rule.source_root,
            "min_symbols": rule.min_symbols,
        }
        if rule.exempt:
            rule_def["exempt"] = list(rule.exempt)
        return ("module_coverage", rule_def)

    if isinstance(rule, ScenarioCoverageRule):
        rule_def = {
            "for": _serialize_node_matcher(rule.for_matcher),
            "features": rule.features,
        }
        if rule.references:
            rule_def["references"] = list(rule.references)
        if rule.non_behavioural:
            # Stored so the indexed rule is the WHOLE rule: a node excused from
            # scenario coverage is part of what the rule currently means, and a
            # reader of the `rules` table must not see a stricter rule than the
            # one that runs (the same reasoning as `forbid_import.exempt`).
            rule_def["non_behavioural"] = [
                {"node": d.node, "reason": d.reason} for d in rule.non_behavioural
            ]
        return ("scenario_coverage", rule_def)

    if isinstance(rule, DocAreaCoherenceRule):
        # Stored so a reader of the `rules` table sees the whole rule: how much
        # agreement this project calls a convention is the rule, since the
        # convention itself is derived and there is no layout to store.
        rule_def = {
            "threshold": rule.threshold,
            "min_support": rule.min_support,
        }
        return ("doc_area_coherence", rule_def)

    if isinstance(rule, SummaryFactsRule):
        # The rule carries no configuration: the extraction and the comparison
        # both come from the documentation audit, so an empty definition IS the
        # whole rule and a reader of the `rules` table sees no less than runs.
        return ("summary_facts", {})

    if isinstance(rule, (TestBindingRule, TestImportBoundaryRule, ScenarioBindingRule)):
        return _serialize_suite_rule(rule)

    if isinstance(rule, SlicePublicApiRule):
        # The whole rule: which tags make a node a slice (BDL-080 S3c).
        return ("slice_public_api", {"tags": list(rule.tags)})

    if isinstance(rule, SliceShapeRule):
        # The segments and the discouraged names (BDL-082 S1b) are stored even when
        # defaulted, so a reader of the `rules` table sees the shape that runs rather
        # than having to know the default.
        return (
            "slice_shape",
            {
                "tags": list(rule.tags),
                "segments": list(rule.segments),
                "discouraged": list(rule.discouraged),
            },
        )

    # Should never happen with known Rule types, but guard against future additions.
    msg = f"Unknown rule type: {type(rule).__name__}"
    raise TypeError(msg)


def _listed(kind: str, exemptions: tuple[object, ...]) -> list[dict[str, object]]:
    """A suite rule's exemptions as stored: each carries its entries, reason and exit."""
    from beadloom.graph.rules import ListedExemption

    return [
        {kind: list(e.entries), "reason": e.reason, "until": e.until}
        for e in exemptions
        if isinstance(e, ListedExemption)
    ]


def _serialize_suite_rule(rule: object) -> tuple[str, dict[str, object]]:
    """The three rules that judge the test suite (BDL-074 C3), stored whole.

    Exemptions are stored with the rule for the reason ``forbid_import``'s are: a
    reader of the ``rules`` table must not see a stricter rule than the one that
    runs.
    """
    from beadloom.graph.rules import (
        ScenarioBindingRule,
        TestBindingRule,
        TestImportBoundaryRule,
    )

    rule_def: dict[str, object] = {}
    if isinstance(rule, TestBindingRule):
        if rule.files is not None:
            rule_def["files"] = rule.files
        if rule.for_matcher is not None:
            rule_def["for"] = _serialize_node_matcher(rule.for_matcher)
        exempt = _listed("files", rule.exempt_files) + _listed("nodes", rule.exempt_nodes)
        if exempt:
            rule_def["exempt"] = exempt
        return ("test_binding", rule_def)
    if isinstance(rule, TestImportBoundaryRule):
        rule_def = {"from_glob": rule.from_glob, "to_glob": rule.to_glob}
        if rule.of_matcher is not None:
            rule_def["of"] = _serialize_node_matcher(rule.of_matcher)
        if rule.exempt:
            rule_def["exempt"] = [
                {"from": e.from_glob, "to": e.to_glob, "reason": e.reason, "until": e.until}
                for e in rule.exempt
            ]
        return ("test_import_boundary", rule_def)
    assert isinstance(rule, ScenarioBindingRule)
    rule_def = {"features": rule.features}
    if rule.exempt:
        rule_def["exempt"] = _listed("files", rule.exempt)
    return ("scenario_binding", rule_def)


def _load_rules_into_db(
    rules_path: Path,
    conn: sqlite3.Connection,
    result: ReindexResult,
) -> None:
    """Load architecture rules from rules.yml into the rules table."""
    from beadloom.graph.rule_engine import load_rules

    try:
        rules = load_rules(rules_path)
    except ValueError as exc:
        result.errors.append(f"Rules loading error: {exc}")
        return

    for rule in rules:
        rule_type, rule_def = _serialize_rule(rule)

        conn.execute(
            "INSERT INTO rules (name, description, rule_type, rule_json, enabled) "
            "VALUES (?, ?, ?, ?, 1)",
            (rule.name, rule.description, rule_type, json.dumps(rule_def)),
        )
        result.rules_loaded += 1

    conn.commit()
