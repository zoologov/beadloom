"""Steps for `agent-prime/literal_text_in_a_manifest_declares_no_dependency.feature`.

BDL-083 S4, BDL-UX #531, ``beadloom-7kn9``. The measured Gemfile and POM shapes run through
``reindex --full``, ``setup-rules --refresh`` and ``doctor``. The region starts empty, so every
Tests line afterwards is one the renderer wrote and doctor audited.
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
    "../../../onboarding/agent-prime/literal_text_in_a_manifest_declares_no_dependency.feature"
)

_GEMFILE = 'source "https://rubygems.org"\ngem "rails"\nnotes = <<~RUBY\n  gem "rspec"\nRUBY\n'
_POM = (
    '<project xmlns="http://maven.apache.org/POM/4.0.0"><modelVersion>4.0.0</modelVersion>'
    "<groupId>x</groupId><artifactId>x</artifactId><version>1.0.0</version><dependencies>"
    "<dependency><groupId>junit</groupId><artifactId>junit</artifactId>"
    "<version>4.13.2</version><scope>test</scope></dependency>"
    "<![CDATA[<dependency><groupId>org.testng</groupId><artifactId>testng</artifactId>"
    "<version>7.0.0</version><scope>test</scope></dependency>]]>"
    "</dependencies></project>\n"
)


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, with dynamically shaped CLI results."""
    return {"workdir": tmp_path}


def _project(world: dict[str, Any], manifest: str, text: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / manifest).write_text(text, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        "# Instructions\n\n<!-- beadloom:auto-start project-info -->\n"
        "<!-- beadloom:auto-end -->\n",
        encoding="utf-8",
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@given(
    "the monorepo fixture whose root Gemfile declares rails and whose heredoc names "
    "rspec, indexed"
)
def _gemfile(world: dict[str, Any]) -> None:
    _project(world, "Gemfile", _GEMFILE)


@given("the indexed root Gemfile declares rails and names rspec inside a quoted RUBY-1 heredoc")
def _quoted_gemfile(world: dict[str, Any]) -> None:
    _project(world, "Gemfile", 'gem "rails"\nnotes = <<~"RUBY-1"\n  gem "rspec"\nRUBY-1\n')


@given(parsers.parse("the indexed root Gemfile names rspec inside a heredoc with {shape}"))
def _literal_body(world: dict[str, Any], shape: str) -> None:
    opening = {
        "a form feed in its body": 'notes = <<~"RUBY"\ntext\fRUBY',
        "an interpolated opener": '''notes = "#{<<~'RUBY'}"''',
    }[shape]
    _project(world, "Gemfile", f'gem "rails"\n{opening}\n  gem "rspec"\nRUBY\ngem "rack"\n')


@given("the monorepo fixture whose root POM declares junit and whose CDATA names testng, indexed")
def _pom(world: dict[str, Any]) -> None:
    _project(world, "pom.xml", _POM)


@when("beadloom setup-rules refreshes literal manifest facts and doctor runs")
def _refresh_and_doctor(world: dict[str, Any]) -> None:
    refresh = _cli(world["root"], "setup-rules", "--refresh")
    assert refresh.exit_code == 0, refresh.output
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


def _tests_lines(world: dict[str, Any]) -> list[str]:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    return [line for line in text.splitlines() if line.startswith("- **Tests:**")]


@then("the refreshed project-info region has no tests line")
def _no_tests_line(world: dict[str, Any]) -> None:
    assert _tests_lines(world) == []


@then(parsers.parse('the refreshed project-info tests lines read "{line}"'))
def _tests_line(world: dict[str, Any], line: str) -> None:
    assert _tests_lines(world) == [line]


def _doctor_rows(world: dict[str, Any]) -> list[str]:
    return [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]


@then("doctor has no test framework row for the literal-only claim")
def _no_doctor_row(world: dict[str, Any]) -> None:
    assert _doctor_rows(world) == [], world["result"].output


@then(parsers.parse('doctor\'s literal manifest row reads "{row}"'))
def _doctor_row(world: dict[str, Any], row: str) -> None:
    assert _doctor_rows(world) == [row], world["result"].output
