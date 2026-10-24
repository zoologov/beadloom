"""A reference document's row reads the same in ``sync-check`` and in every ``sync-update`` mode.

BDL-083 S4, BDL-UX #395, ``beadloom-pnpr``. A reference document (one that declares
``<!-- beadloom:watches=... -->``) had two wordings: ``sync-check`` printed
``[warn] <doc> (surface drift: watches=...; run `beadloom sync-update <doc>`)`` and
``sync-update <doc> --check`` printed ``[surface drift] <doc> watches ...``, measured on f990f5f3.
``--yes`` and the interactive mode printed no row at all and re-baselined the document whether
or not its surface had moved, and ``--all --yes`` counted every reference document as
re-baselined, the ones that had not drifted included.

The row is now one line made by one function, ``sync-check``'s wording kept, and a mode that
attests re-baselines only a document whose watched surface moved.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
import yaml
from click.testing import CliRunner

from beadloom.application.reindex import incremental_reindex, reindex
from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

DOC = "docs/architecture.md"

#: The editor the interactive mode opens: it changes nothing and exits 0.
EDITOR = {"EDITOR": "true", "VISUAL": "true"}


def _graph(*refs: str) -> str:
    return yaml.dump({"nodes": [{"ref_id": r, "kind": "feature", "summary": r} for r in refs]})


@pytest.fixture()
def root(tmp_path: Path) -> Path:
    """A project whose architecture document watches the graph; indexed, no drift."""
    project = tmp_path / "proj"
    (project / ".beadloom" / "_graph").mkdir(parents=True)
    (project / ".beadloom" / "_graph" / "graph.yml").write_text(_graph("F1"))
    (project / "docs").mkdir()
    (project / DOC).write_text("<!-- beadloom:watches=graph -->\n# Architecture\nProse.\n")
    reindex(project)
    return project


def _drift(root: Path) -> None:
    (root / ".beadloom" / "_graph" / "graph.yml").write_text(_graph("F1", "F2"))
    incremental_reindex(root)


def _cli(root: Path, *args: str, answers: str | None = None) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)], input=answers, env=EDITOR)


def _reference_rows(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.startswith("  [") and DOC in line]


def _sync_check_row(root: Path) -> str:
    rows = _reference_rows(_cli(root, "sync-check").output)
    assert len(rows) == 1, rows
    return rows[0]


@pytest.mark.parametrize("drifted", [True, False], ids=["drifted", "fresh"])
@pytest.mark.parametrize(
    "args", [["--check"], ["--yes"], []], ids=["--check", "--yes", "interactive"]
)
def test_every_mode_prints_the_row_sync_check_prints(
    root: Path, drifted: bool, args: list[str]
) -> None:
    if drifted:
        _drift(root)
    expected = _sync_check_row(root)

    result = _cli(root, "sync-update", DOC, *args, answers="y\n")

    assert result.exit_code == 0, result.output
    assert _reference_rows(result.output)[:1] == [expected], result.output


def test_the_drifted_row_keeps_sync_checks_wording(root: Path) -> None:
    _drift(root)

    row = _cli(root, "sync-update", DOC, "--check").output.splitlines()[0]

    assert row == (
        f"  [warn] {DOC} (surface drift: watches=graph; run `beadloom sync-update {DOC}`)"
    )


def test_yes_over_a_fresh_reference_doc_re_baselines_nothing(root: Path) -> None:
    result = _cli(root, "sync-update", DOC, "--yes")

    assert result.exit_code == 0, result.output
    assert "Re-baselined" not in result.output, result.output
    assert "has not moved" in result.output, result.output


def test_yes_over_a_drifted_reference_doc_re_baselines_it(root: Path) -> None:
    _drift(root)

    result = _cli(root, "sync-update", DOC, "--yes")

    assert f"Re-baselined reference doc {DOC}." in result.output, result.output
    assert "surface drift" not in _sync_check_row(root)


def test_the_interactive_mode_leaves_a_drifted_doc_the_person_declined(root: Path) -> None:
    _drift(root)

    result = _cli(root, "sync-update", DOC, answers="n\n")

    assert result.exit_code == 0, result.output
    assert "surface drift" in _sync_check_row(root)


def test_the_interactive_mode_re_baselines_a_drifted_doc_after_the_edit(root: Path) -> None:
    _drift(root)

    result = _cli(root, "sync-update", DOC, answers="y\n")

    assert f"Re-baselined reference doc {DOC}." in result.output, result.output
    assert "surface drift" not in _sync_check_row(root)


def test_all_counts_only_the_reference_docs_that_drifted(root: Path) -> None:
    fresh = _cli(root, "sync-update", "--all", "--yes").output
    _drift(root)
    drifted = _cli(root, "sync-update", "--all", "--yes").output

    assert "reference doc" not in fresh, fresh
    assert "Re-baselined 1 reference doc(s)." in drifted, drifted
    assert _reference_rows(drifted) == [
        f"  [warn] {DOC} (surface drift: watches=graph; run `beadloom sync-update {DOC}`)"
    ], drifted
