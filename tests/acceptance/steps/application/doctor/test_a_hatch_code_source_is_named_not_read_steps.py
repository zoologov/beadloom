"""Steps for the feature a hatch code source is named, not read.

The feature file is `application/doctor/a_hatch_code_source_is_named_not_read.feature`.

BDL-083 S4, BDL-UX #502, ``beadloom-58j7``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a project holding a ``pyproject.toml`` with
``dynamic = ["version"]`` and a ``[tool.hatch.version]`` with ``source = "code"`` and a
``path``, the module it names, and a CLAUDE.md whose ``**Current version:**`` claim or
``project-info`` region the scenario names.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/doctor/a_hatch_code_source_is_named_not_read.feature")

_PYPROJECT = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\nsource = "code"\npath = "src/app/__init__.py"\n'
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "app"}


def _project(world: dict[str, Any], first: str, second: str, claude_md: str) -> Path:
    root: Path = world["root"]
    module = f'__version__ = "{first}"\n__version__ = "{second}"\n'
    for name, data in {"pyproject.toml": _PYPROJECT, "src/app/__init__.py": module}.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{claude_md}", encoding="utf-8")
    return root


@given(
    parsers.parse(
        "a project whose hatch code source module assigns the dunder version {first} and then "
        "{second}, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _indexed(world: dict[str, Any], first: str, second: str, claim: str) -> None:
    root = _project(world, first, second, f"- **Current version:** {claim}\n")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


@given(
    parsers.parse(
        "a project whose hatch code source module assigns the dunder version {first} and then "
        "{second}, with a project-info region claiming version {claim}"
    )
)
def _region(world: dict[str, Any], first: str, second: str, claim: str) -> None:
    region = (
        "<!-- beadloom:auto-start project-info -->\n"
        f"- **Current version:** {claim}\n"
        "<!-- beadloom:auto-end -->\n"
    )
    _project(world, first, second, region)


@when("beadloom doctor runs over the hatch code source claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed over the hatch code source")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the hatch code source version row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


@then("the hatch code source project-info region holds no version line")
def _no_version_line(world: dict[str, Any]) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    assert [entry for entry in text.splitlines() if "Current version" in entry] == [], text
