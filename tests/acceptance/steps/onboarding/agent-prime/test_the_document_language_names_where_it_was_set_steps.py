"""Steps for `onboarding/agent-prime/the_document_language_names_where_it_was_set.feature`.

BDL-083 S4, BDL-UX #489, ``beadloom-byad``. ``setup-rules --refresh`` runs through the CLI over
a project holding the scenario's ``flow.yml`` (or none) and a CLAUDE.md with an empty
doc-language region, so the sentence the region holds after the refresh is the one the
renderer wrote.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../onboarding/agent-prime/the_document_language_names_where_it_was_set.feature")

_REGION_START = "<!-- beadloom:auto-start doc-language -->\n"
_REGION_END = "<!-- beadloom:auto-end -->"

#: This repository's ``.beadloom/flow.yml`` as measured at ``fe90aed5``, its selection keys:
#: no ``language:`` key.
_MEASURED = (
    "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\nquality:\n- clean-code\n- tdd\n"
)

#: Each ``flow.yml`` a scenario names, as its text; ``None`` writes no file.
_FLOWS: dict[str, str | None] = {
    "this repository's, with no language key": _MEASURED,
    "absent": None,
    "setting language: en": _MEASURED + "language: en\n",
    "setting language: ru": _MEASURED + "language: ru\n",
    "setting language: ru beside an unknown stack": (
        "tools: [claude]\narchitecture: [ddd]\nstack: [cobol]\nlanguage: ru\n"
    ),
}


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path}


@given(
    parsers.parse(
        'a project whose flow.yml is "{flow}" and whose CLAUDE.md holds an empty '
        "doc-language region"
    )
)
def _project(world: dict[str, Any], flow: str) -> None:
    root = world["root"]
    (root / ".beadloom").mkdir()
    text = _FLOWS[flow]
    if text is not None:
        (root / ".beadloom" / "flow.yml").write_text(text, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n{_REGION_START}{_REGION_END}\n", encoding="utf-8"
    )


@when("beadloom setup-rules refreshes the document-language region")
def _refresh(world: dict[str, Any]) -> None:
    result = CliRunner().invoke(
        main, ["setup-rules", "--refresh", "--project", str(world["root"])]
    )
    assert result.exit_code == 0, result.output
    assert "doc-language" in result.output, result.output


@then(parsers.parse('the document-language region ends "{ending}"'))
def _region_ends(world: dict[str, Any], ending: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    start = text.index(_REGION_START) + len(_REGION_START)
    region = text[start : text.index(_REGION_END, start)]
    assert region == (
        "**Document language:** ALL documents (PRD, RFC, CONTEXT, PLAN, ACTIVE, BRIEF) MUST be "
        f"written in {ending}\n"
    ), text
