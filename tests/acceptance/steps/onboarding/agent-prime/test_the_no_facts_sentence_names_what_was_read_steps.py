"""Steps for `onboarding/agent-prime/the_no_facts_sentence_names_what_was_read.feature`.

BDL-083 S4, BDL-UX #487, ``beadloom-y06r``. ``setup-rules --refresh`` runs through the CLI over
a project holding the scenario's manifest and ``flow.yml`` (or neither) and a CLAUDE.md with an
empty project-info region, so the region after the refresh is the one the renderer wrote.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../onboarding/agent-prime/the_no_facts_sentence_names_what_was_read.feature")

_REGION_START = "<!-- beadloom:auto-start project-info -->\n"
_REGION_END = "<!-- beadloom:auto-end -->"

#: Each manifest a scenario names, as its files.
_MANIFESTS: dict[str, dict[str, str]] = {
    "a pyproject.toml declaring only click": {
        "pyproject.toml": '[project]\nname = "app"\ndependencies = ["click"]\n'
    },
    "a package.json with a comment": {
        "package.json": '{\n  // the web client\n  "name": "app",\n  "version": "1.0.0"\n}\n'
    },
    "a pyproject.toml declaring a dynamic version under a hatch path": {
        "pyproject.toml": (
            '[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n\n'
            '[project]\nname = "app"\ndynamic = ["version"]\ndependencies = ["click"]\n\n'
            '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
        )
    },
    "no manifest": {},
}

#: Each ``flow.yml`` a scenario names, as its text; ``None`` writes no file.
_FLOWS: dict[str, str | None] = {
    "no flow.yml": None,
    "a flow.yml declaring python": "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\n",
    "a flow.yml listing a stack and no tool": "architecture:\n- ddd\nstack:\n- python\n",
}


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path}


@given(parsers.parse('a project holding "{manifest}" and "{flow}"'))
def _project(world: dict[str, Any], manifest: str, flow: str) -> None:
    root = world["root"]
    for name, body in _MANIFESTS[manifest].items():
        (root / name).write_text(body, encoding="utf-8")
    (root / ".beadloom").mkdir()
    text = _FLOWS[flow]
    if text is not None:
        (root / ".beadloom" / "flow.yml").write_text(text, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n{_REGION_START}{_REGION_END}\n", encoding="utf-8"
    )


@when("beadloom setup-rules refreshes the project-info region")
def _refresh(world: dict[str, Any]) -> None:
    result = CliRunner().invoke(
        main, ["setup-rules", "--refresh", "--project", str(world["root"])]
    )
    assert result.exit_code == 0, result.output
    assert "project-info" in result.output, result.output


@then(parsers.parse('the project-info region is "{expected}"'))
def _region_is(world: dict[str, Any], expected: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    start = text.index(_REGION_START) + len(_REGION_START)
    assert text[start : text.index(_REGION_END, start)] == f"{expected}\n", text
