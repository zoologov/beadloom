"""Steps for `onboarding/agent-prime/an_indented_table_header_in_a_manifest_is_read.feature`.

BDL-083 S4, BDL-UX #480, ``beadloom-jdin``. ``reindex --full``, ``doctor`` and
``setup-rules --refresh`` run through the CLI over a copy of the monorepo fixture with a root
manifest whose table header is written after indentation, a ``flow.yml`` declaring the
scenario's stack, and a CLAUDE.md whose project-info region holds a ``**Stack:**`` and a
``**Tests:**`` claim.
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

scenarios("../../../onboarding/agent-prime/an_indented_table_header_in_a_manifest_is_read.feature")

#: What each manifest holds above the indented header, so the header is not the first line.
_PREAMBLE = {
    "Cargo.toml": '[package]\nname = "metrics-desk"\nversion = "0.4.0"\n\n',
    "pyproject.toml": '[project]\nname = "metrics-desk"\nversion = "1.2.3"\n\n',
}


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


def _project(world: dict[str, Any], manifest: str, text: str, stack: str, tests: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / manifest).write_text(text, encoding="utf-8")
    (root / ".beadloom" / "flow.yml").write_text(
        f"tools:\n- claude\narchitecture:\n- ddd\nstack:\n- {stack}\n", encoding="utf-8"
    )
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        "# Instructions\n\n<!-- beadloom:auto-start project-info -->\n"
        f"- **Stack:** {stack}\n- **Tests:** {tests}\n<!-- beadloom:auto-end -->\n",
        encoding="utf-8",
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


def _body(manifest: str, name: str) -> str:
    """One dependency, in the indented table, as each manifest declares it."""
    if manifest == "Cargo.toml":
        return f'  {name} = "1"\n'
    return f'  test = ["{name}"]\n'


@given(
    parsers.parse(
        'the monorepo fixture with a "{manifest}" whose only dependency "{name}" sits under '
        'the header "{header}", the stack "{stack}" and CLAUDE.md claiming "{tests}", indexed'
    )
)
def _one_dependency(
    world: dict[str, Any], manifest: str, name: str, header: str, stack: str, tests: str
) -> None:
    text = f"{_PREAMBLE[manifest]}{header}\n{_body(manifest, name)}"
    _project(world, manifest, text, stack, tests)


@given(
    parsers.parse(
        'the monorepo fixture with a "{manifest}" whose table "{header}" declares "{first}" and '
        '"{second}" at version "{version}", the stack "{stack}" and CLAUDE.md claiming '
        '"{tests}", indexed'
    )
)
def _project_table(
    world: dict[str, Any],
    manifest: str,
    first: str,
    second: str,
    version: str,
    header: str,
    stack: str,
    tests: str,
) -> None:
    indent = header[: len(header) - len(header.lstrip())]
    text = (
        f'{header}\n{indent}name = "metrics-desk"\n{indent}version = "{version}"\n'
        f'{indent}dependencies = ["{first}", "{second}"]\n'
    )
    _project(world, manifest, text, stack, tests)


@when("beadloom doctor runs over the indented manifest")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@when("beadloom setup-rules refreshes CLAUDE.md over the indented manifest")
def _refresh(world: dict[str, Any]) -> None:
    from beadloom.onboarding.composed_core import refresh_core_regions
    refresh_core_regions(world["root"])


@then(parsers.parse('the indented manifest\'s test framework row reads "{row}"'))
def _test_framework_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]
    assert rows == [row], world["result"].output


@then(parsers.parse('the project-info region holds "{stack_line}" and "{version_line}"'))
def _project_info(world: dict[str, Any], stack_line: str, version_line: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    assert stack_line in lines, text
    assert version_line in lines, text
