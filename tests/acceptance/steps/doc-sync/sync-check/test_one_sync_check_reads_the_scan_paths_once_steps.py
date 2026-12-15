"""Steps for `doc-sync/sync-check/one_sync_check_reads_the_scan_paths_once.feature`.

BDL-083 S4, ``beadloom-j93v``. The walk is counted where the untracked-file check calls it,
``doc_sync.source_reach.scan_code_files``, so the count covers every reader of the check —
the verdict, the population it states and the Gate's doctor step — and not the reindex,
which keeps its own walk because it writes the index the check reads. Every command runs
through the real CLI over one node with two pairs.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.doc_sync import source_reach
from beadloom.services.cli import main
from tests.support import stale_pair_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../doc-sync/sync-check/one_sync_check_reads_the_scan_paths_once.feature")


@pytest.fixture()
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    """One mutable bag the steps share, with the walk counted from the first step on."""
    world: dict[str, Any] = {"workdir": tmp_path, "walks": 0}
    walk = source_reach.scan_code_files

    def _counted(root: Path) -> list[str]:
        world["walks"] += 1
        return walk(root)

    monkeypatch.setattr(source_reach, "scan_code_files", _counted)
    return world


def _cli(world: dict[str, Any], *args: str) -> Any:
    world["walks"] = 0
    return CliRunner().invoke(main, [*args, "--project", str(world["root"])])


@given("a node with two pairs indexed and committed")
def _a_node_with_two_pairs(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@when("a TypeScript file is written under the node's source with no reindex")
def _a_typescript_file(world: dict[str, Any]) -> None:
    project.write(world["root"], f"{project.SOURCE}panel.ts", "export const panel = 1;\n")


@when("sync-check runs")
def _sync_check(world: dict[str, Any]) -> None:
    world["output"] = _cli(world, "sync-check").output


@when("beadloom ci runs with no reindex")
def _the_gate(world: dict[str, Any]) -> None:
    world["output"] = _cli(world, "ci", "--no-reindex").output


@then(parsers.parse("the scan paths were walked {count:d} time(s)"))
def _walked(world: dict[str, Any], count: int) -> None:
    assert world["walks"] == count


@then(parsers.parse('each of the node\'s {count:d} pair lines reads "{text}"'))
def _pair_lines(world: dict[str, Any], count: int, text: str) -> None:
    lines = [
        line
        for line in world["output"].splitlines()
        if f"{project.REF_ID}: {project.DOC_PATH} <->" in line
    ]
    assert len(lines) == count
    assert all(line.endswith(text) for line in lines)


@then(parsers.parse('"{text}" prints on {count:d} line(s)'))
def _printed_once(world: dict[str, Any], text: str, count: int) -> None:
    assert sum(text in line for line in world["output"].splitlines()) == count
