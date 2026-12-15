"""Both reindex paths name a refused ``docs:`` entry and record it for doctor and lint.

BDL-083 S4, BDL-UX #449, ``beadloom-3x0f``. The full path and the incremental path each read
the graph's ``docs:`` entries, and a refusal the second forgot would vanish from ``doctor`` and
``lint`` after the first document edit. The error line is the reindex's channel for a graph
declaration it cannot honour, the one ``load_graph`` reports through.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.reindex import incremental_reindex, reindex
from beadloom.infrastructure.db import open_db
from beadloom.infrastructure.declared_doc_path import read_refused_docs
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path

_SENTENCE = (
    "Node 'added' declares docs: ../NOTES.md, which resolves outside docs/ (docs_dir); "
    "refused: move the document under docs/ and declare it there."
)


def _recorded(root: Path) -> list[tuple[str, str, str, str]]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return [(r.ref_id, r.entry, r.docs_dir, r.graph_file) for r in read_refused_docs(conn)]
    finally:
        conn.close()


def test_the_full_and_the_incremental_path_name_and_record_the_refusal(tmp_path: Path) -> None:
    root = project.build(tmp_path / "p", [project.OUTSIDE], files=["NOTES.md"])
    full = reindex(root)
    assert full.errors == [_SENTENCE]
    expected = [(project.NODE, project.OUTSIDE, "docs", ".beadloom/_graph/graph.yml")]
    assert _recorded(root) == expected

    (root / "docs" / f"{project.STEADY}.md").write_text("# steady\n\nEdited.\n", encoding="utf-8")
    incremental = incremental_reindex(root)
    assert not incremental.nothing_changed
    assert incremental.errors == [_SENTENCE]
    assert _recorded(root) == expected


def test_a_fixed_entry_leaves_no_refusal_behind(tmp_path: Path) -> None:
    root = project.build(tmp_path / "p", [project.OUTSIDE], files=["NOTES.md", "docs/NOTES.md"])
    reindex(root)
    graph = root / ".beadloom" / "_graph" / "graph.yml"
    text = graph.read_text(encoding="utf-8")
    graph.write_text(text.replace(project.OUTSIDE, "NOTES.md"), encoding="utf-8")
    assert incremental_reindex(root).errors == []
    assert _recorded(root) == []


def test_a_well_formed_graph_reports_no_refusal(tmp_path: Path) -> None:
    root = project.build(tmp_path / "p", ["README.md"], files=["docs/README.md"])
    assert reindex(root).errors == []
    assert _recorded(root) == []
