# beadloom:domain=graph
# beadloom:feature=rule-engine
"""Architecture rule engine: parse rules.yml, validate, and evaluate against the graph DB.

This package decomposes the former ``graph/rule_engine.py`` monolith by
responsibility (BDL-059 S3, cohesion-driven):

- :mod:`.types` — constants, rule dataclasses, ``NodeMatcher``, ``Violation`` (the model).
- :mod:`.loader` — ``load_rules`` / ``validate_rules``
  (YAML -> typed rules + DB validation).
- :mod:`.evaluators` — per-rule-type evaluation
  (deny/require/import/forbid/layer/cardinality/coverage).
- :mod:`.slices` — the two Feature-Sliced Design slice rules (``slice_public_api``,
  ``slice_shape``); :mod:`.slice_units` reads the units they judge — slices, the segments
  of ``shared`` and ``app`` and their containers, slice groups.
- :mod:`.cross_imports` — FSD's ``@x`` notation: where an import lands in a slice, and the
  ``via: "@x"`` fact the reindex records on an edge and the layer rule reads.
- :mod:`.cycles` — colored (WHITE/GREY/BLACK) cycle detection + edge-liveness SQL helpers.

This ``__init__`` owns the :func:`evaluate_all` orchestration (dispatch by rule
kind + remediation post-pass + deterministic sort) and re-exports the public
surface so ``from beadloom.graph.rules import X`` is stable.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from beadloom.graph.rules.advisories import ADVISORY_RULE_TYPES, is_advisory
from beadloom.graph.rules.attribution import (
    FileAttribution,
    count_unattributed_import_files,
)
from beadloom.graph.rules.cross_imports import (
    VIA_CROSS_IMPORT,
    VIA_KEY,
    CrossImportFact,
    read_cross_import_facts,
)
from beadloom.graph.rules.cycles import evaluate_cycle_rules
from beadloom.graph.rules.doc_area import (
    DOC_AREA_RULE_TYPE,
    evaluate_doc_area_coherence_rules,
)
from beadloom.graph.rules.evaluators import (
    evaluate_cardinality_rules,
    evaluate_deny_rules,
    evaluate_forbid_edge_rules,
    evaluate_import_boundary_rules,
    evaluate_layer_rules,
    evaluate_module_coverage_rules,
    evaluate_require_rules,
    evaluate_unregistered_feature_candidate_rules,
)
from beadloom.graph.rules.exemptions import (
    EXPIRED_EXEMPTION_HINT,
    SuppressedCrossing,
    suppressed_crossings,
)
from beadloom.graph.rules.layer_edges import flagged_layer_edges
from beadloom.graph.rules.layer_reach import (
    LAYER_POPULATION_RULE_TYPE,
    LayerReach,
    layer_rule_reach,
    layer_rule_reaches,
    part_of_parents,
    population_phrase,
    stated_populations,
)
from beadloom.graph.rules.layers import (
    LayerPopulation,
    layer_membership,
    layer_of,
    own_layer_of,
    part_of_ancestors,
    part_of_generations,
    within_scope,
)
from beadloom.graph.rules.liveness import (
    INERT_RULE_HINT,
    evaluate_rule_liveness,
    inert_rule_names,
)
from beadloom.graph.rules.loader import (
    load_rules,
    validate_rules,
)
from beadloom.graph.rules.node_tags import NodeTags, node_tags
from beadloom.graph.rules.scenario_binding import (
    SCENARIO_BINDING_RULE_TYPE,
    evaluate_scenario_binding_rules,
)
from beadloom.graph.rules.scenario_coverage import (
    BEAD_NOT_VERIFIED,
    SCENARIO_COVERAGE_RULE_TYPE,
    evaluate_scenario_coverage_rules,
)
from beadloom.graph.rules.slice_units import is_index_file
from beadloom.graph.rules.slices import (
    SLICE_PUBLIC_API_RULE_TYPE,
    SLICE_SHAPE_RULE_TYPE,
    evaluate_slice_public_api_rules,
    evaluate_slice_shape_rules,
)
from beadloom.graph.rules.summary_facts import (
    SUMMARY_FACTS_RULE_TYPE,
    evaluate_summary_facts_rules,
)
from beadloom.graph.rules.test_binding import (
    TEST_BINDING_RULE_TYPE,
    evaluate_test_binding_rules,
)
from beadloom.graph.rules.test_import_boundary import (
    TEST_IMPORT_BOUNDARY_RULE_TYPE,
    evaluate_test_import_boundary_rules,
)
from beadloom.graph.rules.types import (
    DEFAULT_DISCOURAGED_SEGMENTS,
    DEFAULT_DOC_AREA_MIN_SUPPORT,
    DEFAULT_DOC_AREA_THRESHOLD,
    DEFAULT_SLICE_SEGMENTS,
    INFO_SEVERITY,
    LIVE_EDGE_LIFECYCLES,
    LIVENESS_RULE_TYPE,
    MATCHING_FORM_HINT,
    NOTHING_TO_BAN_RULE_TYPE,
    SUITE_POPULATION_RULE_TYPE,
    SUPPORTED_SCHEMA_VERSIONS,
    TEST_EDGES_EXCLUDE,
    TEST_EDGES_INCLUDE,
    VALID_EDGE_KINDS,
    VALID_NODE_KINDS,
    VALID_RULE_SEVERITIES,
    VALID_TEST_EDGES,
    CardinalityRule,
    CycleRule,
    DenyRule,
    DocAreaCoherenceRule,
    ForbidEdgeRule,
    ImportBoundaryRule,
    ImportExemption,
    LayerDef,
    LayerExemption,
    LayerRule,
    ListedExemption,
    ModuleCoverageRule,
    NodeMatcher,
    NonBehaviouralNode,
    RequireRule,
    Rule,
    ScenarioBindingRule,
    ScenarioCoverageRule,
    SlicePublicApiRule,
    SliceShapeRule,
    SummaryFactsRule,
    TestBindingRule,
    TestImportBoundaryRule,
    UnregisteredFeatureCandidateRule,
    Violation,
)

# The exit-condition vocabulary is re-exported from here so the public path
# `beadloom.graph.rules.exit_condition_deadline` goes on answering; the
# definition lives below this domain (BDL-070 B2), because `onboarding`
# declares an exit condition too and was importing a peer domain to read
# what one is.
from beadloom.infrastructure.exit_condition import exit_condition_deadline

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path


def _remediation_for(rule_type: str, violation: Violation) -> str | None:
    """Derive a templated, agent-actionable "how to fix" hint (BDL-039 F3 G2).

    Returns ``None`` when no specific hint applies for *rule_type* (so the
    field stays absent rather than carrying a vague placeholder). The hint
    names the concrete edge/node so an agent can act without re-reading the
    message prose.
    """
    src = violation.from_ref_id or "<source>"
    dst = violation.to_ref_id or "<target>"
    if rule_type in {"deny", "forbid_import", TEST_IMPORT_BOUNDARY_RULE_TYPE}:
        loc = violation.file_path or src
        return (
            f"remove the import `{src} -> {dst}` in `{loc}`, "
            f"or route it through an allowed intermediary"
        )
    if rule_type == "forbid":
        return f"remove the edge `{src} -> {dst}`, or route it via an allowed node"
    if rule_type == "cycle":
        return f"break the cycle by removing the edge `{src} -> {dst}`"
    if rule_type == "layer":
        return (
            f"`{src}` must not depend on upper-layer `{dst}`; "
            f"invert the dependency or extract a shared abstraction"
        )
    if rule_type == "cardinality":
        return f"`{src}` exceeds its limit ({violation.message}); split it into smaller nodes"
    if rule_type == "require":
        return f"add the required edge from `{src}` to a matching target node"
    if rule_type == "unregistered_feature_candidate":
        loc = violation.file_path or src
        return (
            f"model `{loc}` as a feature (add a node + `# beadloom:feature=` "
            f"annotation + SPEC.md), or accept it as domain-level plumbing "
            f"(list it in the domain README and add it to the rule's `exclude`)"
        )
    if rule_type == DOC_AREA_RULE_TYPE:
        # The evaluator always writes its own: the fix names the docs area the
        # graph agreed on, which a hint derived from the rule kind cannot know.
        return None
    if rule_type == SCENARIO_COVERAGE_RULE_TYPE:
        # The evaluator always writes its own: a scenario finding's remedy depends
        # on WHICH of the three bindings is missing, and a hint derived from the
        # rule kind alone could only restate the message.
        return None
    if rule_type == SLICE_PUBLIC_API_RULE_TYPE:
        loc = violation.file_path or src
        return (
            f"import `{dst}` through its index in `{loc}`, and export what the import "
            f"needs from that index if it does not yet"
        )
    if rule_type == SLICE_SHAPE_RULE_TYPE:
        return (
            f"move what the finding names into one of `{src}`'s segments, or into a "
            f"slice of its own when it is a business entity or feature of its own"
        )
    if rule_type == "module_coverage":
        loc = violation.file_path or src
        return (
            f"classify `{loc}`: model it as a feature or component (add a node + "
            f"`# beadloom:feature=`/`# beadloom:component=` annotation + a doc), "
            f"or add its path to the rule's `exempt` list if it is trivial glue"
        )
    return None


def _with_remediation(violation: Violation) -> Violation:
    """Return a copy of *violation* with its derived ``remediation`` populated.

    A remediation the evaluator already wrote is kept: it knows more than a hint
    derived from the rule kind alone (a liveness finding, for instance, carries
    the matching form the author got wrong).
    """
    if violation.remediation:
        return violation
    return replace(violation, remediation=_remediation_for(violation.rule_type, violation))


def evaluate_all(
    conn: sqlite3.Connection,
    rules: list[Rule],
    *,
    project_root: Path | None = None,
) -> list[Violation]:
    """Evaluate all rules and return sorted violations.

    Supports deny, require, cycle, import boundary, forbid edge, layer,
    and cardinality rules. Each violation is enriched with an agent-actionable
    ``remediation`` hint (BDL-039 F3 BEAD-02) as a deterministic post-pass.

    Every rule is ALSO checked for liveness: one that cannot fire — because its
    matcher, edge kind, threshold or source root selects nothing — is reported
    as a ``rule_liveness`` finding (``warn``) instead of counting as clean.

    *project_root* (default: cwd) roots the on-disk module enumeration the
    ``module-coverage`` rule uses to close the zero-symbol false-negative.
    """
    deny_rules: list[DenyRule] = []
    require_rules: list[RequireRule] = []
    cycle_rules: list[CycleRule] = []
    import_boundary_rules: list[ImportBoundaryRule] = []
    forbid_edge_rules: list[ForbidEdgeRule] = []
    layer_rules: list[LayerRule] = []
    cardinality_rules: list[CardinalityRule] = []
    unregistered_rules: list[UnregisteredFeatureCandidateRule] = []
    module_coverage_rules: list[ModuleCoverageRule] = []
    scenario_coverage_rules: list[ScenarioCoverageRule] = []
    doc_area_rules: list[DocAreaCoherenceRule] = []
    summary_facts_rules: list[SummaryFactsRule] = []
    test_binding_rules: list[TestBindingRule] = []
    test_import_rules: list[TestImportBoundaryRule] = []
    scenario_binding_rules: list[ScenarioBindingRule] = []
    slice_public_api_rules: list[SlicePublicApiRule] = []
    slice_shape_rules: list[SliceShapeRule] = []

    for rule in rules:
        if isinstance(rule, DenyRule):
            deny_rules.append(rule)
        elif isinstance(rule, RequireRule):
            require_rules.append(rule)
        elif isinstance(rule, CycleRule):
            cycle_rules.append(rule)
        elif isinstance(rule, ImportBoundaryRule):
            import_boundary_rules.append(rule)
        elif isinstance(rule, ForbidEdgeRule):
            forbid_edge_rules.append(rule)
        elif isinstance(rule, LayerRule):
            layer_rules.append(rule)
        elif isinstance(rule, CardinalityRule):
            cardinality_rules.append(rule)
        elif isinstance(rule, UnregisteredFeatureCandidateRule):
            unregistered_rules.append(rule)
        elif isinstance(rule, ModuleCoverageRule):
            module_coverage_rules.append(rule)
        elif isinstance(rule, ScenarioCoverageRule):
            scenario_coverage_rules.append(rule)
        elif isinstance(rule, DocAreaCoherenceRule):
            doc_area_rules.append(rule)
        elif isinstance(rule, SummaryFactsRule):
            summary_facts_rules.append(rule)
        elif isinstance(rule, TestBindingRule):
            test_binding_rules.append(rule)
        elif isinstance(rule, TestImportBoundaryRule):
            test_import_rules.append(rule)
        elif isinstance(rule, ScenarioBindingRule):
            scenario_binding_rules.append(rule)
        elif isinstance(rule, SlicePublicApiRule):
            slice_public_api_rules.append(rule)
        elif isinstance(rule, SliceShapeRule):
            slice_shape_rules.append(rule)

    violations = (
        evaluate_deny_rules(conn, deny_rules)
        + evaluate_require_rules(conn, require_rules)
        + evaluate_cycle_rules(conn, cycle_rules)
        + evaluate_import_boundary_rules(conn, import_boundary_rules)
        + evaluate_forbid_edge_rules(conn, forbid_edge_rules)
        + evaluate_layer_rules(conn, layer_rules)
        + evaluate_cardinality_rules(conn, cardinality_rules)
        + evaluate_unregistered_feature_candidate_rules(conn, unregistered_rules)
        + evaluate_module_coverage_rules(conn, module_coverage_rules, project_root=project_root)
        + evaluate_scenario_coverage_rules(
            conn, scenario_coverage_rules, project_root=project_root
        )
        + evaluate_doc_area_coherence_rules(conn, doc_area_rules)
        + evaluate_summary_facts_rules(
            conn, summary_facts_rules, project_root=project_root
        )
        + evaluate_test_binding_rules(
            conn,
            test_binding_rules,
            scenario_rules=tuple(rule.name for rule in scenario_binding_rules),
        )
        + evaluate_test_import_boundary_rules(conn, test_import_rules)
        + evaluate_scenario_binding_rules(
            conn, scenario_binding_rules, project_root=project_root
        )
        + evaluate_slice_public_api_rules(
            conn, slice_public_api_rules, project_root=project_root
        )
        + evaluate_slice_shape_rules(conn, slice_shape_rules, project_root=project_root)
        # Last: what the rules above could NOT look at. A rule with an empty
        # candidate set contributes 0 violations and 1 to `N rules evaluated`,
        # which reads exactly like a rule that passed (BDL-UX #172 / .48).
        + evaluate_rule_liveness(conn, rules, project_root=project_root)
    )

    # Enrich each violation with an agent-actionable remediation hint.
    violations = [_with_remediation(v) for v in violations]

    # Sort by rule_name, then file_path (None sorts first)
    violations.sort(key=lambda v: (v.rule_name, v.file_path or ""))

    return violations


__all__ = [
    "ADVISORY_RULE_TYPES",
    "BEAD_NOT_VERIFIED",
    "DEFAULT_DISCOURAGED_SEGMENTS",
    "DEFAULT_DOC_AREA_MIN_SUPPORT",
    "DEFAULT_DOC_AREA_THRESHOLD",
    "DEFAULT_SLICE_SEGMENTS",
    "DOC_AREA_RULE_TYPE",
    "EXPIRED_EXEMPTION_HINT",
    "INERT_RULE_HINT",
    "INFO_SEVERITY",
    "LAYER_POPULATION_RULE_TYPE",
    "LIVENESS_RULE_TYPE",
    "LIVE_EDGE_LIFECYCLES",
    "MATCHING_FORM_HINT",
    "NOTHING_TO_BAN_RULE_TYPE",
    "SCENARIO_BINDING_RULE_TYPE",
    "SCENARIO_COVERAGE_RULE_TYPE",
    "SLICE_PUBLIC_API_RULE_TYPE",
    "SLICE_SHAPE_RULE_TYPE",
    "SUITE_POPULATION_RULE_TYPE",
    "SUMMARY_FACTS_RULE_TYPE",
    "SUPPORTED_SCHEMA_VERSIONS",
    "TEST_BINDING_RULE_TYPE",
    "TEST_EDGES_EXCLUDE",
    "TEST_EDGES_INCLUDE",
    "TEST_IMPORT_BOUNDARY_RULE_TYPE",
    "VALID_EDGE_KINDS",
    "VALID_NODE_KINDS",
    "VALID_RULE_SEVERITIES",
    "VALID_TEST_EDGES",
    "VIA_CROSS_IMPORT",
    "VIA_KEY",
    "CardinalityRule",
    "CrossImportFact",
    "CycleRule",
    "DenyRule",
    "DocAreaCoherenceRule",
    "FileAttribution",
    "ForbidEdgeRule",
    "ImportBoundaryRule",
    "ImportExemption",
    "LayerDef",
    "LayerExemption",
    "LayerPopulation",
    "LayerReach",
    "LayerRule",
    "ListedExemption",
    "ModuleCoverageRule",
    "NodeMatcher",
    "NodeTags",
    "NonBehaviouralNode",
    "RequireRule",
    "Rule",
    "ScenarioBindingRule",
    "ScenarioCoverageRule",
    "SlicePublicApiRule",
    "SliceShapeRule",
    "SummaryFactsRule",
    "SuppressedCrossing",
    "TestBindingRule",
    "TestImportBoundaryRule",
    "UnregisteredFeatureCandidateRule",
    "Violation",
    "count_unattributed_import_files",
    "evaluate_all",
    "evaluate_cardinality_rules",
    "evaluate_cycle_rules",
    "evaluate_deny_rules",
    "evaluate_doc_area_coherence_rules",
    "evaluate_forbid_edge_rules",
    "evaluate_import_boundary_rules",
    "evaluate_layer_rules",
    "evaluate_module_coverage_rules",
    "evaluate_require_rules",
    "evaluate_rule_liveness",
    "evaluate_scenario_binding_rules",
    "evaluate_scenario_coverage_rules",
    "evaluate_slice_public_api_rules",
    "evaluate_slice_shape_rules",
    "evaluate_summary_facts_rules",
    "evaluate_test_binding_rules",
    "evaluate_test_import_boundary_rules",
    "evaluate_unregistered_feature_candidate_rules",
    "exit_condition_deadline",
    "flagged_layer_edges",
    "inert_rule_names",
    "is_advisory",
    "is_index_file",
    "layer_membership",
    "layer_of",
    "layer_rule_reach",
    "layer_rule_reaches",
    "load_rules",
    "node_tags",
    "own_layer_of",
    "part_of_ancestors",
    "part_of_generations",
    "part_of_parents",
    "population_phrase",
    "read_cross_import_facts",
    "stated_populations",
    "suppressed_crossings",
    "validate_rules",
    "within_scope",
]
