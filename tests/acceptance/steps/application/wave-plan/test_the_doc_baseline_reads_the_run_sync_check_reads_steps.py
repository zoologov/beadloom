"""Steps for ``the_doc_baseline_reads_the_run_sync_check_reads.feature``.

BDL-083 S4, BDL-UX #396, ``beadloom-xr2i``. ``beadloom waves`` is run for real over
:mod:`tests.support.every_verdict_project`, where each verdict is produced the way an adopter
produces it, and only the ``bd`` binary is replaced, by a tracker answering ``bd show`` with the
one bead the plan is asked about. ``sync-check --json`` is run beside it, so the counts the plan
names are held against the check's own summary rather than against numbers written here.

The project is not a git repository, so the plan exits 1 over the media it could not measure.
The doc baseline is read from the index rather than from git, and is measured even there.
"""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.bd_seam import BdResult
from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/wave-plan/the_doc_baseline_reads_the_run_sync_check_reads.feature")

#: The medium this feature is about, by the name the plan prints it under.
_MEDIUM = "doc-baseline"

#: The verdicts the check judges or takes as fresh; every other one is named.
_NOT_NAMED = frozenset({"ok", "stale"})

#: ``sync-check --json``'s summary keys that are verdicts, in the order it counts them.
_VERDICTS = ("ok", "stale", "missing", "unverified", "exempt", "incomplete", "doc_changed")

#: The list of named verdicts inside the check's detail: ``other verdicts: 1 a, 2 b —``.
_NAMED_RE = re.compile(r"other verdicts: (?P<named>[^—]+?) —")


class _TrackerShowingOneBead:
    """A tracker answering ``bd show`` with a bead declaring one node, and nothing else."""

    def __init__(self) -> None:
        self.refs: dict[str, str] = {}

    def __call__(self, args: list[str], *, cwd: str | None = None) -> BdResult:
        if args[0] != "show" or args[1] not in self.refs:
            return BdResult(returncode=1, stdout="", stderr="no tracker")
        record = {
            "id": args[1],
            "title": f"[{args[1]}] work",
            "status": "open",
            "description": f"do the work.\nrefs: {self.refs[args[1]]}",
            "dependencies": [],
        }
        return BdResult(returncode=0, stdout=json.dumps([record]), stderr="")


@pytest.fixture()
def world(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    tracker = _TrackerShowingOneBead()
    monkeypatch.setattr("beadloom.services.bd_seam.run_bd", tracker, raising=True)
    return {"tracker": tracker, "workdir": tmp_path}


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@given("a project whose rows are ok, exempt and one document lacking a section its peers carry")
def given_incomplete_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj", ("ok", "exempt", "incomplete"))


@given("a project holding one node in each verdict sync-check prints, for the wave plan")
def given_every_verdict(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@given(parsers.parse('a bead "{bead}" declaring the node whose document lacks the section'))
def given_bead_on_incomplete(world: dict[str, Any], bead: str) -> None:
    world["tracker"].refs[bead] = project.INCOMPLETE


@given(parsers.parse('a bead "{bead}" declaring the node whose code moved'))
def given_bead_on_stale(world: dict[str, Any], bead: str) -> None:
    world["tracker"].refs[bead] = project.STALE


@when(parsers.parse('the wave plan is derived for the bead "{bead}"'))
def when_planned(world: dict[str, Any], bead: str) -> None:
    root: Path = world["root"]
    human = _cli(root, "waves", bead)
    as_json = _cli(root, "waves", bead, "--json")
    assert human.exit_code in (0, 1), human.output
    checks = json.loads(as_json.stdout)["media_checks"]
    world["check"] = next(c for c in checks if c["medium"] == _MEDIUM)
    world["human"] = human.output


def _named(world: dict[str, Any]) -> dict[str, int]:
    """The verdicts the check's detail names, with their counts, read from ``--json``."""
    match = _NAMED_RE.search(world["check"]["detail"])
    assert match is not None, world["check"]["detail"]
    named: dict[str, int] = {}
    for part in match.group("named").split(", "):
        count, verdict = part.split(" ", 1)
        named[verdict] = int(count)
    return named


def _human_line(world: dict[str, Any]) -> str:
    """The check's line in the human output, which carries the same detail as ``--json``."""
    return next(line for line in world["human"].splitlines() if f"{_MEDIUM}:" in line)


@then("the doc-baseline check passes")
def then_passes(world: dict[str, Any]) -> None:
    assert world["check"]["status"] == "passed", world["check"]


@then(
    parsers.parse("the doc-baseline check names {incomplete:d} incomplete and {exempt:d} exempt")
)
def then_names(world: dict[str, Any], incomplete: int, exempt: int) -> None:
    assert _named(world) == {"exempt": exempt, "incomplete": incomplete}
    assert world["check"]["detail"] in _human_line(world)


@then("sync-check reads that document incomplete and exits 0")
def then_sync_check_agrees(world: dict[str, Any]) -> None:
    root: Path = world["root"]
    result = _cli(root, "sync-check", "--json")
    assert result.exit_code == 0, result.output
    rows = json.loads(result.stdout)["pairs"]
    incomplete = [r["doc_path"] for r in rows if r["status"] == "incomplete"]
    assert incomplete == [project.doc_path(project.INCOMPLETE)]


@then(parsers.parse("the doc-baseline check fails on {stale:d} stale pair"))
def then_fails(world: dict[str, Any], stale: int) -> None:
    assert world["check"]["status"] == "failed", world["check"]
    assert world["check"]["detail"].startswith(f"{stale} doc pair(s) are already stale")


@then("the doc-baseline check names every verdict but ok and stale in sync-check's own counts")
def then_names_in_sync_checks_counts(world: dict[str, Any]) -> None:
    summary = json.loads(_cli(world["root"], "sync-check", "--json").stdout)["summary"]
    expected = {
        verdict: summary[verdict]
        for verdict in _VERDICTS
        if verdict not in _NOT_NAMED and summary[verdict]
    }
    assert len(expected) == len(_VERDICTS) - len(_NOT_NAMED)
    assert _named(world) == expected
    assert list(_named(world)) == [v for v in _VERDICTS if v in expected]
    assert world["check"]["detail"] in _human_line(world)
