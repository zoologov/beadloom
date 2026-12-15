"""``sync-check`` names a document changed after the index, and does not fail on it.

BDL-UX #392, ``beadloom-597t``, the owner's rule of 2026-10-24, through the command line. A
document edited beside code that did not move reads ``[doc changed]`` on its row with the
reindex named, is counted in a bucket of its own on the closing line and in ``--json``'s
summary, and alone leaves the exit code at 0. The code edited alone, and the code and the
document edited together, still exit 2. ``sync-update --yes`` over such a ref says the document
changed rather than that no document was revised, and the pre-commit hook's form,
``--staged --porcelain``, exits 0 on a commit that stages the document.

Every state is produced through the real commands over
:mod:`tests.support.stale_pair_project`.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, Any

from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

ALPHA = f"{project.SOURCE}alpha.py"
BETA = f"{project.SOURCE}beta.py"
DOCUMENT = f"docs/{project.DOC_PATH}"
#: The exit code ``sync-check`` returns when a pair reads stale or missing.
STALE_EXIT_CODE = 2


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _checked_once(tmp_path: Path) -> Path:
    root = project.build(tmp_path / "proj")
    assert _cli(root, "sync-check").exit_code == 0
    return root


def _edit_the_document(root: Path) -> None:
    text = project.document_naming(*project.MODULES) + "\nThe widgets also count.\n"
    project.write(root, DOCUMENT, text)


def _move_the_code(root: Path) -> None:
    project.write(root, ALPHA, project.annotated_module("alpha", body="return 1"))


def _closing_line(output: str) -> str:
    (line,) = [line for line in output.splitlines() if line.startswith("Sync check: ")]
    return line


class TestTheDocumentEditedAlone:
    def test_each_row_reads_doc_changed_and_names_the_reindex(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        result = _cli(root, "sync-check")

        for code_path in (ALPHA, BETA):
            (row,) = [line for line in result.output.splitlines() if code_path in line]
            assert row.startswith("  [doc changed] widgets: "), row
            assert "after the index was built" in row, row
            assert "`beadloom reindex`" in row, row
        assert "[stale]" not in result.output

    def test_the_closing_line_counts_them_in_a_bucket_of_their_own(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        line = _closing_line(_cli(root, "sync-check").output)

        assert ": 0 ok, 0 stale, 0 missing, 0 unverified, 0 exempt, " in line, line
        assert ", 2 doc_changed" in line, line

    def test_the_exit_code_is_0(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        assert _cli(root, "sync-check").exit_code == 0

    def test_the_json_summary_counts_them_and_the_sum_is_the_total(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        result = _cli(root, "sync-check", "--json")
        data = json.loads(result.stdout)
        summary = data["summary"]
        buckets = ("ok", "stale", "missing", "unverified", "exempt", "incomplete", "doc_changed")

        assert result.exit_code == 0
        assert summary.get("doc_changed") == 2, summary
        assert summary["stale"] == 0
        assert sum(summary[key] for key in buckets) == summary["total"]
        pairs = {p["code_path"]: (p["status"], p["reason"]) for p in data["pairs"]}
        assert pairs[ALPHA] == pairs[BETA] == ("doc_changed", "doc_changed")

    def test_porcelain_names_the_verdict_and_the_reason(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        result = _cli(root, "sync-check", "--porcelain")

        assert result.exit_code == 0
        assert f"doc_changed\twidgets\t{project.DOC_PATH}\t{ALPHA}\tdoc_changed" in result.output

    def test_the_report_counts_them_apart_from_ok_and_stale(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        result = _cli(root, "sync-check", "--report")

        assert result.exit_code == 0
        # One row per verdict since BDL-UX #419, labelled with the token the closing line counts;
        # the remedy is the row's own words, under the verdict's section.
        assert "| stale | 0 |" in result.output
        assert "| doc_changed | 2 |" in result.output
        assert "### `doc_changed` rows" in result.output
        assert "`beadloom reindex` records" in result.output

    def test_a_reindex_records_the_document_and_the_pairs_read_ok(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        assert _cli(root, "sync-check").exit_code == 0
        assert _cli(root, "reindex").exit_code == 0

        line = _closing_line(_cli(root, "sync-check").output)

        assert ": 2 ok, 0 stale, " in line, line
        assert ", 0 doc_changed" in line, line

    def test_status_counts_no_stale_pair(self, tmp_path: Path) -> None:
        """``status`` reads the verdict the check recorded, which is not stale."""
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        _cli(root, "sync-check")

        data = json.loads(_cli(root, "status", "--json").stdout)

        assert data["stale_count"] == 0, data

    def test_sync_update_says_the_document_changed_and_names_the_reindex(
        self, tmp_path: Path
    ) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        result = _cli(root, "sync-update", project.REF_ID, "--yes")

        assert result.exit_code == 0
        assert "no document has been revised" not in result.output
        # Each doc_changed pair is named with the reindex that records it (BDL-UX #395).
        named = [ln for ln in result.output.splitlines() if "(doc_changed) — " in ln]
        assert len(named) == 2, result.output
        assert all("`beadloom reindex`" in line for line in named), result.output

    def test_sync_update_check_marks_the_pairs_doc_changed(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)

        result = _cli(root, "sync-update", project.REF_ID, "--check")

        assert result.exit_code == 0
        # The row `sync-check` prints, since `--check` prints through its formatter (#394).
        row = f"  [doc changed] {project.REF_ID}: {project.DOC_PATH} <-> {ALPHA} ("
        assert row in result.output, result.output
        assert "[stale]" not in result.output

    def test_the_pre_commit_form_exits_0_on_a_commit_that_stages_the_document(
        self, tmp_path: Path
    ) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        subprocess.run(  # noqa: S603
            ["git", "add", DOCUMENT],  # noqa: S607
            cwd=root,
            check=True,
            capture_output=True,
        )

        result = _cli(root, "sync-check", "--staged", "--porcelain")

        assert result.exit_code == 0, result.output
        assert f"doc_changed\twidgets\t{project.DOC_PATH}\t{ALPHA}\tdoc_changed" in result.output


class TestTheCodeMoved:
    def test_the_code_edited_alone_exits_2(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _move_the_code(root)

        result = _cli(root, "sync-check")

        assert result.exit_code == STALE_EXIT_CODE
        assert f"  [stale] widgets: {project.DOC_PATH} <-> {ALPHA} (hash_changed)" in (
            result.output
        )
        assert ": 1 ok, 1 stale, " in _closing_line(result.output)

    def test_both_edited_exit_2_with_the_moved_pair_stale(self, tmp_path: Path) -> None:
        root = _checked_once(tmp_path)
        _edit_the_document(root)
        _move_the_code(root)

        first = _cli(root, "sync-check")
        second = _cli(root, "sync-check")

        for result in (first, second):
            assert result.exit_code == STALE_EXIT_CODE
            line = _closing_line(result.output)
            assert ": 0 ok, 1 stale, " in line, line
            assert ", 1 doc_changed" in line, line
