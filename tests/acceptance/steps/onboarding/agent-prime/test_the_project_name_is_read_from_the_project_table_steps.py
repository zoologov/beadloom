"""Steps for `onboarding/agent-prime/the_project_name_is_read_from_the_project_table.feature`.

BDL-083 S4, BDL-UX #482, ``beadloom-v3os``. ``setup-agentic-flow`` and ``init --bootstrap
--yes`` run through the CLI over a directory holding one root manifest and two Python modules,
so ``init`` has code to name a root for.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
import yaml
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.onboarding.project_name import PROJECT_HEADING_PREFIX
from beadloom.services.cli import main
from tests.support.previous_scaffold import previous_scaffold

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../onboarding/agent-prime/the_project_name_is_read_from_the_project_table.feature"
)

#: The folder the project sits in, so the directory's name is one no manifest declares.
_PROJECT_FOLDER = "the-folder"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


def _project(world: dict[str, Any], manifest: str, text: str) -> None:
    root = world["workdir"] / _PROJECT_FOLDER
    (root / "src" / "core").mkdir(parents=True)
    (root / "src" / "api").mkdir(parents=True)
    (root / "src" / "core" / "main.py").write_text("def run():\n    return 1\n", encoding="utf-8")
    (root / "src" / "api" / "app.py").write_text("from core.main import run\n", encoding="utf-8")
    (root / manifest).write_text(text, encoding="utf-8")
    world["root"] = root


@given(
    parsers.parse(
        'a project whose "{manifest}" declares the name "{other}" in "{other_table}" before '
        'the name "{name}" in "{table}"'
    )
)
def _other_table_first(
    world: dict[str, Any], manifest: str, other: str, other_table: str, name: str, table: str
) -> None:
    text = f'{other_table}\nname = "{other}"\n\n{table}\nname = "{name}"\n'
    _project(world, manifest, text)


@given(
    parsers.parse(
        'a project whose "{manifest}" declares the name "{other}" in "{other_table}" after a '
        '"{table}" that declares none'
    )
)
def _project_table_without_a_name(
    world: dict[str, Any], manifest: str, other: str, other_table: str, table: str
) -> None:
    text = f'{table}\nversion = "1.0.0"\n\n{other_table}\nname = "{other}"\n'
    _project(world, manifest, text)


@when("beadloom setup-agentic-flow composes CLAUDE.md for the first time")
def _compose(world: dict[str, Any]) -> None:
    assert not (world["root"] / ".claude" / "CLAUDE.md").exists()
    result = CliRunner().invoke(previous_scaffold,["--project",str(world["root"])])
    assert result.exit_code == 0, result.output


@when("beadloom init bootstraps the project")
def _init(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "init", "--bootstrap", "--yes")
    assert result.exit_code == 0, result.output


@then(parsers.parse('the CLAUDE.md project heading reads "{heading}"'))
def _heading(world: dict[str, Any], heading: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    headings = [line for line in text.splitlines() if line.startswith(PROJECT_HEADING_PREFIX)]
    assert headings == [heading], headings


def _root_summaries(root: Path) -> list[str]:
    services = root / ".beadloom" / "_graph" / "services.yml"
    data = yaml.safe_load(services.read_text(encoding="utf-8"))
    return [
        str(node["summary"])
        for node in data["nodes"]
        if node.get("kind") == "service" and node.get("source") == ""
    ]


@then(parsers.parse('the root service init wrote is summarised "{summary}"'))
def _root_summary(world: dict[str, Any], summary: str) -> None:
    assert _root_summaries(world["root"]) == [summary]


@then("the root service init wrote is named after the project's directory")
def _root_named_after_the_folder(world: dict[str, Any]) -> None:
    assert _root_summaries(world["root"]) == [f"Root: {_PROJECT_FOLDER}"]
