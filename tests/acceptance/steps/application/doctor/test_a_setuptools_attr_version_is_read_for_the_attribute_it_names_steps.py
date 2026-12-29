"""Steps for the feature a setuptools attr version is read for the attribute it names.

The feature file is
`application/doctor/a_setuptools_attr_version_is_read_for_the_attribute_it_names.feature`.

BDL-083 S4, BDL-UX #497, ``beadloom-acev``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a project holding a ``pyproject.toml`` with
``dynamic = ["version"]`` and a ``[tool.setuptools.dynamic]`` ``attr``, the module that ``attr``
resolves to, and a CLAUDE.md whose ``**Current version:**`` claim or ``project-info`` region the
scenario names.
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
    "../../../application/doctor/a_setuptools_attr_version_is_read_for_the_attribute_it_names.feature"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _module_path(attr: str) -> str:
    return "src/" + "/".join(attr.split(".")[:-1]) + "/__init__.py"


def _pyproject(attr: str) -> str:
    return (
        '[project]\nname = "app"\ndynamic = ["version"]\n\n'
        f'[tool.setuptools.dynamic]\nversion = {{ attr = "{attr}" }}\n'
    )


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"root": tmp_path / "app"}


def _project(world: dict[str, Any], attr: str, module: str, claude_md: str) -> Path:
    root: Path = world["root"]
    files = {"pyproject.toml": _pyproject(attr), _module_path(attr): module}
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{claude_md}", encoding="utf-8")
    return root


def _indexed(world: dict[str, Any], attr: str, module: str, claim: str) -> None:
    root = _project(world, attr, module, f"- **Current version:** {claim}\n")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


@given(
    parsers.parse(
        'a project whose setuptools attr names "{attr}" in a module holding the dunder version '
        "{dunder} and VERSION {named}, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _both_names(world: dict[str, Any], attr: str, dunder: str, named: str, claim: str) -> None:
    module = f'__version__ = "{dunder}"\nVERSION = "{named}"\n'
    _indexed(world, attr, module, claim)


@given(
    parsers.parse(
        'a project whose setuptools attr names "{attr}" in a module holding only the dunder '
        "version {dunder}, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _only_dunder(world: dict[str, Any], attr: str, dunder: str, claim: str) -> None:
    _indexed(world, attr, f'__version__ = "{dunder}"\n', claim)


@given(
    parsers.parse(
        'a project whose setuptools attr names "{attr}" in a module holding the dunder version '
        "{dunder} and VERSION {named}, with a project-info region claiming version {claim}"
    )
)
def _region(world: dict[str, Any], attr: str, dunder: str, named: str, claim: str) -> None:
    region = (
        "<!-- beadloom:auto-start project-info -->\n"
        f"- **Current version:** {claim}\n"
        "<!-- beadloom:auto-end -->\n"
    )
    _project(world, attr, f'__version__ = "{dunder}"\nVERSION = "{named}"\n', region)


@when("beadloom doctor runs over the setuptools attr claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed over the setuptools attr version")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the setuptools attr version row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


@then(parsers.parse('the project-info region holds the line "{line}"'))
def _region_line(world: dict[str, Any], line: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    lines = [entry for entry in text.splitlines() if "Current version" in entry]
    assert lines == [line], text
