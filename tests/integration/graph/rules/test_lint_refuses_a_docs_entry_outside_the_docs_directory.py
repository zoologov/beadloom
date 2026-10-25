"""``lint`` reports a refused ``docs:`` entry as an error finding, rules or none.

BDL-083 S4, BDL-UX #449, ``beadloom-3x0f``. No rule in ``rules.yml`` declares it: a document
inside ``docs_dir`` is the graph's contract, so the finding is stated on every project the
lint reads an index of. The sentence is the one the reindex printed.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from beadloom.application.reindex import incremental_reindex
from beadloom.graph.linter import format_json, format_porcelain, lint
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path

_RULES = """version: 3
rules:
  - name: no-cycles
    description: no cycles
    severity: error
    forbid_cycles:
      edge_kind: depends_on
"""


def _project(tmp_path: Path, *, rules: bool) -> Path:
    root = project.build(tmp_path / "p", [project.OUTSIDE], files=["NOTES.md"])
    if rules:
        (root / ".beadloom" / "_graph" / "rules.yml").write_text(_RULES, encoding="utf-8")
    return root


def test_the_finding_names_the_node_the_entry_and_the_graph_file(tmp_path: Path) -> None:
    result = lint(_project(tmp_path, rules=True), reindex=incremental_reindex)
    assert result.has_errors
    findings = json.loads(format_json(result))["findings"]
    # The cycle rule has no depends_on edge to judge here and says so as a liveness finding.
    (finding,) = [f for f in findings if f["rule"] == "docs-inside-docs-dir"]
    assert finding["kind"] == "declared_doc_outside_docs_dir"
    assert finding["rule"] == "docs-inside-docs-dir"
    assert finding["severity"] == "error"
    assert finding["node"] == project.NODE
    assert finding["locations"] == [{"file": ".beadloom/_graph/graph.yml"}]
    assert finding["why"].startswith("Node 'added' declares docs: ../NOTES.md, which resolves")
    assert finding["remediation"] == "move the document under docs/ and declare it there"
    assert (
        "docs-inside-docs-dir:declared_doc_outside_docs_dir:error:"
        ".beadloom/_graph/graph.yml::added:"
    ) in format_porcelain(result).splitlines()


def test_a_project_without_rules_is_still_refused(tmp_path: Path) -> None:
    result = lint(_project(tmp_path, rules=False), reindex=incremental_reindex)
    assert result.rules_evaluated == 0
    assert [v.rule_name for v in result.violations] == ["docs-inside-docs-dir"]


def test_without_rules_or_an_index_there_is_nothing_to_refuse(tmp_path: Path) -> None:
    root = project.build(tmp_path / "p", [project.OUTSIDE], files=["NOTES.md"])
    assert lint(root).violations == []
