"""The ``sync-check --report`` Markdown carries the reference rows the plain run prints.

BDL-083 S4, BDL-UX #425, ``beadloom-rrx9``, #419's rule extended to the second population the
plain run prints. The report read the pair rows and not the rows ``check_reference_drift``
produces, so it closed 'All documentation is up to date.' beside a drifted reference document.
These tests hold what the scenarios do not reach: a report over reference rows and no pair, the
place of the reference section, and three guards that held before this bead and must hold
after it — the every-verdict report byte for byte, the plain run and ``--json`` over a
reference-bearing project, and the ``--since`` report, which evaluates no reference.
"""

from __future__ import annotations

import json
import subprocess
from typing import TYPE_CHECKING, Any

from click.testing import CliRunner

from beadloom.services.cli import main
from beadloom.services.commands.docsync import _build_sync_report
from tests.support import every_verdict_project, reference_document_project

if TYPE_CHECKING:
    from pathlib import Path

#: The sentence the report closes with when it finds nothing to attend to.
UP_TO_DATE = "All documentation is up to date."

#: The words every reference line of the report opens with.
REFERENCE_LEAD = "reference document(s), each compared with the surface it watches:"

#: The whole-project report over the every-verdict project, which holds no reference document,
#: as the tree at ``35ad654d`` printed it (measured before this bead), up to the instrument line.
#: One line moved since (BDL-UX #442, the review's Nitpick 4): the re-attest remedy was followed
#: by two blank lines and is followed by one, the next section's own. A second moved by
#: BDL-UX #461: the note under the table called the exempt row judged and names it apart.
EVERY_VERDICT_REPORT_419 = (
    "## Beadloom Doc Sync Report\n"
    "\n"
    "| Status | Count |\n"
    "|--------|-------|\n"
    "| missing | 1 |\n"
    "| stale | 1 |\n"
    "| incomplete | 1 |\n"
    "| unchecked | 0 |\n"
    "| unverified | 1 |\n"
    "| doc_changed | 1 |\n"
    "| exempt | 1 |\n"
    "| ok | 2 |\n"
    "\n"
    "`unchecked` counts the nodes that declare a document and contribute no pair; "
    "the other verdicts count the 8 row(s) the check read: 6 judged, 1 not verified, "
    "1 exempt by declaration.\n"
    "\n"
    "### `missing` rows\n"
    "\n"
    "```text\n"
    "  [missing] gone: gone.md <-> src/gone/gone.py (the paired code file is gone)\n"
    "```\n"
    "\n"
    "### Stale Pairs\n"
    "\n"
    "| Node | Doc | Changed Code |\n"
    "|------|-----|-------------|\n"
    "| moved | `moved.md` | `src/moved/moved.py` |\n"
    "\n"
    "> Run `beadloom sync-update <ref_id>` to review and re-attest a pair stale on "
    "hash_changed, hash_changed_since_head, symbols_changed\n"
    "\n"
    "### `incomplete` rows\n"
    "\n"
    "```text\n"
    "  [warn] thin: thin.md (missing sections: Features)\n"
    "```\n"
    "\n"
    "### `unverified` rows\n"
    "\n"
    "```text\n"
    "  [not verified] unsure: unsure.md <-> src/unsure/unsure.py (not checked: no "
    "baseline — the index was rebuilt and git could not supply one)\n"
    "```\n"
    "\n"
    "### `doc_changed` rows\n"
    "\n"
    "```text\n"
    "  [doc changed] edited: edited.md <-> src/edited/edited.py (the document "
    "changed after the index was built and its code did not; `beadloom reindex` "
    "records the document's new hash)\n"
    "```\n"
    "\n"
)

#: The plain run's rows over the reference-bearing project, as the tree at ``35ad654d`` printed
#: them (measured before this bead), up to the closing line.
PLAIN_ROWS_BEFORE = [
    "  [ok] steady: steady.md <-> src/steady/steady.py",
    "  [ok] docs/commands.md (watches=cli)",
    "  [warn] docs/overview.md (surface drift: watches=graph; run "
    "`beadloom sync-update docs/overview.md`)",
    "  [warn] declared surface not recorded — run `beadloom sync-check --record-surface` to "
    "record it, so a future run can tell when the surface shrinks",
]


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _pair(status: str = "ok", reason: str = "ok") -> dict[str, Any]:
    return {
        "status": status,
        "ref_id": "widgets",
        "doc_path": "widgets.md",
        "code_path": "src/widgets/widgets.py",
        "reason": reason,
        "details": "",
    }


def _reference(status: str, doc_path: str = "docs/overview.md") -> dict[str, Any]:
    return {
        "status": status,
        "doc_path": doc_path,
        "watches": "graph",
        "reason": status,
        "severity": "warning",
    }


def test_a_report_with_no_reference_row_is_byte_identical_to_the_419_report(
    tmp_path: Path,
) -> None:
    # A guard, green before this bead: a project that declares no reference document gets the
    # report #419 shipped, with no reference line added.
    root = every_verdict_project.build(tmp_path / "proj")

    result = _cli(root, "sync-check", "--report")

    assert result.exit_code == 2, result.output
    report, instrument = result.stdout.rsplit("_Doc sync report", 1)
    assert report == EVERY_VERDICT_REPORT_419
    assert instrument.startswith("; measured by beadloom "), instrument


def test_the_plain_run_and_json_over_reference_documents_are_unchanged(tmp_path: Path) -> None:
    # A guard, green before this bead: the bead moves the report and nothing else.
    root = reference_document_project.build(tmp_path / "proj")

    plain = _cli(root, "sync-check")
    data = json.loads(_cli(root, "sync-check", "--json").stdout)

    assert plain.exit_code == 0, plain.output
    assert plain.stdout.splitlines()[:-1] == PLAIN_ROWS_BEFORE
    assert data["summary"]["surface_drift"] == 1
    assert data["references"] == [
        {
            "status": "ok",
            "doc_path": "docs/commands.md",
            "watches": "cli",
            "reason": "ok",
            "severity": "warning",
        },
        {
            "status": "surface_drift",
            "doc_path": "docs/overview.md",
            "watches": "graph",
            "reason": "surface_drift",
            "severity": "warning",
        },
    ]


def test_a_report_over_reference_rows_and_no_pair_counts_them_and_does_not_say_up_to_date() -> (
    None
):
    # #419's precondition stands: zero pair rows judged is nothing measured, whatever the
    # reference rows say.
    report = _build_sync_report([], references=[_reference("ok")])

    lines = report.splitlines()
    assert f"The project's 1 {REFERENCE_LEAD}" in lines
    assert "| surface_drift | 0 |" in lines
    assert UP_TO_DATE not in report


def test_a_drifted_reference_row_alone_withholds_up_to_date() -> None:
    clean = _build_sync_report([_pair()], references=[_reference("ok")])
    drifted = _build_sync_report([_pair()], references=[_reference("surface_drift")])

    assert UP_TO_DATE in clean.splitlines()
    assert UP_TO_DATE not in drifted


def test_the_reference_section_follows_every_pair_section_as_the_plain_run_prints_them() -> None:
    # The plain run prints the pair rows, then the reference rows: the report keeps that order.
    report = _build_sync_report(
        [_pair("missing", "code_missing"), _pair("unverified", "no_baseline")],
        references=[_reference("surface_drift")],
    )

    headings = [line for line in report.splitlines() if line.startswith("### ")]
    assert headings == [
        "### `missing` rows",
        "### `unverified` rows",
        "### `surface_drift` rows",
    ]


def test_the_report_against_a_git_ref_names_no_reference_document(tmp_path: Path) -> None:
    # A guard, green before this bead: ``--since`` evaluates no reference document, so its
    # report counts none, as its plain run prints none.
    root = reference_document_project.build(tmp_path / "proj")
    for args in (
        ("init", "-q", "-b", "main"),
        ("config", "user.email", "test@example.invalid"),
        ("config", "user.name", "Test"),
        ("add", "--", "."),
        ("commit", "-q", "-m", "baseline"),
    ):
        subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)  # noqa: S603, S607

    result = _cli(root, "sync-check", "--report", "--since", "HEAD")

    assert result.exit_code == 0, result.output
    assert REFERENCE_LEAD not in result.stdout
    assert "docs/overview.md" not in result.stdout
