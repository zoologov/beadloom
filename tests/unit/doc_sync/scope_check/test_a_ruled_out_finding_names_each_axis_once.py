"""BDL-083 S4, BDL-UX #369 (``beadloom-jbbi``): a ruled-out finding names each axis once.

Measured on 2026-10-21 at ``33a7a183``: ``scope-check --base origin/main`` on BDL-083 reported
``axes-section`` as "ruled out by the axis `callers`, `branches`, `callers`, `branches`" — four
rows of two tables, one name per row. The rule: each axis once, in the order first met, beside
the number of tables that ruled the node out; one row reads as before apart from that count.
"""

from __future__ import annotations

from beadloom.doc_sync.axes_section import read_axes_section
from beadloom.doc_sync.scope_check import (
    DeclaredScope,
    Ruling,
    check_commit_scope,
    declared_scope,
)
from tests.support.ruled_out_axes import (
    CONTEXT,
    RULED_OUT,
    RULED_OUT_PATH,
    ruled_out_by_one_row,
    ruled_out_by_two_tables,
)

_CONTEXTS = {"sync-check": CONTEXT, RULED_OUT: CONTEXT}


def _scope(text: str) -> DeclaredScope:
    section = read_axes_section(text)
    assert section is not None
    return declared_scope(section, document="RFC.md", node_contexts=_CONTEXTS)


def _finding_on(text: str) -> tuple[str, str]:
    verdict = check_commit_scope(
        [RULED_OUT_PATH], _scope(text), ownership={RULED_OUT_PATH: (RULED_OUT, CONTEXT)}
    )
    assert len(verdict.findings) == 1, verdict.findings
    return verdict.findings[0].excerpt, verdict.findings[0].remediation


class TestTheRulingIsReadOnce:
    def test_two_tables_give_each_axis_once_in_the_order_first_met(self) -> None:
        ruling = _scope(ruled_out_by_two_tables()).ruled_out[RULED_OUT]
        assert ruling == Ruling(axes=("callers", "branches"), tables=2, rows=4)

    def test_one_row_is_one_axis_one_table_one_row(self) -> None:
        ruling = _scope(ruled_out_by_one_row()).ruled_out[RULED_OUT]
        assert ruling == Ruling(axes=("co-writers",), tables=1, rows=1)

    def test_the_order_is_the_order_first_met_not_alphabetical(self) -> None:
        # `callers` is met first and sorts first too, so a sort would pass the test above;
        # reversed rows tell the two apart.
        text = ruled_out_by_one_row().replace("| co-writers |", "| zeta |") + (
            f"| alpha | {RULED_OUT} | 1 — `x:1` | none | no | not here |\n"
        )
        assert _scope(text).ruled_out[RULED_OUT].axes == ("zeta", "alpha")


class TestTheFindingNamesEachAxisOnce:
    def test_several_tables(self) -> None:
        excerpt, remediation = _finding_on(ruled_out_by_two_tables())
        assert excerpt == (
            f"`{RULED_OUT}`, which the axes `callers`, `branches` name in 2 table(s) "
            "and rule out of scope"
        )
        assert remediation.startswith(
            f"rule the 4 `callers`, `branches` rows for `{RULED_OUT}` into scope with"
        )

    def test_one_row_reads_as_before_apart_from_the_count(self) -> None:
        excerpt, remediation = _finding_on(ruled_out_by_one_row())
        assert excerpt == (
            f"`{RULED_OUT}`, which the axis `co-writers` names in 1 table(s) "
            "and rules out of scope"
        )
        assert remediation.startswith(
            f"rule the `co-writers` row for `{RULED_OUT}` into scope with"
        )

    def test_one_axis_over_two_tables_is_one_axis(self) -> None:
        text = ruled_out_by_two_tables().replace(
            f"| branches | {RULED_OUT} |", f"| callers | {RULED_OUT} |"
        )
        excerpt, remediation = _finding_on(text)
        assert excerpt == (
            f"`{RULED_OUT}`, which the axis `callers` names in 2 table(s) and rules out of scope"
        )
        assert remediation.startswith(f"rule the 4 `callers` rows for `{RULED_OUT}` into scope")
