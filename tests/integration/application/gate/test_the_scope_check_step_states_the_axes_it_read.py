"""BDL-083 S4, BDL-UX #316 (``beadloom-zuby``): the Gate's scope-check line names the axes read.

The Gate step renders its own summary from the run, so the population the commit gate's
verdict line states must reach it too: a green over an approval read as nothing is the
silence the entry was filed about.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application import declared_scope, scope_base
from beadloom.application.declared_scope import ScopeRun
from beadloom.application.gate import _step_scope_check
from beadloom.doc_sync.scope_check import ScopeVerdict

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_the_summary_states_the_tables_rows_and_approved_nodes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = ScopeRun(
        verdict=ScopeVerdict(judged=1, tables=2, rows=3, approved=2),
        work_item="KEY-1",
        document="RFC.md",
        scope="staged",
    )
    monkeypatch.setattr(declared_scope, "scope_check", lambda *_a, **_k: run)
    monkeypatch.setattr(scope_base, "scope_base", lambda *_a, **_k: None)
    step = _step_scope_check(tmp_path)
    assert "axes read: 2 table(s), 3 row(s), 2 approved node(s)" in step.summary
