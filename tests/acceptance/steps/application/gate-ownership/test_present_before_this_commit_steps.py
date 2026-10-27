"""Step implementations for `application/gate-ownership/present_before_this_commit.feature`.

BDL-083 S4 (``beadloom-5hp4``; BDL-UX #400, #457 folded in). Each step commits onto a real
project and runs the real ``beadloom ci`` over it, because the defect is about what one
command's output says. The one double is the tracker adapter (``BdWorkTracker``): a scenario
must not need a beads database in a temporary directory, nor claim a bead in the author's
real tracker.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.application.guards.contract import ClaimedBead
from beadloom.services.cli import main
from tests.support.committed_project import git
from tests.support.findings_on_the_base import (
    FEATURE_NODE,
    INTRODUCED_NODE,
    LINT_RULE,
    README_NODE,
    SECTION_RULE,
    add_two_lines_to_the_readme,
    build_project,
    drop_the_heading,
    edit_the_feature_spec,
)

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/gate-ownership/present_before_this_commit.feature")

#: The bead every scenario claims.
_BEAD = "bd-1"


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path, "root": None, "outputs": {}}


def _ci(root: Path, output_format: str) -> str:
    result = CliRunner().invoke(main, ["ci", "--project", str(root), "--format", output_format])
    return result.stdout


def _ownership(world: dict[str, Any]) -> dict[str, Any]:
    ownership: dict[str, Any] = json.loads(world["outputs"]["json"])["ownership"]
    return ownership


def _row(world: dict[str, Any], *, rule: str, node: str) -> dict[str, Any]:
    rows = [
        row for row in _ownership(world)["findings"] if row["rule"] == rule and row["node"] == node
    ]
    assert len(rows) == 1, _ownership(world)
    return rows[0]


def _claim(world: dict[str, Any]) -> dict[str, Any]:
    claims = [claim for claim in _ownership(world)["claims"] if claim["bead"] == _BEAD]
    assert len(claims) == 1, _ownership(world)
    return claims[0]


def _sentences(world: dict[str, Any]) -> str:
    return " ".join(world["outputs"]["rich"].split())


@given(
    "a project whose base carries a lint warning on a feature node and a README without a "
    "heading its peers carry"
)
def _the_project(world: dict[str, Any]) -> None:
    root = world["workdir"] / "proj"
    root.mkdir()
    world["root"] = build_project(root)


@given("bead bd-1's commit adds a caller to that feature node's SPEC")
def _edit_spec(world: dict[str, Any]) -> None:
    edit_the_feature_spec(world["root"], bead=_BEAD)


@given("bead bd-1's commit adds two lines to the README without the heading")
def _add_two_lines(world: dict[str, Any]) -> None:
    add_two_lines_to_the_readme(world["root"], bead=_BEAD)


@given("bead bd-1's commit drops the heading from a README that carried it")
def _drop_heading(world: dict[str, Any]) -> None:
    drop_the_heading(world["root"], bead=_BEAD)


@given("the branch is cloned with a depth of one commit")
def _shallow_clone(world: dict[str, Any]) -> None:
    clone = world["workdir"] / "shallow"
    git(
        world["workdir"],
        "clone",
        "-q",
        "--depth",
        "1",
        "--no-single-branch",
        f"file://{world['root']}",
        str(clone),
    )
    world["root"] = clone


@given("bead bd-1 is claimed")
def _claimed(monkeypatch: pytest.MonkeyPatch) -> None:
    from beadloom.services import guard_probes

    claimed = (ClaimedBead(id=_BEAD, title=_BEAD, declaration="refs: alpha"),)
    monkeypatch.setattr(guard_probes.BdWorkTracker, "claimed_beads", lambda _self: claimed)


@when("the gate reports on the branch")
@when("the gate reports on the shallow clone")
def _run_the_gate(world: dict[str, Any]) -> None:
    world["outputs"]["rich"] = _ci(world["root"], "rich")
    world["outputs"]["json"] = _ci(world["root"], "json")


@then("the lint warning on the feature node is present before this commit")
def _lint_present_before(world: dict[str, Any]) -> None:
    row = _row(world, rule=LINT_RULE, node=FEATURE_NODE)
    assert row["verdict"] == "present_before", row
    assert row["beads"] == [_BEAD]


@then("the missing heading on that README is present before this commit")
@then("the missing heading on the README that lacked it already is present before this commit")
def _readme_present_before(world: dict[str, Any]) -> None:
    row = _row(world, rule=SECTION_RULE, node=README_NODE)
    assert row["verdict"] == "present_before", row
    assert row["beads"] == [_BEAD]


@then("the missing heading on the README it dropped is owned by bd-1")
def _introduced_owned(world: dict[str, Any]) -> None:
    row = _row(world, rule=SECTION_RULE, node=INTRODUCED_NODE)
    assert row["verdict"] == "owned", row
    assert row["beads"] == [_BEAD]


@then("the report says bd-1 owns no finding: 0 introduced, 1 present before this commit")
def _owns_none_line(world: dict[str, Any]) -> None:
    sentences = _sentences(world)
    assert (
        f"{_BEAD} owns no finding: 0 introduced, 1 present before this commit, "
        "by the files its commits changed"
    ) in sentences, sentences
    assert f"owned by {_BEAD}" not in sentences


@then("the report says bd-1 owns 1 finding introduced and 1 present before this commit")
def _owns_one_line(world: dict[str, Any]) -> None:
    sentences = _sentences(world)
    assert (
        f"owned by {_BEAD}: 1 finding(s) introduced, 1 present before this commit, "
        "by the files its commits changed"
    ) in sentences, sentences


@then("the JSON claim for bd-1 counts 0 introduced and 1 present before this commit")
def _claim_zero_one(world: dict[str, Any]) -> None:
    claim = _claim(world)
    assert (claim["introduced"], claim["present_before"], claim["not_compared"]) == (0, 1, 0)


@then("the JSON claim for bd-1 counts 1 introduced and 1 present before this commit")
def _claim_one_one(world: dict[str, Any]) -> None:
    claim = _claim(world)
    assert (claim["introduced"], claim["present_before"], claim["not_compared"]) == (1, 1, 0)


@then("no finding is owned by bd-1 and every one on its files is not compared")
def _not_compared(world: dict[str, Any]) -> None:
    row = _row(world, rule=SECTION_RULE, node=INTRODUCED_NODE)
    assert row["verdict"] == "not_compared", row
    rows = _ownership(world)["findings"]
    assert all(r["verdict"] != "owned" for r in rows)
    on_its_files = [r for r in rows if _BEAD in r["beads"]]
    assert {r["verdict"] for r in on_its_files} == {"not_compared"}
    claim = _claim(world)
    assert (claim["introduced"], claim["present_before"]) == (0, 0)
    assert claim["not_compared"] == len(on_its_files)
    assert _ownership(world)["comparison"]["compared"] is False


@then("the report names why the base was not compared")
def _names_why(world: dict[str, Any]) -> None:
    sentences = _sentences(world)
    reason = _ownership(world)["comparison"]["reason"]
    assert "shallow" in reason, reason
    assert f"not compared against the base: {reason}" in sentences, sentences
    count = _claim(world)["not_compared"]
    assert (
        f"{_BEAD}: {count} finding(s) on the files its commits changed, not compared against "
        "the base"
    ) in sentences, sentences
