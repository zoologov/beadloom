"""Steps for `onboarding/agent-prime/a_tool_line_names_only_what_the_manifest_declares.feature`.

BDL-083 S4, BDL-UX #476, ``beadloom-cjwe``. ``reindex --full``, ``setup-rules --refresh`` and
``doctor`` run through the CLI over a copy of the monorepo fixture with one root manifest, a
``flow.yml`` declaring the scenario's stack, and a CLAUDE.md holding an empty project-info
region, so every line the region holds after the refresh is one the renderer wrote.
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
    "../../../onboarding/agent-prime/a_tool_line_names_only_what_the_manifest_declares.feature"
)

_REGION_START = "<!-- beadloom:auto-start project-info -->\n"
_REGION_END = "<!-- beadloom:auto-end -->"

#: How a step quotes a region of several lines on one line.
_LINE_SEPARATOR = " / "


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


def _project(world: dict[str, Any], manifest: str, text: str, stack: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / manifest).write_text(text, encoding="utf-8")
    (root / ".beadloom" / "flow.yml").write_text(
        f"tools:\n- claude\narchitecture:\n- ddd\nstack:\n- {stack}\n", encoding="utf-8"
    )
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n{_REGION_START}{_REGION_END}\n", encoding="utf-8"
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@given(
    parsers.parse(
        'the monorepo fixture with a go.mod that requires "{required}" and excludes '
        '"{excluded}", the stack "{stack}", indexed'
    )
)
def _go_mod(world: dict[str, Any], required: str, excluded: str, stack: str) -> None:
    text = (
        "module example.com/app\n\ngo 1.22\n\n"
        f"require example.com/{required} v1.0.0\n\n"
        f"exclude (\n\texample.com/{excluded} v1.0.0\n)\n"
    )
    _project(world, "go.mod", text, stack)


@given(
    parsers.parse(
        'the monorepo fixture with a pyproject.toml declaring "{declared}" and naming '
        '"{named}" in a comment, the stack "{stack}", indexed'
    )
)
def _pyproject_comment(world: dict[str, Any], declared: str, named: str, stack: str) -> None:
    text = (
        '[project]\nname = "metrics-desk"\nversion = "1.2.3"\n'
        f"# run {named} before a release\n"
        f'dependencies = ["{declared}"]\n'
    )
    _project(world, "pyproject.toml", text, stack)


@given(
    parsers.parse(
        'the monorepo fixture with a pyproject.toml declaring "{declared}", the stack '
        '"{stack}", indexed'
    )
)
def _pyproject(world: dict[str, Any], declared: str, stack: str) -> None:
    text = f'[project]\nname = "metrics-desk"\nversion = "1.2.3"\ndependencies = ["{declared}"]\n'
    _project(world, "pyproject.toml", text, stack)


@when("beadloom setup-rules refreshes CLAUDE.md and doctor runs")
def _refresh_and_doctor(world: dict[str, Any]) -> None:
    refresh = _cli(world["root"], "setup-rules", "--refresh")
    assert refresh.exit_code == 0, refresh.output
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@then(parsers.parse('the project-info region reads "{lines}"'))
def _region(world: dict[str, Any], lines: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    start = text.index(_REGION_START) + len(_REGION_START)
    region = text[start : text.index(_REGION_END, start)]
    assert region == "".join(f"{line}\n" for line in lines.split(_LINE_SEPARATOR)), text


def _test_framework_rows(world: dict[str, Any]) -> list[str]:
    return [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]


@then("doctor has no test framework row")
def _no_test_framework_row(world: dict[str, Any]) -> None:
    assert _test_framework_rows(world) == [], world["result"].output


@then(parsers.parse('doctor\'s test framework row reads "{row}"'))
def _test_framework_row(world: dict[str, Any], row: str) -> None:
    assert _test_framework_rows(world) == [row], world["result"].output
