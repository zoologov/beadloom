"""BDL-083 S4, BDL-UX #316 (``beadloom-zuby``): the verdict names the axes it judged against.

Measured on 2026-10-21 at ``ff7f4bcd``: ``scope-check --base origin/main`` on BDL-083 printed
``29 staged path(s) a node owns, 89 no node owns`` and called all 29 outside, judged against an
``## Axes`` section read as zero rows, and nothing on the line said so. The rule: the verdict
always states the tables, rows and approved nodes it read, zero included, and a section read as
zero rows is a reason to have judged nothing, stated as "0 axes read".
"""

from __future__ import annotations

from beadloom.doc_sync.axes_section import read_axes_section
from beadloom.doc_sync.scope_check import (
    DeclaredScope,
    ScopeVerdict,
    axes_read,
    check_commit_scope,
    declared_scope,
    reads_no_axes,
)
from tests.support.axes_subsections import axes_without_rows, flat_axes, subsection_axes

_CONTEXTS = {"sync-check": "doc-sync", "scanner": "doc-sync", "rule-engine": "graph"}


def _scope(text: str) -> DeclaredScope:
    section = read_axes_section(text)
    assert section is not None
    return declared_scope(section, document="RFC.md", node_contexts=_CONTEXTS)


class TestTheScopeCountsWhatItRead:
    def test_tables_and_rows_of_the_subsections(self) -> None:
        scope = _scope(subsection_axes())
        assert (scope.tables, scope.rows, len(scope.kept)) == (2, 3, 2)

    def test_a_flat_section(self) -> None:
        scope = _scope(flat_axes())
        assert (scope.tables, scope.rows, len(scope.kept)) == (1, 2, 1)


class TestTheVerdictStatesThePopulation:
    def test_the_counts_travel_to_the_verdict_line(self) -> None:
        verdict = check_commit_scope(
            ["src/pkg/three.py"],
            _scope(subsection_axes()),
            ownership={"src/pkg/three.py": ("rule-engine", "graph")},
        )
        assert verdict.findings == ()
        assert verdict.describe().endswith(
            "; axes read: 2 table(s), 3 row(s), 2 approved node(s)."
        )

    def test_zero_is_stated_rather_than_left_out(self) -> None:
        assert "axes read: 0 table(s), 0 row(s), 0 approved node(s)" in ScopeVerdict().population()

    def test_the_clause_is_written_once(self) -> None:
        assert axes_read(4, 9, 3) == "4 table(s), 9 row(s), 3 approved node(s)"


class TestASectionReadAsZeroRows:
    def test_the_reason_says_0_axes_read_and_names_the_document(self) -> None:
        section = read_axes_section(axes_without_rows())
        assert section is not None
        reason = reads_no_axes("docs/KEY-1/RFC.md", section)
        assert reason.startswith("0 axes read: ")
        assert "0 table(s), 0 row(s), 0 approved node(s)" in reason
        assert "docs/KEY-1/RFC.md" in reason
        assert "`empty-section`" in reason
