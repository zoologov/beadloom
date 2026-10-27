"""Steps for `application/doctor/a_test_framework_claim_is_verified_by_a_known_test_tool.feature`.

BDL-083 S4, BDL-UX #506, ``beadloom-7dsh``. ``reindex --full`` and ``doctor`` run through the
CLI over a copy of the monorepo fixture with a root ``pyproject.toml`` declaring the scenario's
dependencies, a ``flow.yml`` declaring the ``python`` stack, and a CLAUDE.md whose only claim
is the ``**Tests:**`` line the scenario names.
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
    "../../../application/doctor/a_test_framework_claim_is_verified_by_a_known_test_tool.feature"
)

_FLOW = "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\n"

#: How a scenario lists the dependencies the pyproject declares.
_NAME_SEPARATOR = ", "


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given(
    parsers.parse(
        'the monorepo fixture whose root pyproject.toml declares "{names}", with CLAUDE.md '
        'claiming the test framework "{claim}", indexed'
    )
)
def _the_fixture(world: dict[str, Any], names: str, claim: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    listed = ", ".join(f'"{name}"' for name in names.split(_NAME_SEPARATOR))
    (root / "pyproject.toml").write_text(
        f'[project]\nname = "metrics-desk"\nversion = "1.2.3"\ndependencies = [{listed}]\n',
        encoding="utf-8",
    )
    (root / ".beadloom" / "flow.yml").write_text(_FLOW, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n- **Tests:** {claim}\n", encoding="utf-8"
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@when("beadloom doctor runs over the known test tools")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@then(parsers.parse('doctor\'s known test tool row reads "{row}"'))
def _row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]
    assert rows == [row], world["result"].output


@then("the run closes with no warning and 1 info")
def _one_info(world: dict[str, Any]) -> None:
    assert ": 0 error(s), 0 warning(s), 1 info;" in world["result"].output


@then("the run closes clean")
def _clean(world: dict[str, Any]) -> None:
    assert " check(s) clean; measured by " in world["result"].output
