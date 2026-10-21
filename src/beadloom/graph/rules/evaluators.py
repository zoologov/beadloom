# beadloom:domain=graph
# beadloom:feature=rule-engine
"""Per-rule-type evaluation against the graph DB.

This module owns the *evaluation* responsibility: given typed rules and a graph
connection, it produces :class:`Violation` objects for every rule kind except
cycles (which live in :mod:`beadloom.graph.rules.cycles`). It groups the shared
node/edge lookup helpers and the deny / require / import-boundary / forbid-edge
/ layer / cardinality / unregistered-feature / module-coverage evaluators.
"""

from __future__ import annotations

import fnmatch
import json
from pathlib import Path
from typing import TYPE_CHECKING

from beadloom.graph.rules.attribution import FileAttribution
from beadloom.graph.rules.cross_imports import read_cross_import_facts
from beadloom.graph.rules.exemptions import exemption_index_for, stale_exemption_findings
from beadloom.graph.rules.import_glob import (
    GlobReach,
    fire_headline,
    nothing_to_ban_finding,
    source_roots,
    to_glob_reach,
)
from beadloom.graph.rules.layer_crossings import same_layer_statements
from beadloom.graph.rules.layer_declaration import declaration_statement
from beadloom.graph.rules.layer_reach import (
    handed_edges,
    live_edges_of_kind,
    live_test_edges_of_kind,
    part_of_parents,
    population_statement,
    scoped_reach,
)
from beadloom.graph.rules.layers import (
    LayerMembership,
    can_fire_on,
    layer_membership,
    within_scope,
)
from beadloom.graph.rules.node_tags import node_tags
from beadloom.graph.rules.types import (
    LAYER_EDGE_RULE_TYPE,
    MATCHING_FORM_HINT,
    CardinalityRule,
    DenyRule,
    ForbidEdgeRule,
    ImportBoundaryRule,
    LayerRule,
    ModuleCoverageRule,
    RequireRule,
    UnregisteredFeatureCandidateRule,
    Violation,
    import_path_as_path,
    liveness_finding,
    matches_import_target,
)
from beadloom.infrastructure.repository import (
    count_files_owned_by_node,
    count_symbols_owned_by_node,
)

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Callable


# ---------------------------------------------------------------------------
# Helpers for evaluation
# ---------------------------------------------------------------------------


def _get_node(ref_id: str, conn: sqlite3.Connection) -> tuple[str, str] | None:
    """Return (ref_id, kind) for a node, or None if not found."""
    row = conn.execute("SELECT ref_id, kind FROM nodes WHERE ref_id = ?", (ref_id,)).fetchone()
    if row is None:
        return None
    return (str(row[0]), str(row[1]))


def _edge_exists(
    src_ref_id: str,
    dst_ref_id: str,
    allowed_kinds: tuple[str, ...],
    conn: sqlite3.Connection,
) -> bool:
    """Return True if an edge of any of *allowed_kinds* exists between two nodes."""
    if not allowed_kinds:
        return False
    placeholders = ", ".join("?" for _ in allowed_kinds)
    query = (
        f"SELECT 1 FROM edges "  # noqa: S608
        f"WHERE src_ref_id = ? AND dst_ref_id = ? AND kind IN ({placeholders}) "
        f"LIMIT 1"
    )
    params: tuple[str, ...] = (src_ref_id, dst_ref_id, *allowed_kinds)
    row = conn.execute(query, params).fetchone()
    return row is not None


# ---------------------------------------------------------------------------
# Deny rule evaluation
# ---------------------------------------------------------------------------


def evaluate_deny_rules(conn: sqlite3.Connection, rules: list[DenyRule]) -> list[Violation]:
    """Evaluate deny rules against the code_imports table.

    For each import with a resolved_ref_id, the SOURCE file is attributed to its
    node candidates (:mod:`.attribution`) and each rule is matched against them
    most-specific-first.  Tag-based matchers are supported: tags are lazily
    loaded from the node ``extra`` JSON column and cached per evaluation run.

    Attribution is annotation OR ownership since BDL-061.50: keyed on
    annotations alone, a file the extractor could not read an annotation from
    was invisible to every deny rule while its ``depends_on`` edge — derived
    from ownership — existed (BDL-UX #146's disease in the linter).  Files that
    can be attributed to no node at all are counted for the lint header by
    :func:`~.attribution.count_unattributed_import_files`, never silently
    skipped.
    """
    if not rules:
        return []

    violations: list[Violation] = []
    tags = node_tags(conn)

    # Check whether any rule actually uses tag-based matching
    any_tag_rule = any(
        r.from_matcher.reads_tags or r.to_matcher.reads_tags for r in rules
    )

    # Fetch all code_imports with resolved ref_ids
    imports = conn.execute(
        "SELECT file_path, line_number, import_path, resolved_ref_id "
        "FROM code_imports WHERE resolved_ref_id IS NOT NULL"
    ).fetchall()
    attribution = FileAttribution.build(conn)

    for imp in imports:
        file_path = str(imp[0])
        line_number = int(imp[1])
        target_ref_id = str(imp[3])
        candidates = attribution.candidates(file_path)
        if not candidates:
            continue

        target_node = _get_node(target_ref_id, conn)
        if target_node is None:
            continue
        target_id, target_kind = target_node

        target_tags: set[str] | None = tags.of(target_id) if any_tag_rule else None

        for rule in rules:
            match = _first_matching_source(
                candidates,
                rule,
                attribution=attribution,
                target_ref_id=target_ref_id,
                target_id=target_id,
                target_kind=target_kind,
                target_tags=target_tags,
                tags_of=tags.of if any_tag_rule else None,
            )
            if match is None:
                continue

            # Check exemption via unless_edge
            if rule.unless_edge and _edge_exists(match, target_ref_id, rule.unless_edge, conn):
                continue

            violations.append(
                Violation(
                    rule_name=rule.name,
                    rule_description=rule.description,
                    rule_type="deny",
                    severity=rule.severity,
                    file_path=file_path,
                    line_number=line_number,
                    from_ref_id=match,
                    to_ref_id=target_ref_id,
                    message=(
                        f"Import from '{match}' to '{target_ref_id}' "
                        f"violates deny rule '{rule.name}': {rule.description}"
                    ),
                )
            )

    return violations


def _first_matching_source(
    candidates: tuple[str, ...],
    rule: DenyRule,
    *,
    attribution: FileAttribution,
    target_ref_id: str,
    target_id: str,
    target_kind: str,
    target_tags: set[str] | None,
    tags_of: Callable[[str], set[str]] | None,
) -> str | None:
    """The most specific candidate this rule applies to, or ``None``.

    Most-specific-first, and the FIRST match decides: a file attributed to both
    a component and the domain above it must produce one verdict, not two, and
    the finer node is the one that describes the crossing.
    """
    if not rule.to_matcher.matches(target_id, target_kind, tags=target_tags):
        return None
    for source_id in candidates:
        if source_id == target_ref_id:  # self-reference
            continue
        source_tags = tags_of(source_id) if tags_of is not None else None
        if rule.from_matcher.matches(source_id, attribution.kind_of(source_id), tags=source_tags):
            return source_id
    return None


# ---------------------------------------------------------------------------
# Require rule evaluation
# ---------------------------------------------------------------------------


def evaluate_require_rules(conn: sqlite3.Connection, rules: list[RequireRule]) -> list[Violation]:
    """Evaluate require rules against the nodes and edges tables.

    For each node matching a rule's ``for_matcher``, verifies that at least
    one outgoing edge reaches a node matching ``has_edge_to`` (optionally
    restricted by ``edge_kind``).  Tag-based matchers are supported.
    """
    if not rules:
        return []

    violations: list[Violation] = []
    tags = node_tags(conn)

    # Check whether any rule actually uses tag-based matching
    any_tag_rule = any(
        r.for_matcher.reads_tags or r.has_edge_to.reads_tags for r in rules
    )

    # Fetch all nodes once
    all_nodes = conn.execute("SELECT ref_id, kind FROM nodes").fetchall()

    for rule in rules:
        for node_row in all_nodes:
            node_ref_id = str(node_row[0])
            node_kind = str(node_row[1])

            # Load tags for for_matcher if needed
            own_tags: set[str] | None = None
            if any_tag_rule:
                own_tags = tags.of(node_ref_id)

            if not rule.for_matcher.matches(node_ref_id, node_kind, tags=own_tags):
                continue

            # Check outgoing edges from this node
            edges = conn.execute(
                "SELECT dst_ref_id, kind FROM edges WHERE src_ref_id = ?",
                (node_ref_id,),
            ).fetchall()

            has_match = False
            for edge_row in edges:
                dst_ref_id = str(edge_row[0])
                edge_kind = str(edge_row[1])
                # If rule specifies edge_kind, check it
                if rule.edge_kind is not None and edge_kind != rule.edge_kind:
                    continue

                # Check if the target matches has_edge_to
                target = _get_node(dst_ref_id, conn)
                if target is None:
                    continue

                target_id, target_kind = target

                # Load tags for has_edge_to if needed
                target_tags: set[str] | None = None
                if any_tag_rule:
                    target_tags = tags.of(target_id)

                if rule.has_edge_to.matches(target_id, target_kind, tags=target_tags):
                    has_match = True
                    break

            if not has_match:
                violations.append(
                    Violation(
                        rule_name=rule.name,
                        rule_description=rule.description,
                        rule_type="require",
                        severity=rule.severity,
                        file_path=None,
                        line_number=None,
                        from_ref_id=node_ref_id,
                        to_ref_id=None,
                        message=(
                            f"Node '{node_ref_id}' (kind={node_kind}) "
                            f"violates require rule '{rule.name}': {rule.description}"
                        ),
                    )
                )

    return violations


# ---------------------------------------------------------------------------
# Import boundary rule evaluation
# ---------------------------------------------------------------------------


def _liveness_finding(rule: ImportBoundaryRule, message: str) -> Violation:
    """Build one advisory finding about *rule* being unable to do its job.

    Shape and severity come from :func:`~beadloom.graph.rules.types.liveness_finding`,
    which the matcher-based channel in :mod:`beadloom.graph.rules.liveness` shares —
    the two must report a dead rule identically. Only the remediation is local: an
    import rule's usual cause is the two matching forms, so it carries the hint that
    states them.
    """
    return liveness_finding(
        rule_name=rule.name,
        rule_description=rule.description,
        message=message,
        remediation=MATCHING_FORM_HINT,
    )


def _dead_glob_finding(
    rule: ImportBoundaryRule,
    *,
    from_matched: bool,
    to_matched: bool,
    to_reach: GlobReach | None,
    file_count: int,
    target_count: int,
) -> Violation:
    """Report a rule whose glob matches nothing that exists — one finding per rule.

    *to_reach* says whether the ``to`` glob can match an import path at all
    (:func:`~beadloom.graph.rules.import_glob.to_glob_reach`); a ``to`` glob that can match
    is named here only beside a dead ``from`` glob, by its count alone. A reason that rests
    on an inferred source root is stated as one, and so is the headline when it is the
    only reason (S1R second pass Minor 2).
    """
    unmatchable = None if to_reach is None else to_reach.unmatchable
    parts: list[str] = []
    if not from_matched:
        parts.append(
            f"its `from` glob '{rule.from_glob}' matches 0 of {file_count} indexed source files"
        )
    if not to_matched:
        lead_in = f" and {to_reach.claim}: {unmatchable}" if to_reach and unmatchable else ""
        parts.append(
            f"its `to` glob '{rule.to_glob}' matches 0 of {target_count} indexed import "
            f"paths{lead_in}"
        )
    inferred = from_matched and to_reach is not None and to_reach.inferred
    return _liveness_finding(
        rule,
        f"{fire_headline(rule.name, inferred=inferred)}: " + "; ".join(parts) + ". It is "
        "counted as evaluated but checks nothing",
    )


def evaluate_one_import_rule(
    rule: ImportBoundaryRule,
    imports: list[tuple[str, int, str]],
    *,
    file_count: int,
    target_count: int,
    roots: frozenset[str] = frozenset(),
) -> list[Violation]:
    """Evaluate one rule: its crossings, or the reason it can produce none.

    A ``to`` glob that matches no import is asked whether it CAN match one (BDL-083 D2):
    *roots* are the project's source roots
    (:func:`~beadloom.graph.rules.import_glob.source_roots`), which a ``to`` glob never
    names. A glob that can match, under a ``from`` glob that matches, is a live rule with
    nothing to ban today, stated at ``info``; one that cannot is a rule that cannot fire.
    """
    violations: list[Violation] = []
    # How many crossings each exemption excused. A COUNT, not a set of indices:
    # an entry that suppresses nothing is dead, and one that suppresses something
    # past its own deadline is expired — the two findings need the number, not
    # merely the fact that it was used (BDL-061.49).
    suppressed_per_exemption: dict[int, int] = {}
    from_matched = False
    to_matched = False

    for file_path, line_number, import_path in imports:
        target_as_path = import_path_as_path(import_path)
        matches_from = fnmatch.fnmatch(file_path, rule.from_glob)
        matches_to = matches_import_target(target_as_path, rule.to_glob)
        from_matched = from_matched or matches_from
        to_matched = to_matched or matches_to
        if not (matches_from and matches_to):
            continue

        exemption_index = exemption_index_for(rule, file_path, target_as_path)
        if exemption_index is not None:
            suppressed_per_exemption[exemption_index] = (
                suppressed_per_exemption.get(exemption_index, 0) + 1
            )
            continue

        violations.append(
            Violation(
                rule_name=rule.name,
                rule_description=rule.description,
                rule_type="forbid_import",
                severity=rule.severity,
                file_path=file_path,
                line_number=line_number,
                from_ref_id=None,
                to_ref_id=None,
                message=(
                    f"File '{file_path}' imports '{import_path}' "
                    f"which violates boundary rule '{rule.name}': "
                    f"{rule.description}"
                ),
            )
        )

    if not (from_matched and to_matched):
        reach = None if to_matched else to_glob_reach(rule.to_glob, source_roots=roots)
        if from_matched and reach is not None and reach.example is not None:
            # Live with nothing to ban: one import of the module fires it, so its
            # exemptions are judged as a live rule's are — each excuses nothing.
            statement = nothing_to_ban_finding(
                rule_name=rule.name,
                rule_description=rule.description,
                glob=rule.to_glob,
                example=reach.example,
                searched=f"0 of {target_count} indexed import paths",
            )
            return [statement, *stale_exemption_findings(rule, {})]
        # The rule cannot match at all, so its exemptions cannot be judged either:
        # one finding, naming the side(s) at fault.
        return [
            _dead_glob_finding(
                rule,
                from_matched=from_matched,
                to_matched=to_matched,
                to_reach=reach,
                file_count=file_count,
                target_count=target_count,
            )
        ]

    return violations + stale_exemption_findings(rule, suppressed_per_exemption)


def evaluate_import_boundary_rules(
    conn: sqlite3.Connection, rules: list[ImportBoundaryRule]
) -> list[Violation]:
    """Report what the import-boundary rules find — including that one cannot look.

    For each import, checks whether the source file matches ``from_glob`` and the
    import target (after dot-to-slash conversion) matches ``to_glob`` using
    ``fnmatch.fnmatch``.  If both match — and no ``exempt`` entry covers the pair —
    a violation is produced.

    A rule whose ``from``/``to`` glob matches **nothing at all** in the index is
    itself reported (``severity: warn``, ``rule_type`` ``rule_liveness``), and so is
    an ``exempt`` entry that suppresses nothing. The one exception is a ``to`` glob that
    CAN match an import path and matches none today: that rule is live with nothing to
    ban, stated at ``info`` (``rule_type`` ``nothing_to_ban``; BDL-083 D2, BDL-UX #328).
    Without that, a mistyped glob is indistinguishable from a clean codebase — which is
    exactly how four of this project's own rules stayed inert while ``lint --strict``
    printed ``12 rules, 0 violations`` (BDL-UX #150).

    Liveness is not reported when the index holds **no imports at all**: that is a
    different diagnosis (lint's header already says ``0 files scanned``), and firing
    on it would flood every fresh clone and every project in a language Beadloom
    does not extract.
    """
    if not rules:
        return []

    # Fetch all code_imports (check ALL imports, not just resolved ones)
    imports = [
        (str(row[0]), int(row[1]), str(row[2]))
        for row in conn.execute("SELECT file_path, line_number, import_path FROM code_imports")
    ]
    if not imports:
        return []

    file_count = len({imp[0] for imp in imports})
    target_count = len({imp[2] for imp in imports})
    roots = source_roots(
        (imp[0] for imp in imports), (import_path_as_path(imp[2]) for imp in imports)
    )

    violations: list[Violation] = []
    for rule in rules:
        violations.extend(
            evaluate_one_import_rule(
                rule, imports, file_count=file_count, target_count=target_count, roots=roots
            )
        )
    return violations


# ---------------------------------------------------------------------------
# Forbid edge rule evaluation
# ---------------------------------------------------------------------------


def evaluate_forbid_edge_rules(
    conn: sqlite3.Connection, rules: list[ForbidEdgeRule]
) -> list[Violation]:
    """Evaluate forbid edge rules against the edges table.

    For each edge, loads tags for the source and destination nodes (using
    ``get_node_tags()``) and checks whether the source matches
    ``from_matcher`` and the destination matches ``to_matcher``.  If
    ``edge_kind`` is specified on the rule, only edges of that kind are
    checked.  A match means the edge is forbidden and produces a violation.
    """
    if not rules:
        return []

    violations: list[Violation] = []
    tags = node_tags(conn)

    # Check whether any rule actually uses tag-based matching
    any_tag_rule = any(
        r.from_matcher.reads_tags or r.to_matcher.reads_tags for r in rules
    )

    # Fetch all edges once
    all_edges = conn.execute("SELECT src_ref_id, dst_ref_id, kind FROM edges").fetchall()

    for edge_row in all_edges:
        src_ref_id = str(edge_row[0])
        dst_ref_id = str(edge_row[1])
        edge_kind = str(edge_row[2])

        # Look up node kinds for matching
        src_node = _get_node(src_ref_id, conn)
        dst_node = _get_node(dst_ref_id, conn)

        if src_node is None or dst_node is None:
            continue

        src_id, src_kind = src_node
        dst_id, dst_kind = dst_node

        # Lazily load tags only when needed
        src_tags: set[str] | None = None
        dst_tags: set[str] | None = None
        if any_tag_rule:
            src_tags = tags.of(src_id)
            dst_tags = tags.of(dst_id)

        for rule in rules:
            # Check edge_kind filter first (cheapest check)
            if rule.edge_kind is not None and edge_kind != rule.edge_kind:
                continue

            if not rule.from_matcher.matches(src_id, src_kind, tags=src_tags):
                continue
            if not rule.to_matcher.matches(dst_id, dst_kind, tags=dst_tags):
                continue

            violations.append(
                Violation(
                    rule_name=rule.name,
                    rule_description=rule.description,
                    rule_type="forbid",
                    severity=rule.severity,
                    file_path=None,
                    line_number=None,
                    from_ref_id=src_ref_id,
                    to_ref_id=dst_ref_id,
                    message=(
                        f"Edge '{src_ref_id}' -> '{dst_ref_id}' (kind={edge_kind}) "
                        f"violates forbid rule '{rule.name}': {rule.description}"
                    ),
                )
            )

    return violations


# ---------------------------------------------------------------------------
# Layer rule evaluation
# ---------------------------------------------------------------------------


def _layer_phrase(rule: LayerRule, membership: LayerMembership) -> str:
    """Where a node sits, as a finding says it.

    Identical to what the rule said before BDL-070 B3 for a node carrying its
    own tag, and one clause longer for a node that inherited one: the first
    question a reader asks of a finding about a component they never tagged is
    why it is in that layer, and the container's name is the answer.
    """
    phrase = f"layer '{rule.layers[membership.index].name}', index {membership.index}"
    if membership.inherited:
        phrase += f", inherited from '{membership.declared_by}'"
    return phrase


def _direction_finding(
    rule: LayerRule,
    src: LayerMembership,
    dst: LayerMembership,
    *,
    message: str,
) -> Violation:
    """One layer-rule decision about an edge between two different layers."""
    return Violation(
        rule_name=rule.name,
        rule_description=rule.description,
        rule_type=LAYER_EDGE_RULE_TYPE,
        severity=rule.severity,
        file_path=None,
        line_number=None,
        from_ref_id=src.ref_id,
        to_ref_id=dst.ref_id,
        message=message,
    )


def _across_layers(rule: LayerRule, src: LayerMembership, dst: LayerMembership) -> list[Violation]:
    """What the rule decides about an edge whose ends are in DIFFERENT layers.

    Two findings are possible and they are exclusive: an edge running upward
    breaks the declared direction, and an edge running downward past a layer
    breaks ``allow_skip: false``. An edge inside one layer is not this
    function's business — :mod:`.layer_crossings` holds that half.
    """
    src_where = _layer_phrase(rule, src)
    dst_where = _layer_phrase(rule, dst)
    if rule.enforce == "top-down" and src.index > dst.index:
        return [
            _direction_finding(
                rule,
                src,
                dst,
                message=(
                    f"Layer violation: '{src.ref_id}' ({src_where}) depends on "
                    f"'{dst.ref_id}' ({dst_where}). "
                    f"Lower layers must not depend on upper layers "
                    f"(rule '{rule.name}')."
                ),
            )
        ]
    if not rule.allow_skip and (dst.index - src.index) > 1:
        return [
            _direction_finding(
                rule,
                src,
                dst,
                message=(
                    f"Layer skip violation: '{src.ref_id}' ({src_where}) depends on "
                    f"'{dst.ref_id}' ({dst_where}). "
                    f"Skipping layers is not allowed "
                    f"(rule '{rule.name}')."
                ),
            )
        ]
    return []


def evaluate_layer_rules(conn: sqlite3.Connection, rules: list[LayerRule]) -> list[Violation]:
    """Evaluate layer rules against the edges table, and state what they reached.

    For ``enforce: top-down``, layers are ordered from top (index 0) to
    bottom (index N).  Dependencies flow downward: if a node in layer[i]
    depends on a node in layer[j] where ``i > j`` (lower depends on upper),
    that is a violation.

    When ``allow_skip`` is ``False``, only edges to the immediately adjacent
    lower layer (``j == i + 1``) are permitted; skipping layers produces a
    violation.

    **Which layer a node is in is
    :func:`~beadloom.graph.rules.layers.layer_membership`'s answer**: its own
    declared tag, else the nearest ``part_of`` container that declares one.
    BDL-070 B3 (``beadloom-ku26``) made that the deciding population. Before it,
    the rule read own tags alone and passed over every other edge in silence —
    16 of 365 live ``depends_on`` edges on this repository against 357 by
    ancestry, measured 2026-09-13 — so a green line about sixteen edges read
    exactly like a green line about all of them.

    An edge whose source or target is in no declared layer at all is still not
    judged, and the rule states how many it skipped
    (:func:`~beadloom.graph.rules.layer_reach.population_statement`).

    An edge INSIDE one layer is legal when both ends share a container the
    declaration gives a layer and a finding when they do not (RFC Q1) —
    :func:`~beadloom.graph.rules.layer_crossings.same_layer_statements`, which
    also reports an ``exempt:`` entry that has stopped earning its place. It is handed
    the ``@x`` fact the reindex records on an edge
    (:func:`~beadloom.graph.rules.cross_imports.read_cross_import_facts`, BDL-082 RFC D1),
    read off the edge rows and not off ``code_imports``.

    A layer the DECLARATION names and no node is in is reported too
    (:func:`~beadloom.graph.rules.layer_declaration.declaration_statement`), at
    ``warn``: a declaration that mentions a tag the graph does not carry
    describes a check one step shorter than it reads. It is handed
    :func:`~beadloom.graph.rules.layers.can_fire_on`'s answer, because it stands
    down only for the graph where liveness reports the same tags.
    """
    if not rules:
        return []

    violations: list[Violation] = []
    # One map for the whole evaluation, named above the loop. `as_mapping()`
    # answers from the same cached dict however often it is called, so calling
    # it per edge was right and read as though the map were re-derived each time.
    tags = node_tags(conn).as_mapping()
    parents = part_of_parents(conn)

    for rule in rules:
        # Live edges only (planned/deprecated/dead edges are intent or history,
        # not live layering violations).
        # A scoped rule is handed its subtree only (BDL-080 S1b): the edges with
        # both ends inside it and the tags of the nodes inside it, so every
        # statement below is about the population the rule declares it judges.
        # Inside the scope, `test_edges: exclude` keeps back the edges only tests
        # import through (BDL-UX #338): they are handed to no statement below, and
        # the population counts them as excluded.
        scoped_edges, rule_tags = within_scope(
            rule.scope, live_edges_of_kind(conn, rule.edge_kind), parents, tags
        )
        handed = handed_edges(rule, scoped_edges, live_test_edges_of_kind(conn, rule.edge_kind))
        all_edges = handed.edges
        violations.extend(
            population_statement(rule, scoped_reach(rule, handed, parents, rule_tags))
        )
        violations.extend(
            declaration_statement(
                rule,
                rule_tags,
                can_fire=can_fire_on(all_edges, rule.layers, parents, rule_tags),
            )
        )
        violations.extend(
            same_layer_statements(
                rule,
                all_edges,
                parents,
                rule_tags,
                facts=read_cross_import_facts(conn, rule.edge_kind),
            )
        )

        for src_ref_id, dst_ref_id in all_edges:
            src = layer_membership(src_ref_id, rule.layers, parents, rule_tags)
            dst = layer_membership(dst_ref_id, rule.layers, parents, rule_tags)

            # An end in no declared layer, its own or a container's: not judged.
            if src is None or dst is None:
                continue

            # Inside one layer, and that half is decided above.
            if src.index == dst.index:
                continue

            violations.extend(_across_layers(rule, src, dst))

    return violations


# ---------------------------------------------------------------------------
# Cardinality rule evaluation
# ---------------------------------------------------------------------------


def evaluate_cardinality_rules(
    conn: sqlite3.Connection, rules: list[CardinalityRule]
) -> list[Violation]:
    """Evaluate cardinality rules against nodes, code_symbols, file_index, and sync_state.

    For each node matching a rule's ``for_matcher``, counts:
    - **symbols**: rows in ``code_symbols`` whose ``file_path`` starts with the
      node's ``source`` prefix.
    - **files**: rows in ``file_index`` whose ``path`` starts with the node's
      ``source`` prefix.
    - **doc coverage**: ratio of ``sync_state`` rows with ``status = 'ok'``
      to total ``sync_state`` rows for the node's ``ref_id``.

    A violation is produced when any threshold is exceeded (or not met, for
    ``min_doc_coverage``).
    """
    if not rules:
        return []

    violations: list[Violation] = []
    tags = node_tags(conn)

    # Check whether any rule uses tag-based matching
    any_tag_rule = any(r.for_matcher.reads_tags for r in rules)

    # Fetch all nodes once (ref_id, kind, source)
    all_nodes = conn.execute("SELECT ref_id, kind, source FROM nodes").fetchall()

    for rule in rules:
        for node_row in all_nodes:
            node_ref_id = str(node_row[0])
            node_kind = str(node_row[1])
            node_source: str | None = str(node_row[2]) if node_row[2] is not None else None

            # Load tags if needed
            own_tags: set[str] | None = None
            if any_tag_rule:
                own_tags = tags.of(node_ref_id)

            if not rule.for_matcher.matches(node_ref_id, node_kind, tags=own_tags):
                continue

            # --- max_symbols check ---
            if rule.max_symbols is not None and node_source is not None:
                # Count what the node OWNS, not everything under its path
                # prefix: a nested node's files belong to that node, so carving
                # a subpackage out genuinely relieves the parent — which is the
                # remedy this limit exists to prompt (BDL-UX #144).
                symbol_count = count_symbols_owned_by_node(conn, node_ref_id)

                if symbol_count > rule.max_symbols:
                    violations.append(
                        Violation(
                            rule_name=rule.name,
                            rule_description=rule.description,
                            rule_type="cardinality",
                            severity=rule.severity,
                            file_path=None,
                            line_number=None,
                            from_ref_id=node_ref_id,
                            to_ref_id=None,
                            message=(
                                f"Node '{node_ref_id}' has {symbol_count} symbols "
                                f"(max {rule.max_symbols}): "
                                f"rule '{rule.name}'"
                            ),
                        )
                    )

            # --- max_files check ---
            if rule.max_files is not None and node_source is not None:
                # Same ownership rule as max_symbols: a nested node's files are
                # not the parent's, so a split relieves the parent.
                file_count = count_files_owned_by_node(conn, node_ref_id)

                if file_count > rule.max_files:
                    violations.append(
                        Violation(
                            rule_name=rule.name,
                            rule_description=rule.description,
                            rule_type="cardinality",
                            severity=rule.severity,
                            file_path=None,
                            line_number=None,
                            from_ref_id=node_ref_id,
                            to_ref_id=None,
                            message=(
                                f"Node '{node_ref_id}' has {file_count} files "
                                f"(max {rule.max_files}): "
                                f"rule '{rule.name}'"
                            ),
                        )
                    )

            # --- min_doc_coverage check ---
            if rule.min_doc_coverage is not None:
                total_row = conn.execute(
                    "SELECT COUNT(*) FROM sync_state WHERE ref_id = ?",
                    (node_ref_id,),
                ).fetchone()
                total = int(total_row[0]) if total_row is not None else 0

                if total > 0:
                    # Covered = not KNOWN to be behind. ``unverified`` (BDL-UX
                    # #175: the index was rebuilt, so it had no baseline) used to
                    # be written as ``ok`` and is deliberately still counted
                    # here: this is a coverage ratio, and a pair nobody could
                    # check is not evidence that the doc is absent. Reporting it
                    # as 0% would turn an adopter's green project red for a
                    # reason that is about the index, not about their docs. The
                    # honest accounting of what was not checked belongs to
                    # ``sync-check``, which names every such pair.
                    ok_row = conn.execute(
                        "SELECT COUNT(*) FROM sync_state WHERE ref_id = ? "
                        "AND status NOT IN ('stale', 'missing')",
                        (node_ref_id,),
                    ).fetchone()
                    ok_count = int(ok_row[0]) if ok_row is not None else 0
                    coverage = ok_count / total
                else:
                    coverage = 0.0

                if coverage < rule.min_doc_coverage:
                    violations.append(
                        Violation(
                            rule_name=rule.name,
                            rule_description=rule.description,
                            rule_type="cardinality",
                            severity=rule.severity,
                            file_path=None,
                            line_number=None,
                            from_ref_id=node_ref_id,
                            to_ref_id=None,
                            message=(
                                f"Node '{node_ref_id}' has doc coverage "
                                f"{coverage:.0%} "
                                f"(min {rule.min_doc_coverage:.0%}): "
                                f"rule '{rule.name}'"
                            ),
                        )
                    )

    return violations


# ---------------------------------------------------------------------------
# Unregistered-feature-candidate rule evaluation
# ---------------------------------------------------------------------------


def _file_annotations(annotations_raw: object) -> dict[str, object] | None:
    """Parse a code_symbols ``annotations`` JSON value into a dict, or None."""
    if annotations_raw is None:
        return None
    try:
        parsed = json.loads(str(annotations_raw))
    except (json.JSONDecodeError, TypeError):
        return None
    return parsed if isinstance(parsed, dict) else None


def _candidate_files_for_domain(
    conn: sqlite3.Connection, domain_ref_id: str, source_prefix: str
) -> dict[str, int]:
    """Group indexed symbols under *source_prefix* into per-file candidate counts.

    A file qualifies as a candidate (and appears in the returned mapping) when
    its annotations carry a ``domain`` key equal to *domain_ref_id* and carry
    **no** ``feature`` key. The mapped value is the file's indexed-symbol count.
    """
    rows = conn.execute(
        "SELECT file_path, annotations FROM code_symbols WHERE file_path LIKE ?",
        (source_prefix + "%",),
    ).fetchall()

    counts: dict[str, int] = {}
    domain_only: dict[str, bool] = {}
    has_feature: dict[str, bool] = {}

    for row in rows:
        file_path = str(row[0])
        counts[file_path] = counts.get(file_path, 0) + 1
        annotations = _file_annotations(row[1])
        if annotations is None:
            continue
        if annotations.get("domain") == domain_ref_id:
            domain_only[file_path] = True
        if "feature" in annotations:
            has_feature[file_path] = True

    return {
        path: count
        for path, count in counts.items()
        if domain_only.get(path, False) and not has_feature.get(path, False)
    }


def evaluate_unregistered_feature_candidate_rules(
    conn: sqlite3.Connection, rules: list[UnregisteredFeatureCandidateRule]
) -> list[Violation]:
    """Flag substantial domain-only modules that model no feature (BDL-051 S1).

    For each node matching a rule's ``for_matcher``, finds source files that are
    attributed to the node's domain (``annotations.domain == ref_id``), carry no
    ``feature`` annotation, and have at least ``min_symbols`` indexed symbols.
    Files matching any ``exclude`` glob are skipped. Each candidate produces one
    advisory (``warn``) finding naming the file and its symbol count.
    """
    if not rules:
        return []

    violations: list[Violation] = []

    all_nodes = conn.execute("SELECT ref_id, kind, source FROM nodes").fetchall()

    for rule in rules:
        for node_row in all_nodes:
            node_ref_id = str(node_row[0])
            node_kind = str(node_row[1])
            node_source: str | None = str(node_row[2]) if node_row[2] is not None else None

            if not rule.for_matcher.matches(node_ref_id, node_kind):
                continue
            if node_source is None:
                continue

            prefix = node_source.rstrip("/") + "/"
            candidates = _candidate_files_for_domain(conn, node_ref_id, prefix)

            for file_path, symbol_count in sorted(candidates.items()):
                if symbol_count < rule.min_symbols:
                    continue
                if any(fnmatch.fnmatch(file_path, pat) for pat in rule.exclude):
                    continue

                rel = file_path
                if rel.startswith(prefix):
                    rel = node_ref_id + "/" + rel[len(prefix) :]
                violations.append(
                    Violation(
                        rule_name=rule.name,
                        rule_description=rule.description,
                        rule_type="unregistered_feature_candidate",
                        severity=rule.severity,
                        file_path=file_path,
                        line_number=None,
                        from_ref_id=node_ref_id,
                        to_ref_id=None,
                        message=(
                            f"{rel} ({symbol_count} symbols): domain-only, no feature "
                            f"— candidate unregistered feature (rule '{rule.name}')."
                        ),
                    )
                )

    return violations


# ---------------------------------------------------------------------------
# Module-coverage rule evaluation
# ---------------------------------------------------------------------------


def _node_source_paths(conn: sqlite3.Connection) -> set[str]:
    """Return the set of node ``source`` values that point at a single module file.

    A module is *covered by being a node's source* when its path equals a node's
    ``source``. Directory sources (ending in ``/``) are not single files and are
    handled separately by :func:`_node_dir_source_prefixes`.
    """
    rows = conn.execute("SELECT source FROM nodes WHERE source IS NOT NULL").fetchall()
    sources: set[str] = set()
    for row in rows:
        source = str(row[0])
        if source and not source.endswith("/"):
            sources.add(source)
    return sources


def _node_dir_source_prefixes(conn: sqlite3.Connection, source_root: str) -> set[str]:
    """Return directory ``source`` prefixes that COVER every module beneath them.

    Owner choice (BDL-051 / BEAD-14): a node whose ``source`` is a directory may
    stand for its whole subtree as a single node — e.g. the ``tui`` *service*
    node covers all of ``src/beadloom/tui/`` (no per-widget nodes).

    Two kinds are deliberately excluded so the lint is not trivially satisfied:

    * ``domain`` nodes — a domain directory is *coarse ownership*, not coverage;
      modules under it must still carry a ``feature``/``component`` annotation
      (the architecture-model policy), and
    * any node whose source equals ``source_root`` itself (the root service
      ``src/beadloom/``) — it spans the entire tree, so it can never be coverage.
    """
    rows = conn.execute("SELECT kind, source FROM nodes WHERE source IS NOT NULL").fetchall()
    root_norm = source_root.rstrip("/") + "/"
    prefixes: set[str] = set()
    for row in rows:
        kind = str(row[0])
        source = str(row[1])
        if not source.endswith("/") or kind == "domain":
            continue
        if source.rstrip("/") + "/" == root_norm:
            continue
        prefixes.add(source.rstrip("/") + "/")
    return prefixes


def _module_coverage_state(
    conn: sqlite3.Connection, source_root: str
) -> dict[str, tuple[int, bool]]:
    """Group indexed symbols under *source_root* into per-module coverage state.

    Returns ``{file_path: (symbol_count, has_feature_or_component_annotation)}``
    for every module with at least one indexed symbol.
    """
    rows = conn.execute(
        "SELECT file_path, annotations FROM code_symbols WHERE file_path LIKE ?",
        (source_root + "%",),
    ).fetchall()

    counts: dict[str, int] = {}
    annotated: dict[str, bool] = {}
    for row in rows:
        file_path = str(row[0])
        counts[file_path] = counts.get(file_path, 0) + 1
        annotations = _file_annotations(row[1])
        if annotations is not None and ("feature" in annotations or "component" in annotations):
            annotated[file_path] = True

    return {path: (count, annotated.get(path, False)) for path, count in counts.items()}


def _disk_modules(project_root: Path, source_root: str) -> list[str]:
    """Enumerate ``.py`` modules on DISK under ``project_root / source_root``.

    Returns repo-relative, forward-slash file paths (matching how
    ``code_symbols.file_path`` and node ``source`` values are stored), sorted
    deterministically. This is the candidate enumeration that closes the
    zero-symbol false-negative: a real module with no indexed ``def``/``class``
    symbol produces no ``code_symbols`` row, yet it is still a real module and
    must be a coverage candidate (BDL-051 S3a / BEAD-17).
    """
    base = (project_root / source_root).resolve()
    if not base.is_dir():
        return []
    rel_root = source_root.rstrip("/")
    modules: list[str] = []
    for path in base.rglob("*.py"):
        if not path.is_file():
            continue
        rel = path.resolve().relative_to(base).as_posix()
        modules.append(f"{rel_root}/{rel}")
    return sorted(modules)


def evaluate_module_coverage_rules(
    conn: sqlite3.Connection,
    rules: list[ModuleCoverageRule],
    *,
    project_root: Path | None = None,
) -> list[Violation]:
    """Flag every ``src/`` module that is neither a tracked node nor exempt (S3a).

    The candidate set is enumerated from **disk** (every ``.py`` under
    ``project_root / source_root``) unioned with any module that has indexed
    ``code_symbols`` rows. Disk enumeration closes the zero-symbol false-negative:
    a real module with no top-level ``def``/``class`` produces no symbol row, yet
    it is a real module and must be a candidate (BDL-051 S3a / BEAD-17, review .9).

    A module is *covered* when it carries a ``feature``/``component`` annotation
    (read from ``code_symbols.annotations`` where available), equals a node's
    ``source``, or matches an ``exempt`` glob. An uncovered module produces one
    finding naming the file and its symbol count (severity per the rule —
    ``error`` since BDL-051 S3b).

    *project_root* defaults to the current working directory.
    """
    if not rules:
        return []

    root = project_root if project_root is not None else Path.cwd()

    violations: list[Violation] = []
    node_sources = _node_source_paths(conn)

    for rule in rules:
        coverage = _module_coverage_state(conn, rule.source_root)
        dir_prefixes = _node_dir_source_prefixes(conn, rule.source_root)
        # Union: every disk module is a candidate even with zero indexed symbols.
        candidates = dict(coverage)
        for disk_path in _disk_modules(root, rule.source_root):
            if disk_path not in candidates:
                candidates[disk_path] = (0, False)
        for file_path, (symbol_count, annotated) in sorted(candidates.items()):
            if symbol_count < rule.min_symbols and file_path in coverage:
                continue
            if annotated or file_path in node_sources:
                continue
            if any(file_path.startswith(prefix) for prefix in dir_prefixes):
                continue
            if any(fnmatch.fnmatch(file_path, pat) for pat in rule.exempt):
                continue

            violations.append(
                Violation(
                    rule_name=rule.name,
                    rule_description=rule.description,
                    rule_type="module_coverage",
                    severity=rule.severity,
                    file_path=file_path,
                    line_number=None,
                    from_ref_id=None,
                    to_ref_id=None,
                    message=(
                        f"{file_path} ({symbol_count} symbols): not covered by any node "
                        f"and not exempt — classify as a feature/component or add to exempt."
                    ),
                )
            )

    return violations
