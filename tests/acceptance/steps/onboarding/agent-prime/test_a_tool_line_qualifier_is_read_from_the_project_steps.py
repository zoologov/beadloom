"""Steps for `onboarding/agent-prime/a_tool_line_qualifier_is_read_from_the_project.feature`.

BDL-083 S4, BDL-UX #488, ``beadloom-b0jl``. ``reindex --full``, ``setup-rules --refresh`` and
``doctor`` run through the CLI over a copy of the monorepo fixture with a ``pyproject.toml``
declaring the scenario's names, the scenario's named configuration of ruff and mypy, a
``flow.yml`` declaring the Python stack, and a CLAUDE.md holding an empty project-info region,
so every line the region holds after the refresh is one the renderer wrote.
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

scenarios("../../../onboarding/agent-prime/a_tool_line_qualifier_is_read_from_the_project.feature")

_REGION_START = "<!-- beadloom:auto-start project-info -->\n"
_REGION_END = "<!-- beadloom:auto-end -->"

#: How a step quotes a region of several lines on one line.
_LINE_SEPARATOR = " / "

_PRE_COMMIT = (
    "repos:\n"
    "- repo: https://github.com/astral-sh/ruff-pre-commit\n  rev: v0.6.0\n"
    "  hooks:\n  - id: ruff-format\n"
    "- repo: https://github.com/pre-commit/mirrors-mypy\n  rev: v1.11.0\n"
    "  hooks:\n  - id: mypy\n    args: [--strict]\n"
)

#: Each configuration a scenario names: the tables appended to the pyproject.toml, and the
#: other files written beside it.
_CONFIGURATIONS: dict[str, tuple[str, dict[str, str]]] = {
    "[tool.mypy] strict = false": ("\n[tool.mypy]\nstrict = false\n", {}),
    "[tool.ruff.lint], [tool.ruff.format] and [tool.mypy] strict = true": (
        '\n[tool.ruff.lint]\nselect = ["E", "F"]\n\n[tool.ruff.format]\nquote-style = "single"\n'
        "\n[tool.mypy]\nstrict = true\n",
        {},
    ),
    "[tool.ruff.lint]": ('\n[tool.ruff.lint]\nselect = ["E", "F"]\n', {}),
    "a ruff-format hook and a mypy hook with --strict": (
        "",
        {".pre-commit-config.yaml": _PRE_COMMIT},
    ),
}


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    parsers.parse(
        'the monorepo fixture with a pyproject.toml declaring "{runtime}", "{first}" and '
        '"{second}", configured by "{configuration}", indexed'
    )
)
def _configured_project(
    world: dict[str, Any], runtime: str, first: str, second: str, configuration: str
) -> None:
    tables, files = _CONFIGURATIONS[configuration]
    root = shipped_monorepo_checkout(world["workdir"])
    (root / "pyproject.toml").write_text(
        '[project]\nname = "metrics-desk"\nversion = "1.2.3"\n'
        f'dependencies = ["{runtime}"]\n\n[dependency-groups]\ndev = ["{first}", "{second}"]\n'
        f"{tables}",
        encoding="utf-8",
    )
    for name, text in files.items():
        (root / name).write_text(text, encoding="utf-8")
    (root / ".beadloom" / "flow.yml").write_text(
        "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\n", encoding="utf-8"
    )
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n{_REGION_START}{_REGION_END}\n", encoding="utf-8"
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("beadloom setup-rules refreshes CLAUDE.md and doctor runs over the configured project")
def _refresh_and_doctor(world: dict[str, Any]) -> None:
    refresh = _cli(world["root"], "setup-rules", "--refresh")
    assert refresh.exit_code == 0, refresh.output
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@then(parsers.parse('the configured project\'s region reads "{lines}"'))
def _region(world: dict[str, Any], lines: str) -> None:
    text = (world["root"] / ".claude" / "CLAUDE.md").read_text(encoding="utf-8")
    start = text.index(_REGION_START) + len(_REGION_START)
    region = text[start : text.index(_REGION_END, start)]
    assert region == "".join(f"{line}\n" for line in lines.split(_LINE_SEPARATOR)), text


@then("doctor closes clean over the configured project")
def _doctor_clean(world: dict[str, Any]) -> None:
    closing = [line for line in world["result"].output.splitlines() if line.startswith("Doctor:")]
    assert len(closing) == 1, world["result"].output
    assert " check(s) clean;" in closing[0], world["result"].output
