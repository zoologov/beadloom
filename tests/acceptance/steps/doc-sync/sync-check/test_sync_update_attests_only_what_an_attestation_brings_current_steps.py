"""Steps for the scenarios of ``sync_update_attests_only_what_an_attestation_brings_current``.

BDL-083 S4, BDL-UX #395 and #399, ``beadloom-pnpr``. Every step runs the real commands through
the CLI — ``sync-check`` and the attesting modes of ``sync-update`` — over
:mod:`tests.support.every_verdict_project`, where each verdict is produced the way an adopter
produces it. The interactive mode answers its prompts from a script and edits with ``true``.
"""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../doc-sync/sync-check/sync_update_attests_only_what_an_attestation_brings_current.feature"
)

#: The arguments each mode adds after ``sync-update <ref>``; interactive adds none.
_MODE_ARGS = {
    "interactive": lambda ref_id: [],
    "--yes": lambda ref_id: ["--yes"],
    "--pair": lambda ref_id: ["--yes", "--pair", project.doc_path(ref_id)],
    "--code": lambda ref_id: ["--yes", "--code", project.code_path(ref_id)],
}

#: The editor the interactive mode opens: it changes nothing and exits 0.
_EDITOR = {"EDITOR": "true", "VISUAL": "true"}


def _cli(root: Path, *args: str, answers: str | None = None) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)], input=answers, env=_EDITOR)


def _rows(output: str) -> list[str]:
    return [line for line in output.splitlines() if line.startswith("  [")]


def _verdicts_of(root: Path, ref_id: str) -> list[str]:
    """The status of every row ``sync-check --json`` publishes for *ref_id*."""
    data = json.loads(_cli(root, "sync-check", "--json").stdout)
    return [str(pair["status"]) for pair in data["pairs"] if pair["ref_id"] == ref_id]


def _closing_line(output: str) -> str:
    lines = [line for line in output.splitlines() if line.startswith("Sync update of ")]
    assert len(lines) == 1, output
    return lines[0]


def _counts_after(line: str) -> dict[str, int]:
    clause = line.split("after the run: ", 1)[1].split(" row(s): ", 1)[1].split(";", 1)[0]
    return {verdict: int(count) for count, verdict in re.findall(r"(\d+) (\w+)", clause)}


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project holding one node in each verdict sync-check prints")
def _the_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@when(parsers.parse("sync-update {mode} is run over the node in {verdict}"))
def _update_the_node(world: dict[str, Any], mode: str, verdict: str) -> None:
    root = world["root"]
    ref_id = project.REFS[verdict]
    world["ref_id"] = ref_id
    printed = _rows(_cli(root, "sync-check").output)
    world["before"] = [row for row in printed if f"] {ref_id}: " in row]
    world["result"] = _cli(
        root, "sync-update", ref_id, *_MODE_ARGS[mode](ref_id), answers="y\n" * 4
    )


@when("sync-update --all --yes is run")
def _update_every_ref(world: dict[str, Any]) -> None:
    world["ref_id"] = None
    world["result"] = _cli(world["root"], "sync-update", "--all", "--yes")


@then("the run exits 0")
def _exits_0(world: dict[str, Any]) -> None:
    result = world["result"]
    assert result.exception is None or isinstance(result.exception, SystemExit), repr(
        result.exception
    )
    assert result.exit_code == 0, result.output


@then("its rows are the rows sync-check printed for that node before the run")
def _the_sync_check_rows(world: dict[str, Any]) -> None:
    assert world["before"], "the node was expected to have rows"
    printed = _rows(world["result"].output)
    assert printed[: len(world["before"])] == world["before"], world["result"].output


@then("its closing line counts the node's rows by verdict after the run")
def _the_closing_line_counts(world: dict[str, Any]) -> None:
    line = _closing_line(world["result"].output)
    after = _verdicts_of(world["root"], world["ref_id"])
    counts = _counts_after(line)
    assert sum(counts.values()) == len(after), line
    for verdict in set(after):
        assert counts[verdict] == after.count(verdict), line
    assert "measured by beadloom" in line, line


@then("the run names the pair as attested")
def _names_it_attested(world: dict[str, Any]) -> None:
    ref_id = world["ref_id"]
    pair = f"attested: {project.doc_path(ref_id)} <-> {project.code_path(ref_id)}"
    assert pair in world["result"].output, world["result"].output
    assert "1 pair(s) attested" in _closing_line(world["result"].output)


@then("sync-check reads every row of that node ok")
def _reads_ok(world: dict[str, Any]) -> None:
    assert set(_verdicts_of(world["root"], world["ref_id"])) == {"ok"}


@then("the run attests no pair")
def _attests_nothing(world: dict[str, Any]) -> None:
    output = world["result"].output
    assert "attested: " not in output, output
    lead = f"Sync update of {world['ref_id']}: 0 pair(s) attested"
    assert _closing_line(output).startswith(lead), output


@then(parsers.parse("the run names the row with {remedy}"))
def _names_the_row(world: dict[str, Any], remedy: str) -> None:
    ref_id = world["ref_id"]
    named = [
        line
        for line in world["result"].output.splitlines()
        if line.startswith(f"  {ref_id}: ") and " — " in line
    ]
    assert any(remedy in line for line in named), world["result"].output


@then(parsers.parse("sync-check still reads the node {verdict}"))
def _still_reads(world: dict[str, Any], verdict: str) -> None:
    assert verdict in _verdicts_of(world["root"], world["ref_id"])


@then("the run does not say the node's documents are up to date")
def _not_up_to_date(world: dict[str, Any]) -> None:
    assert "up to date" not in world["result"].output, world["result"].output


@then("the run names the missing node's pair with `beadloom reindex`")
def _names_the_missing_pair(world: dict[str, Any]) -> None:
    gone = f"  {project.MISSING}: {project.doc_path(project.MISSING)} <-> "
    lines = [line for line in world["result"].output.splitlines() if line.startswith(gone)]
    assert any("`beadloom reindex`" in line for line in lines), world["result"].output


@then("the run does not say that no pair is still stale")
def _no_false_all_clear(world: dict[str, Any]) -> None:
    assert "no pair is still stale" not in world["result"].output, world["result"].output


@then(parsers.parse("its closing line counts {count:d} missing after the run"))
def _counts_missing(world: dict[str, Any], count: int) -> None:
    line = _closing_line(world["result"].output)
    assert _counts_after(line)["missing"] == count, line
