# beadloom:service=tui
"""Thin data provider wrappers over existing Beadloom infrastructure APIs.

Each provider accepts a sqlite3.Connection and project_root Path,
and provides read-only access to a specific data domain.
All providers support refresh() for reactive updates after reindex.
"""

from __future__ import annotations

import logging
import sqlite3
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from pathlib import Path

logger = logging.getLogger(__name__)


def _count_endpoints(edges: list[dict[str, str]]) -> dict[str, int]:
    """How many of *edges* each ref_id is an end of, an edge counted once at each end."""
    counts: dict[str, int] = {}
    for edge in edges:
        for ref_id in (edge["src"], edge["dst"]):
            counts[ref_id] = counts.get(ref_id, 0) + 1
    return counts


@dataclass
class GraphDataProvider:
    """Read-only access to architecture graph nodes and edges."""

    conn: sqlite3.Connection
    project_root: Path

    _nodes: list[dict[str, str]] = field(default_factory=list, init=False, repr=False)
    _edges: list[dict[str, str]] = field(default_factory=list, init=False, repr=False)
    #: The edges only test files import through (``edges.from_tests``, BDL-UX #371) and
    #: the rest, each a subset of ``_edges`` in its order.
    _test_edges: list[dict[str, str]] = field(default_factory=list, init=False, repr=False)
    _code_edges: list[dict[str, str]] = field(default_factory=list, init=False, repr=False)

    def refresh(self) -> None:
        """Reload nodes and edges from the database."""
        from beadloom.application import graph_reads

        self._nodes = [
            {"ref_id": n.ref_id, "kind": n.kind, "summary": n.summary}
            for n in graph_reads.get_all_nodes(self.conn)
        ]
        rows = graph_reads.get_all_edges(self.conn)
        self._edges = [{"src": e.src_ref_id, "dst": e.dst_ref_id, "kind": e.kind} for e in rows]
        paired = list(zip(self._edges, rows, strict=True))
        self._test_edges = [edge for edge, row in paired if row.from_tests]
        self._code_edges = [edge for edge, row in paired if not row.from_tests]

    def get_nodes(self) -> list[dict[str, str]]:
        """Return all graph nodes."""
        if not self._nodes:
            self.refresh()
        return list(self._nodes)

    def get_edges(self) -> list[dict[str, str]]:
        """Return all graph edges."""
        if not self._edges:
            self.refresh()
        return list(self._edges)

    def get_code_edges(self) -> list[dict[str, str]]:
        """Return the edges some code file imports through, or that are declared."""
        if not self._edges:
            self.refresh()
        return list(self._code_edges)

    def get_test_edges(self) -> list[dict[str, str]]:
        """Return the edges only test files import through (BDL-UX #371)."""
        if not self._edges:
            self.refresh()
        return list(self._test_edges)

    def get_node(self, ref_id: str) -> dict[str, str] | None:
        """Return a single node by ref_id, or None if not found."""
        from beadloom.application import graph_reads

        node = graph_reads.get_node(self.conn, ref_id)
        if node is None:
            return None
        return {"ref_id": node.ref_id, "kind": node.kind, "summary": node.summary}

    def get_node_with_source(self, ref_id: str) -> dict[str, str | None] | None:
        """Return a node with source path by ref_id, or None if not found."""
        from beadloom.application import graph_reads

        node = graph_reads.get_node_with_source(self.conn, ref_id)
        if node is None:
            return None
        return {
            "ref_id": node.ref_id,
            "kind": node.kind,
            "summary": node.summary,
            "source": node.source,
        }

    def get_hierarchy(self) -> dict[str, list[str]]:
        """Return parent->children mapping via part_of edges."""
        from beadloom.application import graph_reads

        hierarchy: dict[str, list[str]] = {}
        for edge in graph_reads.get_all_edges(self.conn):
            if edge.kind != "part_of":
                continue
            parent = edge.dst_ref_id
            child = edge.src_ref_id
            if child != parent:  # skip self-referencing edges
                hierarchy.setdefault(parent, []).append(child)
        return hierarchy

    def get_edge_counts(self) -> dict[str, int]:
        """Return mapping of ref_id to total edge count (in + out)."""
        return _count_endpoints(self.get_edges())

    def get_test_edge_counts(self) -> dict[str, int]:
        """Return mapping of ref_id to the count of its edges from tests (in + out).

        A node with none is absent, as a node with no edge is from :meth:`get_edge_counts`.
        """
        return _count_endpoints(self.get_test_edges())

    def get_doc_ref_ids(self) -> set[str]:
        """Return set of ref_ids that have associated docs."""
        from beadloom.application import graph_reads

        return graph_reads.get_doc_ref_ids(self.conn)

    def get_source_paths(self) -> list[str]:
        """Return list of non-empty source paths from all nodes."""
        from beadloom.application import graph_reads

        return graph_reads.get_source_paths(self.conn)

    def get_symbols(self, ref_id: str) -> list[dict[str, object]]:
        """Return symbols for a node from the SQLite ``code_symbols`` table.

        Matches symbols whose ``file_path`` starts with the node's source
        prefix.  Works for both file sources (``cli.py``) and directory
        sources (``tui/``).

        Returns a list of dicts with keys ``symbol_name``, ``kind``,
        ``line_start``.
        """
        from beadloom.application import graph_reads

        node = self.get_node_with_source(ref_id)
        if node is None:
            return []
        source = node.get("source")
        if not source:
            return []

        symbols = graph_reads.get_symbols_for_source(self.conn, str(source))
        return [
            {
                "symbol_name": s.symbol_name,
                "kind": s.kind,
                "line_start": s.line_start,
            }
            for s in symbols
        ]


@dataclass
class LintDataProvider:
    """Read-only access to architecture lint violations."""

    conn: sqlite3.Connection
    project_root: Path

    _violations: list[dict[str, str | None]] = field(
        default_factory=list, init=False, repr=False
    )

    def refresh(self) -> None:
        """Re-evaluate lint rules and cache violations.

        ``rule_type`` and ``message`` travel with each row. This panel is one
        of the two surfaces that call ``evaluate_all`` without ever building a
        :class:`~beadloom.graph.linter.LintResult`, so a finding is the only
        thing that reaches it — and the layer rule states how much of its edge
        set it judged IN its message. Dropping the message left the panel
        rendering a population as ``architecture-layers (?)`` followed by the
        rule's own description, which says nothing about reach (BDL-070 A4).
        """
        from beadloom.graph.rule_engine import evaluate_all, load_rules

        rules_path = self.project_root / ".beadloom" / "_graph" / "rules.yml"
        if not rules_path.exists():
            self._violations = []
            return

        try:
            rules = load_rules(rules_path)
            violations = evaluate_all(self.conn, rules)
            self._violations = [
                {
                    "rule_name": v.rule_name,
                    "rule_type": v.rule_type,
                    "severity": v.severity,
                    "from_ref_id": v.from_ref_id,
                    "to_ref_id": v.to_ref_id,
                    "description": v.rule_description,
                    "message": v.message,
                }
                for v in violations
            ]
        except (ValueError, OSError) as exc:
            logger.warning("Lint evaluation failed: %s", exc)
            self._violations = []

    def get_violations(self) -> list[dict[str, str | None]]:
        """Return all lint violations."""
        if not self._violations:
            self.refresh()
        return list(self._violations)

    def get_violation_count(self) -> int:
        """Return total violation count."""
        return len(self.get_violations())


@dataclass
class SyncDataProvider:
    """Read-only access to doc-code synchronization status."""

    conn: sqlite3.Connection
    project_root: Path

    _results: list[dict[str, Any]] = field(default_factory=list, init=False, repr=False)
    #: The error the last check could not read past, in its own words; ``None`` when it read.
    _not_read: str | None = field(default=None, init=False, repr=False)

    def refresh(self) -> None:
        """Re-run sync check and cache results, or the error that kept it from reading.

        Only an index older than the sync table is the empty index it is. Every other error,
        a locked database among them, leaves no result AND says why, so a surface prints what
        it could not read instead of a zero stale count (``beadloom-8rc9``, the rule ruled
        with ``evgb`` and ``vc0c``).
        """
        from beadloom.application.doc_shape import section_requirements
        from beadloom.application.graph_reads import is_missing_table_error
        from beadloom.doc_sync.engine import check_sync

        self._not_read = None
        try:
            self._results = check_sync(
                self.conn,
                project_root=self.project_root,
                section_requirements=section_requirements(self.project_root),
            )
        except (OSError, ValueError, sqlite3.OperationalError) as exc:
            self._results = []
            if isinstance(exc, sqlite3.OperationalError) and is_missing_table_error(exc):
                return
            logger.warning("Sync check failed: %s", exc)
            self._not_read = str(exc)

    def get_not_read(self) -> str | None:
        """The error the last check could not read past, or ``None`` when it read the index."""
        return self._not_read

    def get_sync_results(self) -> list[dict[str, Any]]:
        """Return all sync pair results."""
        if not self._results:
            self.refresh()
        return list(self._results)

    def get_stale_count(self) -> int:
        """Return number of stale doc-code pairs."""
        return sum(1 for r in self.get_sync_results() if r.get("status") == "stale")

    def get_coverage(self) -> float:
        """Return documentation coverage percentage (0-100)."""
        results = self.get_sync_results()
        if not results:
            return 0.0
        ok_count = sum(1 for r in results if r.get("status") == "ok")
        return (ok_count / len(results)) * 100.0


@dataclass
class DebtDataProvider:
    """Read-only access to architecture debt report."""

    conn: sqlite3.Connection
    project_root: Path

    _report: Any = field(default=None, init=False, repr=False)

    def refresh(self) -> None:
        """Recompute debt report and cache it."""
        from beadloom.application.debt_report import (
            collect_debt_data,
            compute_debt_score,
            load_debt_weights,
        )

        try:
            weights = load_debt_weights(self.project_root)
            debt_data = collect_debt_data(self.conn, self.project_root, weights)
            self._report = compute_debt_score(debt_data, weights)
        except (OSError, ValueError) as exc:
            logger.warning("Debt report failed: %s", exc)
            self._report = None

    def get_debt_report(self) -> Any:
        """Return the full DebtReport object, or None on error."""
        if self._report is None:
            self.refresh()
        return self._report

    def get_score(self) -> float:
        """Return the debt score (0-100), or 0.0 on error."""
        report = self.get_debt_report()
        if report is None:
            return 0.0
        return float(report.debt_score)


@dataclass
class ActivityDataProvider:
    """Read-only access to git activity analysis."""

    conn: sqlite3.Connection
    project_root: Path

    _activities: dict[str, Any] = field(default_factory=dict, init=False, repr=False)

    def refresh(self) -> None:
        """Re-analyze git activity and cache results."""
        from beadloom.application import graph_reads
        from beadloom.application.activity_settings import activity_exclusions

        # Build source_dirs from the graph index via the application facade.
        source_dirs = graph_reads.get_node_sources(self.conn)

        if not source_dirs:
            self._activities = {}
            return

        try:
            # Through the facade, not `infrastructure.git_activity` directly: the
            # `tui-no-direct-infra` boundary forbids it — and, since BDL-UX #150,
            # actually says so.
            # With the part_of containers, so a box reads with its parts as the
            # node card reads it (BDL-078 F-activity), and without the files the
            # project declares machine-written, as the reindex reads them
            # (`beadloom-btkd.1`).
            self._activities = graph_reads.analyze_git_activity(
                self.project_root,
                source_dirs,
                graph_reads.get_part_of_containers(self.conn),
                excluded=activity_exclusions(self.project_root),
            )
        except (OSError, ValueError) as exc:
            logger.warning("Git activity analysis failed: %s", exc)
            self._activities = {}

    def get_activity(self) -> dict[str, Any]:
        """Return activity mapping {ref_id: GitActivity}."""
        if not self._activities:
            self.refresh()
        return dict(self._activities)


@dataclass
class WhyDataProvider:
    """Read-only access to impact analysis (why)."""

    conn: sqlite3.Connection
    project_root: Path

    def refresh(self) -> None:
        """No-op: why analysis is on-demand per ref_id."""

    def analyze(self, ref_id: str, *, reverse: bool = False) -> Any:
        """Run impact analysis on a single node.

        Returns a WhyResult or None on error.
        """
        from beadloom.context_oracle.why import analyze_node

        try:
            return analyze_node(self.conn, ref_id, reverse=reverse)
        except LookupError as exc:
            logger.warning("Why analysis failed for %s: %s", ref_id, exc)
            return None


@dataclass
class ContextDataProvider:
    """Read-only access to context bundle building."""

    conn: sqlite3.Connection
    project_root: Path

    def refresh(self) -> None:
        """No-op: context bundles are on-demand per ref_id."""

    def get_context(self, ref_id: str) -> dict[str, Any] | None:
        """Build a context bundle for a ref_id.

        Returns the bundle dict or None on error.
        """
        from beadloom.context_oracle.builder import build_context

        try:
            return build_context(self.conn, [ref_id])
        except LookupError as exc:
            logger.warning("Context build failed for %s: %s", ref_id, exc)
            return None

    def estimate_tokens(self, text: str) -> int:
        """Estimate token count for a text string."""
        from beadloom.context_oracle.builder import estimate_tokens

        return estimate_tokens(text)
