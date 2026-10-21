"""Steps for `services/mcp-server/the_sync_check_tool_returns_the_documented_row_keys.feature`.

BDL-083 S4, ``beadloom-j93v``. The scenario calls the real ``handle_sync_check`` handler and
the real ``sync-check --json`` over one node with two pairs, and reads the documented keys out
of the tool's own section of ``docs/services/mcp.md``: a key the code returns and the
reference does not name is the defect, whichever of the two moved. The reference is read from
the checkout the package under test ships from, which a copy of this suite run away from the
repository also has (``tests/integration/graph/scenarios/test_bead14_s4_binding.py``).
"""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.infrastructure.db import open_db
from beadloom.services.cli import main
from beadloom.services.mcp_server import handle_sync_check
from tests.support import stale_pair_project as project
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../services/mcp-server/the_sync_check_tool_returns_the_documented_row_keys.feature"
)

#: The tool's reference, in the checkout the package under test ships from.
_REFERENCE = SHIPPED_FROM / "docs" / "services" / "mcp.md"


def _documented_keys() -> set[str]:
    """The keys the ``sync_check`` section of the tool reference says a row carries.

    The paragraph that opens on ``Returns``, and only it: the section goes on to name the
    engine's internal keys in order to say that they stay behind.
    """
    text = _REFERENCE.read_text(encoding="utf-8")
    section = text.split("#### sync_check", 1)[1].split("\n#### ", 1)[0]
    returns = next(part for part in section.split("\n\n") if part.startswith("Returns"))
    return set(re.findall(r"`([a-z_]+)`", returns))


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a node with two pairs indexed and committed")
def _a_node_with_two_pairs(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@when("a TypeScript file is written under the node's source with no reindex")
def _a_typescript_file(world: dict[str, Any]) -> None:
    project.write(world["root"], f"{project.SOURCE}panel.ts", "export const panel = 1;\n")


def _tool_rows(root: Path) -> list[dict[str, Any]]:
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return list(handle_sync_check(conn, project_root=root))
    finally:
        conn.close()


@then("every row the sync_check tool returns carries only keys its reference documents")
def _only_documented_keys(world: dict[str, Any]) -> None:
    rows = _tool_rows(world["root"])
    assert any(row["reason"] == "untracked_files" for row in rows)
    returned = {key for row in rows for key in row}
    assert returned - _documented_keys() == set()


@then("every row the sync_check tool returns is the pair sync-check --json gives")
def _the_cli_pairs(world: dict[str, Any]) -> None:
    root = world["root"]
    rows = _tool_rows(root)
    result = CliRunner().invoke(main, ["sync-check", "--json", "--project", str(root)])
    assert rows == json.loads(result.stdout)["pairs"]
