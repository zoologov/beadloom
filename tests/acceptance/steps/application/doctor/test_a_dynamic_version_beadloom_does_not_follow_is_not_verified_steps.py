"""Steps for the feature a dynamic version Beadloom does not follow is not verified.

The feature file is
`application/doctor/a_dynamic_version_beadloom_does_not_follow_is_not_verified.feature`.

BDL-083 S4, BDL-UX #495, ``beadloom-eeje``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a project holding a ``pyproject.toml`` with
a ``[tool.hatch.version] path`` and, where the scenario names one, ``dynamic = ["version"]``,
the module it names, a ``package.json`` and a CLAUDE.md whose ``**Current version:**`` claim
or ``project-info`` region the scenario names.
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
    "../../../application/doctor/a_dynamic_version_beadloom_does_not_follow_is_not_verified.feature"
)

#: A project-info region as an earlier refresh left it, holding a version line.
_REGION = (
    "<!-- beadloom:auto-start project-info -->\n"
    "- **Current version:** 1.0.0\n"
    "<!-- beadloom:auto-end -->\n"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


def _pyproject(path: str, *, dynamic: bool) -> str:
    declaration = 'dynamic = ["version"]\n' if dynamic else ""
    return f'[project]\nname = "app"\n{declaration}\n[tool.hatch.version]\npath = "{path}"\n'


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


@given(
    parsers.parse(
        "a project whose pyproject.toml declares a dynamic version through a hatch path to "
        '"{path}" that does not exist, with CLAUDE.md claiming version {claim}, indexed'
    )
)
def _path_absent(world: dict[str, Any], path: str, claim: str) -> None:
    _indexed(world, {"pyproject.toml": _pyproject(path, dynamic=True)}, claim)


@given(
    parsers.parse(
        "a project whose pyproject.toml declares a dynamic version through a hatch path to "
        '"{path}" holding "{line}", with CLAUDE.md claiming version {claim}, indexed'
    )
)
def _module_holding(world: dict[str, Any], path: str, line: str, claim: str) -> None:
    _indexed(world, {"pyproject.toml": _pyproject(path, dynamic=True), path: f"{line}\n"}, claim)


@given(
    parsers.parse(
        'a project whose pyproject.toml has a hatch path to "{path}" that does not exist and no '
        "dynamic declaration, with CLAUDE.md claiming version {claim}, indexed"
    )
)
def _no_dynamic(world: dict[str, Any], path: str, claim: str) -> None:
    _indexed(world, {"pyproject.toml": _pyproject(path, dynamic=False)}, claim)


@given(
    parsers.parse(
        "a project whose pyproject.toml declares a dynamic version through a hatch path to a "
        "missing file beside a package.json declaring version {version}, with a project-info "
        "region in CLAUDE.md"
    )
)
def _beside_package_json(world: dict[str, Any], version: str) -> None:
    files = {
        "pyproject.toml": _pyproject("src/app/__init__.py", dynamic=True),
        "package.json": f'{{\n  "name": "app-web",\n  "version": "{version}"\n}}\n',
    }
    _project(world, files, _REGION)


@when("beadloom doctor runs over the dynamic version claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed over the dynamic version")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the dynamic version row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


@then("the closing line counts no warning and 1 info for the dynamic version claim")
def _one_info(world: dict[str, Any]) -> None:
    assert ": 0 error(s), 0 warning(s), 1 info;" in world["result"].output, world["result"].output


@then("the project-info region holds no current version line over the dynamic version")
def _no_version_line(world: dict[str, Any]) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    assert "Current version" not in text, text
