"""A narrowed ``sync-check --report`` counts the reference documents of its own rows.

BDL-083 S4, BDL-UX #445, ``beadloom-f4ij``. A ref's own declared document that carries a
``watches`` line is a reference document too, and the narrowed report closed
``All documentation of steady is up to date.`` while it named that document drifted. These
tests hold what the scenarios do not reach: the sentence over a reference document of the
report's rows built in memory, the plural form of the line naming them, a narrowed report that
holds no such document byte for byte, and the surfaces the bead leaves as they were — the
whole-project report, the plain run, ``--porcelain`` and the ``--json`` reference rows.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.application.ref_attestation import CheckPopulation
from beadloom.services.cli import main
from beadloom.services.commands.docsync import _build_sync_report
from tests.support import reference_document_project

if TYPE_CHECKING:
    from pathlib import Path

#: The pair row of the ``ok`` node, as ``run_sync_check`` produces it.
STEADY_PAIR = {
    "status": "ok",
    "ref_id": "steady",
    "doc_path": "steady.md",
    "code_path": "src/steady/steady.py",
    "reason": "ok",
}


def _reference(doc_path: str, status: str, *, declared_by: str | None = None) -> dict[str, Any]:
    """A reference row as ``check_reference_drift`` produces it, declared by *declared_by*."""
    return {
        "status": status,
        "doc_path": doc_path,
        "watches": "graph",
        "reason": status,
        "severity": "warning",
        "declared_by": declared_by,
        "pair_doc_path": doc_path.removeprefix("docs/") if declared_by else None,
    }


#: The project's three reference rows: the ok node's own document drifted, and two of nobody's.
REFERENCES = [
    _reference("docs/commands.md", "ok"),
    _reference("docs/overview.md", "surface_drift"),
    _reference("docs/steady.md", "surface_drift", declared_by="steady"),
]

#: The whole-project report over the project whose ok node's own document drifted, as the tree
#: at ``73b85df4`` printed it (measured before this bead), up to the instrument line.
WHOLE_PROJECT_REPORT = (
    "## Beadloom Doc Sync Report\n"
    "\n"
    "| Status | Count |\n"
    "|--------|-------|\n"
    "| missing | 0 |\n"
    "| stale | 0 |\n"
    "| incomplete | 0 |\n"
    "| unchecked | 0 |\n"
    "| unverified | 0 |\n"
    "| doc_changed | 0 |\n"
    "| exempt | 0 |\n"
    "| ok | 1 |\n"
    "\n"
    "`unchecked` counts the nodes that declare a document and contribute no pair; "
    "the other verdicts count the 1 row(s) the check judged.\n"
    "\n"
    "The project's 3 reference document(s), each compared with the surface it watches:\n"
    "\n"
    "| Reference status | Count |\n"
    "|------------------|-------|\n"
    "| surface_drift | 2 |\n"
    "| ok | 1 |\n"
    "\n"
    "### `surface_drift` rows\n"
    "\n"
    "```text\n"
    "  [warn] docs/overview.md (surface drift: watches=graph; "
    "run `beadloom sync-update docs/overview.md`)\n"
    "  [warn] docs/steady.md (surface drift: watches=graph; "
    "run `beadloom sync-update docs/steady.md`)\n"
    "```\n"
)

#: ``--porcelain`` over the same project at ``73b85df4``.
PORCELAIN = (
    "ok\tsteady\tsteady.md\tsrc/steady/steady.py\tok\n"
    "ok\t\tdocs/commands.md\t\tok\n"
    "surface_drift\t\tdocs/overview.md\t\tsurface_drift\n"
    "surface_drift\t\tdocs/steady.md\t\tsurface_drift\n"
)

#: The plain ``sync-check --ref steady`` rows at ``73b85df4``, before its closing line.
PLAIN_ROWS = [
    "  [ok] steady: steady.md <-> src/steady/steady.py",
    "  [ok] docs/commands.md (watches=cli)",
    "  [warn] docs/overview.md (surface drift: watches=graph; "
    "run `beadloom sync-update docs/overview.md`)",
    "  [warn] docs/steady.md (surface drift: watches=graph; "
    "run `beadloom sync-update docs/steady.md`)",
]

#: The keys a ``--json`` reference row carries, as it carried them at ``73b85df4``.
JSON_REFERENCE_KEYS = ["status", "doc_path", "watches", "reason", "severity"]


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    return reference_document_project.build(tmp_path / "proj", declared_reference=True)


def _before_instrument(stdout: str) -> str:
    lines = stdout.splitlines(keepends=True)
    return "".join(lines[: next(i for i, line in enumerate(lines) if line.startswith("_Doc"))])


def test_a_drifted_document_of_the_reports_rows_withholds_the_narrowed_sentence() -> None:
    report = _build_sync_report(
        [STEADY_PAIR], population=CheckPopulation(ref_id="steady"), references=REFERENCES
    )
    assert "All documentation of steady is up to date." not in report.splitlines()
    assert "1 of the 3 is a document of steady: `docs/steady.md` (surface_drift)." in (
        report.splitlines()
    )


def test_a_drifted_reference_document_of_no_row_of_the_report_leaves_the_sentence() -> None:
    # i72n's call 1, kept: the project's drift beside a ref with no reference document of its
    # own is the project's, named as the project's, and decides the whole-project sentence only.
    references = [_reference("docs/overview.md", "surface_drift")]
    report = _build_sync_report(
        [STEADY_PAIR], population=CheckPopulation(ref_id="steady"), references=references
    )
    assert report.splitlines()[-1] == "All documentation of steady is up to date."
    assert not any(" is a document of " in line for line in report.splitlines())


def test_two_documents_of_the_reports_rows_are_named_in_the_plural() -> None:
    references = [
        *REFERENCES,
        _reference("docs/guide.md", "ok", declared_by="steady"),
    ]
    pairs = [STEADY_PAIR, {**STEADY_PAIR, "doc_path": "guide.md"}]
    report = _build_sync_report(
        pairs, population=CheckPopulation(ref_id="steady"), references=references
    )
    assert (
        "2 of the 4 are documents of steady: `docs/guide.md` (ok), "
        "`docs/steady.md` (surface_drift)."
    ) in report.splitlines()


def test_the_whole_project_report_is_the_one_printed_before_this_bead(project: Path) -> None:
    result = _cli(project, "sync-check", "--report")
    assert result.exit_code == 0, result.output
    assert _before_instrument(str(result.stdout)) == WHOLE_PROJECT_REPORT + "\n"


def test_porcelain_names_the_reference_rows_as_before(project: Path) -> None:
    result = _cli(project, "sync-check", "--porcelain")
    assert result.exit_code == 0, result.output
    assert str(result.stdout) == PORCELAIN


def test_the_plain_narrowed_run_prints_its_rows_as_before(project: Path) -> None:
    result = _cli(project, "sync-check", "--ref", "steady")
    assert result.exit_code == 0, result.output
    assert str(result.stdout).splitlines()[:4] == PLAIN_ROWS


def test_json_reference_rows_carry_the_keys_they_carried(project: Path) -> None:
    result = _cli(project, "sync-check", "--json")
    assert result.exit_code == 0, result.output
    references = json.loads(str(result.stdout))["references"]
    assert [list(r) for r in references] == [JSON_REFERENCE_KEYS] * 3
