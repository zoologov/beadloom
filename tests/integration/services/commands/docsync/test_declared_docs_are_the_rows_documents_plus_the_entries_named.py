"""``sync-check``'s ``declared_docs`` is the documents its rows show plus the entries it names.

BDL-083 S4, BDL-UX #455, ``beadloom-gy2n``. Measured at ``af7019d6``: ``declared_docs: 3`` over
two rows (``../NOTES.md`` refused by the reindex, named nowhere) and ``declared_docs: 2`` over one
row (``docs/x.txt``, no document type the index reads, named nowhere). The owner's rulings of
2026-10-25 and 2026-10-27: a ``docs:`` entry is never dropped silently, and a number the reader
cannot reconcile with the rows under it is a false number.

The identity is asserted over both measured shapes and over this repository's own snapshot. A
named entry is not a row: the closing line's count and every exit code stay what they were.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.application.reindex import reindex
from beadloom.services.cli import main
from tests.support import docs_outside_docs_dir_project as project

if TYPE_CHECKING:
    from pathlib import Path

#: The two measured shapes: the node's entries, the files on disk, and the exit code.
_REFUSED = ([project.OUTSIDE, project.DOCS_RELATIVE], ["NOTES.md", "README.md"], 2)
_NOT_A_DOCUMENT = (["x.txt"], ["docs/x.txt"], 0)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _built(tmp_path: Path, shape: tuple[list[str], list[str], int]) -> Path:
    entries, files, _code = shape
    root = project.build(tmp_path / "p", entries, files=files)
    reindex(root)
    return root


def _documents_the_rows_show(data: dict[str, Any], docs_dir: str = "docs") -> set[str]:
    """The documents of the pair and unchecked rows, docs-relative.

    A ``missing`` row of a declared document names it as the graph's project-relative path,
    every other row docs-relative, so the docs directory is taken off the first spelling.
    """
    pairs = {str(p["doc_path"]).removeprefix(f"{docs_dir}/") for p in data["pairs"]}
    return (pairs - {""}) | {str(u["doc_path"]) for u in data["unchecked"]}


def _assert_the_count_adds_up(data: dict[str, Any]) -> None:
    shown = _documents_the_rows_show(data)
    named = data["declared_without_row"]
    assert data["summary"]["declared_docs"] == len(shown) + len(named), (shown, named)


@pytest.mark.parametrize("shape", [_REFUSED, _NOT_A_DOCUMENT], ids=["refused", "not-a-document"])
def test_the_json_count_adds_up_over_both_measured_shapes(
    tmp_path: Path, shape: tuple[list[str], list[str], int]
) -> None:
    # Arrange
    root = _built(tmp_path, shape)

    # Act
    result = _cli(root, "sync-check", "--json")

    # Assert
    assert result.exit_code == shape[2], result.output
    _assert_the_count_adds_up(json.loads(result.stdout))


def test_the_refused_count_is_read_from_the_reindexs_refusals(tmp_path: Path) -> None:
    # Arrange
    root = _built(tmp_path, _REFUSED)

    # Act
    data = json.loads(_cli(root, "sync-check", "--json").stdout)

    # Assert
    assert data["summary"]["refused_docs"] == 1
    assert data["declared_without_row"] == [
        {
            "ref_id": project.NODE,
            "entry": project.OUTSIDE,
            "reason": "refused_outside_docs_dir",
            "why": "refused: outside docs/",
        }
    ]


@pytest.mark.parametrize("shape", [_REFUSED, _NOT_A_DOCUMENT], ids=["refused", "not-a-document"])
def test_a_named_entry_is_not_a_row_of_the_closing_line(
    tmp_path: Path, shape: tuple[list[str], list[str], int]
) -> None:
    # Arrange
    root = _built(tmp_path, shape)
    data = json.loads(_cli(root, "sync-check", "--json").stdout)

    # Act
    result = _cli(root, "sync-check")

    # Assert
    closing = [ln for ln in result.stdout.splitlines() if ln.startswith("Sync check: ")]
    assert closing[0].startswith(f"Sync check: {data['summary']['total']} row(s): "), closing
    assert result.exit_code == shape[2], result.output


def test_a_ref_narrowing_names_the_entries_of_its_ref_and_keeps_the_project_counts(
    tmp_path: Path,
) -> None:
    # Arrange
    root = _built(tmp_path, _REFUSED)

    # Act
    own = json.loads(_cli(root, "sync-check", "--json", "--ref", project.NODE).stdout)
    other = json.loads(_cli(root, "sync-check", "--json", "--ref", project.STEADY).stdout)
    plain = _cli(root, "sync-check", "--ref", project.STEADY)

    # Assert: the counts are the project's, as `declared_docs` is; the names follow the rows.
    assert [n["entry"] for n in own["declared_without_row"]] == [project.OUTSIDE]
    assert other["declared_without_row"] == []
    assert (other["summary"]["declared_docs"], other["summary"]["refused_docs"]) == (3, 1)
    assert project.OUTSIDE not in plain.stdout


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607


#: ``steady``'s document with the sections a domain document is held to, so its row reads ``ok``.
_STEADY_DOC = (
    "# steady\n\n## Source\n\n`src/steady/steady.py`\n\n## Dependencies\n\nNone.\n\n"
    "## Features\n\n- `steady.py`\n"
)


def test_a_refs_own_named_entry_withholds_its_up_to_date_sentence(tmp_path: Path) -> None:
    # Arrange: `steady` has one `ok` row and declares a second entry the reindex refuses.
    root = project.build(tmp_path / "p", [project.DOCS_RELATIVE], files=["docs/README.md"])
    graph = root / ".beadloom" / "_graph" / "graph.yml"
    graph.write_text(
        graph.read_text(encoding="utf-8").replace("- steady.md", "- steady.md\n  - ../S.md"),
        encoding="utf-8",
    )
    (root / "docs" / "steady.md").write_text(_STEADY_DOC, encoding="utf-8")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "user.name", "Test")
    _git(root, "add", "--", ".")
    _git(root, "commit", "-q", "-m", "baseline")
    reindex(root)

    # Act
    report = _cli(root, "sync-check", "--report", "--ref", project.STEADY).stdout

    # Assert
    assert "  [warn] steady: ../S.md (refused: outside docs/)" in report.splitlines(), report
    assert "is up to date" not in report, report


def test_the_porcelain_record_is_unchanged(tmp_path: Path) -> None:
    # Arrange
    root = _built(tmp_path, _REFUSED)

    # Act
    porcelain = _cli(root, "sync-check", "--porcelain")

    # Assert: porcelain is the five-column record a hook parses and carries no count to correct.
    assert project.OUTSIDE not in porcelain.stdout, porcelain.stdout


def test_the_count_adds_up_over_this_repository(self_check_snapshot: Path) -> None:
    # Arrange
    data = json.loads(_cli(self_check_snapshot, "sync-check", "--json").stdout)

    # Act
    shown = _documents_the_rows_show(data)

    # Assert
    assert data["summary"]["declared_docs"] > 0, data["summary"]
    assert data["summary"]["refused_docs"] == 0, data["declared_without_row"]
    _assert_the_count_adds_up(data)
    assert len(shown) == data["summary"]["declared_docs"] - len(data["declared_without_row"])
