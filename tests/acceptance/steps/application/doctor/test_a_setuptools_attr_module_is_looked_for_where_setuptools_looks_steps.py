"""Steps for the feature a setuptools attr module is looked for where setuptools looks for it.

The feature file is
`application/doctor/a_setuptools_attr_module_is_looked_for_where_setuptools_looks.feature`.

BDL-083 S4, BDL-UX #501, ``beadloom-ycv8``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a project holding a ``pyproject.toml`` with
``dynamic = ["version"]``, a ``[tool.setuptools.dynamic]`` ``attr`` and, where the scenario
names one, a ``[tool.setuptools]`` ``package-dir`` mapping; one file the scenario names holds
``VERSION``, and a CLAUDE.md holds the claim or the ``project-info`` region.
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
    "../../../application/doctor/a_setuptools_attr_module_is_looked_for_where_setuptools_looks.feature"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _pyproject(attr: str, setuptools_table: str = "") -> str:
    return (
        '[project]\nname = "app"\ndynamic = ["version"]\n\n'
        f"{setuptools_table}"
        f'[tool.setuptools.dynamic]\nversion = {{ attr = "{attr}" }}\n'
    )


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "app"}


def _project(world: dict[str, Any], pyproject: str, path: str, version: str, claude: str) -> None:
    root: Path = world["root"]
    files = {"pyproject.toml": pyproject, path: f'VERSION = "{version}"\n'}
    for name, data in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{claude}", encoding="utf-8")


def _indexed(world: dict[str, Any], pyproject: str, path: str, version: str, claim: str) -> None:
    _project(world, pyproject, path, version, f"- **Current version:** {claim}\n")
    result = _cli(world["root"], "reindex", "--full")
    assert result.exit_code == 0, result.output


@given(
    parsers.parse(
        'a project whose setuptools attr names "{attr}" and whose file "{path}" holds VERSION '
        "{version}, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _attr(world: dict[str, Any], attr: str, path: str, version: str, claim: str) -> None:
    _indexed(world, _pyproject(attr), path, version, claim)


@given(
    parsers.parse(
        'a project whose setuptools package-dir maps "{package}" to "{directory}" and whose '
        'setuptools attr names "{attr}" and whose file "{path}" holds VERSION {version}, with '
        "CLAUDE.md claiming version {claim}, indexed"
    )
)
def _mapped(
    world: dict[str, Any],
    package: str,
    directory: str,
    attr: str,
    path: str,
    version: str,
    claim: str,
) -> None:
    table = f'[tool.setuptools]\npackage-dir = {{"{package}" = "{directory}"}}\n\n'
    _indexed(world, _pyproject(attr, table), path, version, claim)


@given(
    parsers.parse(
        'a project whose setuptools attr names "{attr}" and whose file "{path}" holds VERSION '
        "{version}, with a project-info region claiming version {claim}"
    )
)
def _region(world: dict[str, Any], attr: str, path: str, version: str, claim: str) -> None:
    region = (
        "<!-- beadloom:auto-start project-info -->\n"
        f"- **Current version:** {claim}\n"
        "<!-- beadloom:auto-end -->\n"
    )
    _project(world, _pyproject(attr), path, version, region)


@when("beadloom doctor runs over the setuptools attr module")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed over the setuptools attr module")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the setuptools attr module row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


@then(parsers.parse('the project-info region holds the version line "{line}"'))
def _region_line(world: dict[str, Any], line: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    lines = [entry for entry in text.splitlines() if "Current version" in entry]
    assert lines == [line], text
