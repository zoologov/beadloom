"""``sync-update <ref>`` prints the reference documents of the ref's own rows and judges them.

BDL-083 S4, BDL-UX #447, ``beadloom-m0eg``. A ref's own declared document that carries a
``watches`` line is a reference document too (#445). ``sync-update steady`` printed
``All docs for steady are up to date.`` while that document had drifted, and no mode of
``sync-update <ref>`` printed its row. These tests hold what the scenarios do not reach: the
whole output of every single-ref mode over the drifted document, ``--yes`` and ``--pair``
included, the output a ref without such a document prints byte for byte, and the surfaces the
bead leaves as they were — ``--all --yes`` and ``sync-update <document>``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.application.reindex import incremental_reindex
from beadloom.services.cli import main
from tests.support import every_verdict_project, reference_document_project

if TYPE_CHECKING:
    from pathlib import Path

REF = every_verdict_project.OK

#: The ok node's pair row, as ``sync-check`` prints it.
PAIR_ROW = "  [ok] steady: steady.md <-> src/steady/steady.py"

#: The ok node's own document, drifted from the graph it watches.
DRIFTED_ROW = (
    "  [warn] docs/steady.md (surface drift: watches=graph; run "
    "`beadloom sync-update docs/steady.md`)"
)

#: The same document once it is baselined.
OK_ROW = "  [ok] docs/steady.md (watches=graph)"

#: The interactive sentence over the ok node.
UP_TO_DATE = f"All docs for {REF} are up to date."

#: What ``--yes`` says over a ref none of whose pairs needs attesting.
NOTHING_TO_ATTEST = (
    f"Nothing to attest for {REF}: no pair of its 1 pair(s) is stale or unverified."
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)], input="")


def _body(result: Any) -> list[str]:
    """Every line the run printed but its closing line, which names the instrument."""
    assert result.exit_code == 0, result.output
    lines = str(result.stdout).splitlines()
    assert lines[-1].startswith(("Sync update of ", "Sync check of ")), result.stdout
    return lines[:-1]


@pytest.fixture()
def drifted(tmp_path: Path) -> Path:
    """The project whose ok node's own document watches the graph, after the graph moved."""
    return reference_document_project.build(tmp_path / "proj", declared_reference=True)


@pytest.fixture()
def undeclared(tmp_path: Path) -> Path:
    """The project whose only drifted reference document is one no node declares."""
    return reference_document_project.build(tmp_path / "proj")


def test_the_interactive_run_prints_the_drifted_row_and_withholds_the_sentence(
    drifted: Path,
) -> None:
    assert _body(_cli(drifted, "sync-update", REF)) == [PAIR_ROW, DRIFTED_ROW]


def test_the_check_run_prints_the_drifted_row(drifted: Path) -> None:
    assert _body(_cli(drifted, "sync-update", REF, "--check")) == [PAIR_ROW, DRIFTED_ROW]


def test_the_yes_run_prints_the_drifted_row_and_nothing_else_moves(drifted: Path) -> None:
    body = _body(_cli(drifted, "sync-update", REF, "--yes"))
    assert body == [PAIR_ROW, DRIFTED_ROW, NOTHING_TO_ATTEST]


def test_a_yes_run_naming_the_pair_prints_the_drifted_row(drifted: Path) -> None:
    body = _body(_cli(drifted, "sync-update", REF, "--yes", "--pair", "steady.md"))
    assert body[:2] == [PAIR_ROW, DRIFTED_ROW]


def test_an_attesting_run_does_not_re_baseline_the_ref_s_reference_document(
    drifted: Path,
) -> None:
    """``sync-update <ref>`` prints the row; ``sync-update <document>`` is what clears it."""
    _cli(drifted, "sync-update", REF, "--yes", "--all-pairs")
    assert _body(_cli(drifted, "sync-update", REF, "--check")) == [PAIR_ROW, DRIFTED_ROW]


def test_the_interactive_run_says_up_to_date_once_the_document_is_baselined(
    drifted: Path,
) -> None:
    assert (
        _cli(drifted, "sync-update", reference_document_project.DECLARED, "--yes").exit_code == 0
    )
    assert _body(_cli(drifted, "sync-update", REF)) == [PAIR_ROW, OK_ROW, UP_TO_DATE]


@pytest.mark.parametrize(
    ("arguments", "body"),
    [
        ((), [PAIR_ROW, UP_TO_DATE]),
        (("--check",), [PAIR_ROW]),
        (("--yes",), [PAIR_ROW, NOTHING_TO_ATTEST]),
    ],
    ids=["interactive", "check", "yes"],
)
def test_a_ref_without_a_reference_document_prints_what_it_printed(
    undeclared: Path, arguments: tuple[str, ...], body: list[str]
) -> None:
    """The project's drifted document is no row of the ref: the output measured at 2f99ca11."""
    assert _body(_cli(undeclared, "sync-update", REF, *arguments)) == body


def test_all_yes_prints_each_drifted_reference_document_once(drifted: Path) -> None:
    """``--all --yes`` reaches no ref here, so it prints the project's rows as it did."""
    lines = str(_cli(drifted, "sync-update", "--all", "--yes").stdout).splitlines()
    assert lines[:4] == [
        "  [warn] docs/overview.md (surface drift: watches=graph; run "
        "`beadloom sync-update docs/overview.md`)",
        DRIFTED_ROW,
        "Every row reads ok: no ref holds a pair to attest or to name.",
        "Re-baselined 2 reference doc(s).",
    ]


#: The sentence an attesting run closes its re-check with when every row it judges reads ok.
RE_CHECKED_OK = f"Re-checked after attesting: every row of {REF} reads ok."

#: The editor the interactive mode opens: it changes nothing and exits 0.
EDITOR = {"EDITOR": "true", "VISUAL": "true"}


def _stale(root: Path) -> Path:
    """The ok node's code gains a symbol after its baseline, so its one pair reads stale."""
    code = root / every_verdict_project.code_path(REF)
    code.write_text(code.read_text(encoding="utf-8") + "\n\ndef added() -> int:\n    return 1\n")
    incremental_reindex(root)
    return root


@pytest.mark.parametrize(
    ("arguments", "answers"),
    [(("--yes",), ""), ((), "y\n")],
    ids=["yes", "interactive"],
)
def test_the_re_check_does_not_say_every_row_reads_ok_beside_the_drifted_row(
    drifted: Path, arguments: tuple[str, ...], answers: str
) -> None:
    """Attesting the stale pair leaves the ref's own document drifted, and its row says so."""
    _stale(drifted)
    result = CliRunner().invoke(
        main,
        ["sync-update", REF, *arguments, "--project", str(drifted)],
        input=answers,
        env=EDITOR,
    )
    lines = _body(result)
    assert DRIFTED_ROW in lines
    attested = f"attested: steady.md <-> {every_verdict_project.code_path(REF)}"
    assert attested in [line.strip() for line in lines]
    assert RE_CHECKED_OK not in lines


def test_the_re_check_says_every_row_reads_ok_once_the_document_is_baselined(
    drifted: Path,
) -> None:
    assert (
        _cli(drifted, "sync-update", reference_document_project.DECLARED, "--yes").exit_code == 0
    )
    lines = _body(_cli(_stale(drifted), "sync-update", REF, "--yes"))
    assert OK_ROW in lines
    assert lines[-1] == RE_CHECKED_OK
