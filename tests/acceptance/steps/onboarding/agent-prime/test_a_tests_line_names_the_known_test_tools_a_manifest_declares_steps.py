"""Steps for the agent-prime feature: a tests line names the known test tools a manifest declares.

The feature is
`onboarding/agent-prime/a_tests_line_names_the_known_test_tools_a_manifest_declares.feature`.

BDL-083 S4, BDL-UX #506, ``beadloom-7dsh``. ``reindex --full``, ``setup-rules --refresh`` and
``doctor`` run through the CLI over a copy of the monorepo fixture with one root manifest, a
``flow.yml`` declaring the ``typescript`` stack, and a CLAUDE.md holding an empty project-info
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
    "../../../onboarding/agent-prime/"
    "a_tests_line_names_the_known_test_tools_a_manifest_declares.feature"
)

_FLOW = "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- typescript\n"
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


def _project(world: dict[str, Any], manifest: str, text: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / manifest).write_text(text, encoding="utf-8")
    (root / ".beadloom" / "flow.yml").write_text(_FLOW, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n{_REGION_START}{_REGION_END}\n", encoding="utf-8"
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@given(
    parsers.parse(
        'the monorepo fixture whose root package.json declares "{runtime}" and the dev '
        'dependency "{dev}", indexed'
    )
)
def _package_json(world: dict[str, Any], runtime: str, dev: str) -> None:
    text = (
        f'{{"name": "web", "dependencies": {{"{runtime}": "^4"}}, '
        f'"devDependencies": {{"{dev}": "^29"}}}}\n'
    )
    _project(world, "package.json", text)


@given(
    parsers.parse(
        'the monorepo fixture whose root go.mod requires "{first}" and "{second}", indexed'
    )
)
def _go_mod(world: dict[str, Any], first: str, second: str) -> None:
    text = (
        f"module example.com/app\n\ngo 1.22\n\nrequire (\n\t{first} v1.8.0\n\t{second} v1.9.0\n)\n"
    )
    _project(world, "go.mod", text)


@when("beadloom setup-rules refreshes the known test tools and doctor runs")
def _refresh_and_doctor(world: dict[str, Any]) -> None:
    refresh = _cli(world["root"], "setup-rules", "--refresh")
    assert refresh.exit_code == 0, refresh.output
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@then(parsers.parse('the refreshed project-info region reads "{lines}"'))
def _region(world: dict[str, Any], lines: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    start = text.index(_REGION_START) + len(_REGION_START)
    region = text[start : text.index(_REGION_END, start)]
    assert region == "".join(f"{line}\n" for line in lines.split(_LINE_SEPARATOR)), text


def _rows(world: dict[str, Any]) -> list[str]:
    return [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]


@then(parsers.parse('doctor\'s row over the refreshed tests line reads "{row}"'))
def _row(world: dict[str, Any], row: str) -> None:
    assert _rows(world) == [row], world["result"].output


@then("doctor has no row over the refreshed tests line")
def _no_row(world: dict[str, Any]) -> None:
    assert _rows(world) == [], world["result"].output
