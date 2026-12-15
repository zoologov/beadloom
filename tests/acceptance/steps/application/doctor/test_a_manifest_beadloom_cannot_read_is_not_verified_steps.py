"""Steps for `application/doctor/a_manifest_beadloom_cannot_read_is_not_verified.feature`.

BDL-083 S4, BDL-UX #478, ``beadloom-atvb``. ``reindex --full`` and ``doctor`` run through the
CLI over a copy of the monorepo fixture with a root ``package.json`` that declares ``jest`` and
does not parse as written, a ``flow.yml`` declaring the ``typescript`` stack, and a CLAUDE.md
whose ``**Stack:**`` and ``**Tests:**`` claims the scenario names.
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

scenarios("../../../application/doctor/a_manifest_beadloom_cannot_read_is_not_verified.feature")

_FLOW = "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- typescript\n"

#: The manifest's declarations, after whatever line the scenario puts first.
_DECLARATIONS = '  "name": "metrics-web",\n  "devDependencies": {"jest": "^29"}\n}\n'

_BYTE_ORDER_MARK = "﻿"


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


def _project(world: dict[str, Any], package_json: str, tests: str) -> None:
    root = shipped_monorepo_checkout(world["workdir"])
    (root / "package.json").write_text(package_json, encoding="utf-8")
    (root / ".beadloom" / "flow.yml").write_text(_FLOW, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n- **Stack:** TypeScript\n- **Tests:** {tests}\n", encoding="utf-8"
    )
    assert _cli(root, "reindex", "--full").exit_code == 0
    world["root"] = root


@given(
    parsers.parse(
        "the monorepo fixture whose root package.json declares jest under the comment line "
        '"{comment}", with CLAUDE.md claiming "{tests}", indexed'
    )
)
def _commented(world: dict[str, Any], comment: str, tests: str) -> None:
    _project(world, f"{{\n  {comment}\n{_DECLARATIONS}", tests)


@given(
    parsers.parse(
        "the monorepo fixture whose root package.json declares jest after a UTF-8 byte-order "
        'mark, with CLAUDE.md claiming "{tests}", indexed'
    )
)
def _byte_order_mark(world: dict[str, Any], tests: str) -> None:
    _project(world, f"{_BYTE_ORDER_MARK}{{\n{_DECLARATIONS}", tests)


@when("beadloom doctor runs over the test framework claim")
def _doctor(world: dict[str, Any]) -> None:
    world["result"] = _cli(world["root"], "doctor")
    assert world["result"].exit_code == 0, world["result"].output


@then(parsers.parse('the test framework row reads "{row}"'))
def _test_framework_row(world: dict[str, Any], row: str) -> None:
    rows = [
        line.strip()
        for line in world["result"].output.splitlines()
        if "Test framework claim" in line
    ]
    assert rows == [row], world["result"].output


@then("the closing line counts no warning and 1 info")
def _one_info(world: dict[str, Any]) -> None:
    assert ": 0 error(s), 0 warning(s), 1 info;" in world["result"].output, world["result"].output
