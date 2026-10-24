"""``sync-update <ref> --check`` names each pair's own verdict, in ``sync-check``'s words.

BDL-083 S4, BDL-UX #394, ``beadloom-9r6o``, the family's standing rule: a surface names the
pair's own verdict, one reader for every surface. ``--check`` chose its marker from two words,
so a pair the check reads ``missing``, ``unverified`` or ``exempt`` printed ``[ok]``, and the
document a peer-relative shape check reads ``incomplete`` had no row at all, because ``--check``
passed the check no section requirements. Measured on HEAD 6cd53c60 over
:mod:`tests.support.every_verdict_project`: ``gone``, ``unsure`` and ``excused`` each printed
``[ok]``, and ``thin`` printed one ``[ok]`` row where ``sync-check`` printed two rows.

``--check`` now prints each row through the formatter ``sync-check`` prints it with, so a row
of one is a row of the other, and closes with a line that counts the ref's rows by verdict.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: The marker ``sync-check`` prints for each verdict's row.
MARKERS = {
    "ok": "[ok]",
    "stale": "[stale]",
    "missing": "[missing]",
    "unverified": "[not verified]",
    "doc_changed": "[doc changed]",
    "exempt": "[exempt]",
    "incomplete": "[warn]",
}

#: The words a line of one ref's rows states the project's reach under (BDL-UX #410).
PROJECT_REACH = "untracked check read across the project: "

#: The verdicts the closing line counts, in its order.
COUNTED = ("ok", "stale", "missing", "unverified", "exempt", "incomplete", "doc_changed")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One project for the module: ``--check`` reads it and writes no verdict of its own."""
    return project.build(tmp_path_factory.mktemp("every-verdict") / "proj")


def _rows(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.startswith("  [")]


def _sync_check_rows_of(root: Path, ref_id: str) -> list[str]:
    """The rows ``sync-check`` prints for *ref_id*, as it prints them."""
    return [row for row in _rows(_cli(root, "sync-check").output) if f"] {ref_id}: " in row]


def _closing_line(output: str, ref_id: str) -> str:
    lines = [line for line in output.splitlines() if line.startswith(f"Sync check of {ref_id}: ")]
    assert len(lines) == 1, output
    return lines[0]


def _project_reach(root: Path) -> str:
    """The reach ``sync-check``'s whole-project line states, without its clause's words."""
    output = _cli(root, "sync-check").output
    lines = [ln for ln in output.splitlines() if ln.startswith("Sync check: ")]
    assert len(lines) == 1, output
    return lines[0].split("; untracked check read: ", 1)[1].split("; ", 1)[0]


def _counts(line: str) -> dict[str, int]:
    """The closing line's count per verdict, read from its ``N row(s): ...`` clause."""
    clause = line.split(" row(s): ", 1)[1].split(";", 1)[0]
    return {verdict: int(count) for count, verdict in re.findall(r"(\d+) (\w+)", clause)}


@pytest.mark.parametrize("verdict", sorted(project.REFS))
class TestEachRowIsTheSyncCheckRow:
    """A row of ``--check`` is the row ``sync-check`` prints for the same pair."""

    def test_the_rows_are_sync_checks_rows_for_the_ref(self, root: Path, verdict: str) -> None:
        ref_id = project.REFS[verdict]

        result = _cli(root, "sync-update", ref_id, "--check")

        assert result.exit_code == 0, result.output
        assert _rows(result.output) == _sync_check_rows_of(root, ref_id), result.output

    def test_the_row_carries_the_verdicts_own_marker(self, root: Path, verdict: str) -> None:
        ref_id = project.REFS[verdict]

        rows = _rows(_cli(root, "sync-update", ref_id, "--check").output)

        assert any(row.startswith(f"  {MARKERS[verdict]} {ref_id}: ") for row in rows), rows

    def test_the_closing_line_counts_the_verdict(self, root: Path, verdict: str) -> None:
        ref_id = project.REFS[verdict]

        line = _closing_line(_cli(root, "sync-update", ref_id, "--check").output, ref_id)

        assert _counts(line)[verdict] == 1, line
        assert "measured by beadloom" in line, line

    def test_the_closing_line_names_the_reach_as_the_projects(
        self, root: Path, verdict: str
    ) -> None:
        """BDL-UX #410: the line counts one ref's rows; the reach it states is the project's."""
        ref_id = project.REFS[verdict]

        line = _closing_line(_cli(root, "sync-update", ref_id, "--check").output, ref_id)

        assert f"; {PROJECT_REACH}{_project_reach(root)}; " in line, line
        assert "; untracked check read: " not in line, line


@pytest.mark.parametrize("verdict", ["missing", "unverified", "exempt", "doc_changed", "stale"])
def test_a_pair_that_is_not_ok_does_not_read_ok(root: Path, verdict: str) -> None:
    """The defect itself: ``[ok]`` over a pair the check did not read ok."""
    output = _cli(root, "sync-update", project.REFS[verdict], "--check").output

    assert "[ok]" not in output, output


def test_the_closing_line_counts_every_verdict_zero_included(root: Path) -> None:
    """The document of ``thin`` lacks a section its peers carry: two rows, two verdicts."""
    line = _closing_line(
        _cli(root, "sync-update", project.INCOMPLETE, "--check").output, project.INCOMPLETE
    )

    counts = ", ".join(
        f"{1 if verdict in ('ok', 'incomplete') else 0} {verdict}" for verdict in COUNTED
    )
    assert line.startswith(f"Sync check of {project.INCOMPLETE}: 2 row(s): {counts}"), line


def test_the_ref_reads_the_same_rows_twice(root: Path) -> None:
    """``--check`` moves no verdict: a second run prints what the first printed."""
    first = _cli(root, "sync-update", project.MISSING, "--check").output
    second = _cli(root, "sync-update", project.MISSING, "--check").output

    assert first == second
