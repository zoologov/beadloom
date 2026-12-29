"""Steps for the feature a Cargo version inherited from the workspace is followed.

The feature file is
`application/doctor/a_cargo_version_inherited_from_the_workspace_is_followed.feature`.

BDL-083 S4, BDL-UX #496, ``beadloom-ihbb``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a project holding a ``Cargo.toml`` whose
``[package]`` declares ``version.workspace = true``, the ``[workspace.package]`` table the
scenario names in the same file or in a ``Cargo.toml`` one directory above the project root,
and a CLAUDE.md whose ``**Current version:**`` claim or ``project-info`` region the scenario
names.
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
    "../../../application/doctor/a_cargo_version_inherited_from_the_workspace_is_followed.feature"
)

#: A ``[package]`` that inherits its version from the workspace.
_PACKAGE = '[package]\nname = "app"\nversion.workspace = true\n'

#: A project-info region as an earlier refresh left it, holding a version line.
_REGION = (
    "<!-- beadloom:auto-start project-info -->\n"
    "- **Current version:** 1.0.0\n"
    "<!-- beadloom:auto-end -->\n"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _workspace(members: str, version: str) -> str:
    return f"[workspace]\nmembers = [{members}]\n\n[workspace.package]\nversion = {version}\n\n"


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"base": tmp_path, "root": tmp_path / "app"}


def _project(world: dict[str, Any], files: dict[str, str], claude_md: str) -> Path:
    base: Path = world["base"]
    for name, data in files.items():
        path = base / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    root: Path = world["root"]
    (root / ".claude").mkdir(parents=True)
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{claude_md}", encoding="utf-8")
    return root


def _indexed(world: dict[str, Any], files: dict[str, str], claim: str) -> None:
    root = _project(world, files, f"- **Current version:** {claim}\n")
    result = _cli(root, "reindex", "--full")
    assert result.exit_code == 0, result.output


@given(
    parsers.parse(
        "a project whose Cargo.toml inherits its package version from a workspace package "
        'table declaring "{version}" in the same file, with CLAUDE.md claiming version '
        "{claim}, indexed"
    )
)
def _same_file(world: dict[str, Any], version: str, claim: str) -> None:
    cargo = _workspace('"."', f'"{version}"') + _PACKAGE
    _indexed(world, {"app/Cargo.toml": cargo}, claim)


@given(
    parsers.parse(
        "a project whose Cargo.toml inherits its package version and holds no workspace "
        "package table, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _absent(world: dict[str, Any], claim: str) -> None:
    _indexed(world, {"app/Cargo.toml": _PACKAGE}, claim)


@given(
    parsers.parse(
        'a project root below a workspace root whose Cargo.toml declares "{version}" in its '
        "workspace package table, the project's Cargo.toml inheriting its package version, "
        "with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _above(world: dict[str, Any], version: str, claim: str) -> None:
    workspace = _workspace('"app"', f'"{version}"')
    _indexed(world, {"Cargo.toml": workspace, "app/Cargo.toml": _PACKAGE}, claim)


@given(
    parsers.parse(
        "a project whose Cargo.toml inherits its package version from a workspace package "
        "table declaring the number {number}, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _not_a_string(world: dict[str, Any], number: str, claim: str) -> None:
    _indexed(world, {"app/Cargo.toml": _workspace('"."', number) + _PACKAGE}, claim)


@given(
    parsers.parse(
        "a project whose Cargo.toml inherits its package version from a workspace package "
        'table declaring "{version}" in the same file, with a project-info region in CLAUDE.md'
    )
)
def _region(world: dict[str, Any], version: str) -> None:
    cargo = _workspace('"."', f'"{version}"') + _PACKAGE
    _project(world, {"app/Cargo.toml": cargo}, _REGION)


@when("beadloom doctor runs over the inherited version claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed over the inherited version")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the inherited version row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


@then("the closing line counts no warning and 1 info for the inherited version claim")
def _one_info(world: dict[str, Any]) -> None:
    assert ": 0 error(s), 0 warning(s), 1 info;" in world["result"].output, world["result"].output


@then(parsers.parse('the project-info region holds the current version line "{line}"'))
def _version_line(world: dict[str, Any], line: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    lines = [entry for entry in text.splitlines() if "Current version" in entry]
    assert lines == [line], text
