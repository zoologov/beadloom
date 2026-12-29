"""Steps for `application/doctor/a_version_manifest_beadloom_cannot_read_is_not_verified.feature`.

BDL-083 S4, BDL-UX #479, ``beadloom-k33s``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a copy of the monorepo fixture with a root
``package.json`` that declares a version and does not parse as written, or parses and declares
none, and a CLAUDE.md whose ``**Current version:**`` claim or ``project-info`` region the
scenario names.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The fixture's frontend is TypeScript, read by the grammar of the `languages` extra.
pytest.importorskip("tree_sitter_typescript")

scenarios(
    "../../../application/doctor/a_version_manifest_beadloom_cannot_read_is_not_verified.feature"
)

#: A project-info region as an earlier refresh left it, holding a version line.
_REGION = (
    "<!-- beadloom:auto-start project-info -->\n"
    "- **Current version:** 1.0.0\n"
    "<!-- beadloom:auto-end -->\n"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


def _project(world: dict[str, Any], package_json: str, claude_md: str) -> Path:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / "package.json").write_text(package_json, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{claude_md}", encoding="utf-8")
    world["root"] = root
    return root


def _indexed(world: dict[str, Any], package_json: str, version: str) -> None:
    root = _project(world, package_json, f"- **Current version:** {version}\n")
    assert _cli(root, "reindex", "--full").exit_code == 0


@given(
    parsers.parse(
        "the monorepo fixture whose root package.json declares version {version} under the "
        'comment line "{comment}", with CLAUDE.md claiming version {claim}, indexed'
    )
)
def _commented(world: dict[str, Any], version: str, comment: str, claim: str) -> None:
    _indexed(
        world, f'{{\n  {comment}\n  "name": "metrics-web",\n  "version": "{version}"\n}}\n', claim
    )


@given(
    parsers.parse(
        "the monorepo fixture whose root package.json parses and declares no version, with "
        "CLAUDE.md claiming version {claim}, indexed"
    )
)
def _no_version(world: dict[str, Any], claim: str) -> None:
    _indexed(world, '{\n  "name": "metrics-web"\n}\n', claim)


@given(
    parsers.parse(
        "the monorepo fixture whose root package.json holds a comment ahead of a Cargo.toml "
        "declaring version {version}, with a project-info region in CLAUDE.md"
    )
)
def _ahead_of_cargo(world: dict[str, Any], version: str) -> None:
    root = _project(world, '{\n  // the web client\n  "version": "1.0.0"\n}\n', _REGION)
    (root / "Cargo.toml").write_text(
        f'[package]\nname = "metrics-core"\nversion = "{version}"\n', encoding="utf-8"
    )


@when("beadloom doctor runs over the version claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("the CLAUDE.md regions are refreshed")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the version row reads "{row}"'))
def _version_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "claims version" in line or "Version claim" in line or "Version drift" in line
    ]
    assert rows == [row], world["result"].output


@then("the closing line counts no warning and 1 info for the version claim")
def _one_info(world: dict[str, Any]) -> None:
    assert ": 0 error(s), 0 warning(s), 1 info;" in world["result"].output, world["result"].output


@then("the project-info region holds no current version line")
def _no_version_line(world: dict[str, Any]) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    assert "Current version" not in text, text
