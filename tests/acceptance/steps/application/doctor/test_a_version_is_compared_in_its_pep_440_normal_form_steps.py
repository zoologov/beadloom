"""Steps for the feature a pyproject.toml version is compared in its PEP 440 normal form.

The feature file is
`application/doctor/a_version_is_compared_in_its_pep_440_normal_form.feature`.

BDL-083 S4, BDL-UX #503, ``beadloom-uhbd``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a project holding a ``pyproject.toml`` with a
static ``[project] version`` or a ``[tool.hatch.version]`` ``path`` and the module it names, and
a CLAUDE.md whose ``**Current version:**`` claim or ``project-info`` region the scenario names.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/doctor/a_version_is_compared_in_its_pep_440_normal_form.feature")

_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "app"}


def _project(world: dict[str, Any], files: dict[str, str], claude_md: str) -> Path:
    root: Path = world["root"]
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{claude_md}", encoding="utf-8")
    return root


def _indexed(world: dict[str, Any], files: dict[str, str], claim: str) -> None:
    root = _project(world, files, f"- **Current version:** {claim}\n")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


def _region(claim: str) -> str:
    return (
        "<!-- beadloom:auto-start project-info -->\n"
        f"- **Current version:** {claim}\n"
        "<!-- beadloom:auto-end -->\n"
    )


def _hatch(module: str) -> dict[str, str]:
    return {"pyproject.toml": _HATCH, "src/app/__init__.py": module}


@given(
    parsers.parse(
        'a project whose hatch path module holds the dunder version "{value}", with CLAUDE.md '
        "claiming the PEP 440 version {claim}, indexed"
    )
)
def _dunder(world: dict[str, Any], value: str, claim: str) -> None:
    _indexed(world, _hatch(f'__version__ = "{value}"\n'), claim)


@given(
    parsers.parse(
        'a project whose hatch path module holds a triple-quoted dunder version "{value}", with '
        "CLAUDE.md claiming the PEP 440 version {claim}, indexed"
    )
)
def _triple(world: dict[str, Any], value: str, claim: str) -> None:
    _indexed(world, _hatch(f'__version__ = """{value}"""\n'), claim)


@given(
    parsers.parse(
        'a project whose pyproject.toml declares the static version "{value}", with CLAUDE.md '
        "claiming the PEP 440 version {claim}, indexed"
    )
)
def _static(world: dict[str, Any], value: str, claim: str) -> None:
    pyproject = f'[project]\nname = "app"\nversion = "{value}"\n'
    _indexed(world, {"pyproject.toml": pyproject}, claim)


@given(
    parsers.parse(
        'a project whose hatch path module holds the dunder version "{value}", with a '
        "project-info region claiming the PEP 440 version {claim}"
    )
)
def _dunder_region(world: dict[str, Any], value: str, claim: str) -> None:
    _project(world, _hatch(f'__version__ = "{value}"\n'), _region(claim))


@given(
    parsers.parse(
        'a project whose hatch path module holds a triple-quoted dunder version "{value}", with a '
        "project-info region claiming the PEP 440 version {claim}"
    )
)
def _triple_region(world: dict[str, Any], value: str, claim: str) -> None:
    _project(world, _hatch(f'__version__ = """{value}"""\n'), _region(claim))


@when("beadloom doctor runs over the PEP 440 version claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed over the PEP 440 version")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the PEP 440 version row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


def _version_lines(world: dict[str, Any]) -> list[str]:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    return [entry for entry in text.splitlines() if "Current version" in entry]


@then(parsers.parse('the PEP 440 project-info region holds the line "{line}"'))
def _region_line(world: dict[str, Any], line: str) -> None:
    assert _version_lines(world) == [line]


@then("the PEP 440 project-info region holds no current version line")
def _no_region_line(world: dict[str, Any]) -> None:
    assert _version_lines(world) == []
