"""Steps for the feature a hatch path version is read by hatch's default pattern.

The feature file is
`application/doctor/a_hatch_path_version_is_read_by_hatchs_default_pattern.feature`.

BDL-083 S4, BDL-UX #500, ``beadloom-9uia``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a project holding a ``pyproject.toml`` with
``dynamic = ["version"]`` and a ``[tool.hatch.version]`` ``path``, the module it names, and a
CLAUDE.md whose ``**Current version:**`` claim or ``project-info`` region the scenario names.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../application/doctor/a_hatch_path_version_is_read_by_hatchs_default_pattern.feature"
)

_PYPROJECT = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "app"}


def _project(world: dict[str, Any], module: str, claude_md: str) -> Path:
    root: Path = world["root"]
    for name, data in {"pyproject.toml": _PYPROJECT, "src/app/__init__.py": module}.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{claude_md}", encoding="utf-8")
    return root


def _indexed(world: dict[str, Any], module: str, claim: str) -> None:
    root = _project(world, module, f"- **Current version:** {claim}\n")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


@given(
    parsers.parse(
        "a project whose hatch path module holds VERSION {named} and then the dunder version "
        "{dunder}, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _both_names(world: dict[str, Any], named: str, dunder: str, claim: str) -> None:
    _indexed(world, f'VERSION = "{named}"\n__version__ = "{dunder}"\n', claim)


@given(
    parsers.parse(
        'a project whose hatch path module holds the dunder version "{value}", with CLAUDE.md '
        "claiming version {claim}, indexed"
    )
)
def _dunder(world: dict[str, Any], value: str, claim: str) -> None:
    _indexed(world, f'__version__ = "{value}"\n', claim)


@given(
    parsers.parse(
        "a project whose hatch path module holds only an annotated dunder version {value}, with "
        "CLAUDE.md claiming version {claim}, indexed"
    )
)
def _annotated(world: dict[str, Any], value: str, claim: str) -> None:
    _indexed(world, f'__version__: str = "{value}"\n', claim)


@given(
    parsers.parse(
        "a project whose hatch path module holds VERSION {named} and then the dunder version "
        "{dunder}, with a project-info region claiming version {claim}"
    )
)
def _region(world: dict[str, Any], named: str, dunder: str, claim: str) -> None:
    region = (
        "<!-- beadloom:auto-start project-info -->\n"
        f"- **Current version:** {claim}\n"
        "<!-- beadloom:auto-end -->\n"
    )
    _project(world, f'VERSION = "{named}"\n__version__ = "{dunder}"\n', region)


@when("beadloom doctor runs over the hatch path claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed over the hatch path version")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the hatch path version row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


@then(parsers.parse('the hatch project-info region holds the line "{line}"'))
def _region_line(world: dict[str, Any], line: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    lines = [entry for entry in text.splitlines() if "Current version" in entry]
    assert lines == [line], text
