"""BDL-UX #458 — a plan finds its work item by the edges ``--parent`` reads.

Measured by the coordinator on 2026-10-26 at ``cd553f2a``, re-measured by
``beadloom-btyv`` at ``01270602`` (bd 1.0.4):

* ``beadloom waves gy2n flt2`` (and ``gy2n x5jx``, ``tek4``, ``tek4 gy2n``) printed
  ``no work item in this census contains every bead the plan was asked about`` and
  ``running work not compared``, although ``beadloom-ba9w`` holds both beads one
  parent-child edge away. Typed in full, the same pair derives ``beadloom-ba9w``: the
  plan kept the id as typed while ``bd show`` resolved it, so the population held
  ``gy2n`` against a census holding ``beadloom-gy2n``.
* ``beadloom waves beadloom-btyv`` printed ``every ready bead under beadloom-d5i5 is
  in this plan`` and ``no bead under beadloom-d5i5 is in progress outside this plan``.
  ``beadloom-d5i5`` has no child; its population is the beads it blocks on, and every
  census bead was a candidate work item, so the smallest of them won.

The command runs for real over a real graph index; only ``run_bd`` is replaced, by
:class:`~tests.support.work_item_census.EdgeTracker`. One test at the end reads the
premise off a real bd rig instead of the double.
"""

from __future__ import annotations

import json
import shutil
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support.bd_rig import a_bd_rig, bd_in
from tests.support.running_bead_plans import a_measured_project
from tests.support.work_item_census import (
    OPEN,
    PARENT_CHILD,
    WORK_ITEM,
    CensusBead,
    EdgeTracker,
)

if TYPE_CHECKING:
    from pathlib import Path

#: The sentence the measured plans printed instead of a population.
NO_COMMON_ITEM = "no work item in this census contains every bead the plan was asked about"

#: The running work the measured tracker held under the work item.
RUNNING = "beadloom-btyv, beadloom-d5i5"


@pytest.fixture()
def tracker(monkeypatch: pytest.MonkeyPatch) -> EdgeTracker:
    double = EdgeTracker()
    monkeypatch.setattr("beadloom.services.bd_seam.run_bd", double, raising=True)
    return double


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    return a_measured_project(tmp_path)


def _plan(project: Path, *args: str) -> tuple[list[str], dict[str, Any]]:
    """The human lines and the ``--json`` payload of one plan over *project*."""
    human = CliRunner().invoke(main, ["waves", *args, "--project", str(project)])
    machine = CliRunner().invoke(main, ["waves", *args, "--json", "--project", str(project)])
    assert human.exit_code in (0, 1), human.output
    assert machine.exit_code == human.exit_code, machine.output
    return human.stdout.splitlines(), json.loads(machine.stdout)


def _block(lines: list[str], heading: str) -> list[str]:
    """The lines of the block that starts at *heading*, up to the blank line after it."""
    start = lines.index(heading)
    end = lines.index("", start)
    return lines[start + 1 : end]


class TestSiblingsDeriveTheirParent:
    """Two beads of one epic are held against that epic and its running work."""

    @pytest.mark.parametrize(
        "typed",
        [
            ("gy2n", "flt2"),
            ("gy2n", "x5jx"),
            ("tek4", "gy2n"),
        ],
        ids=["gy2n-flt2", "gy2n-x5jx", "tek4-gy2n"],
    )
    def test_the_measured_pairs_typed_short_derive_the_epic(
        self, tracker: EdgeTracker, project: Path, typed: tuple[str, str]
    ) -> None:
        lines, payload = _plan(project, *typed)
        assert NO_COMMON_ITEM not in "\n".join(lines)
        assert payload["population"]["work_item"] == WORK_ITEM
        assert payload["running"]["work_item"] == WORK_ITEM
        assert payload["running"]["in_progress"] == RUNNING.split(", ")

    def test_the_pair_typed_short_reads_as_the_pair_typed_in_full(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        short, short_payload = _plan(project, "gy2n", "flt2")
        full, full_payload = _plan(project, "beadloom-gy2n", "beadloom-flt2")
        assert short == full
        assert short_payload == full_payload

    def test_the_population_names_the_epic_and_counts_what_is_under_it(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        lines, _ = _plan(project, "gy2n", "flt2")
        assert _block(lines, "Ready under this plan's work item and not in it:") == [
            "  1 ready bead(s) this plan was not asked about: beadloom-tek4 "
            f"(3 of 7 bead(s) under {WORK_ITEM} are ready)",
            "  a subset is legitimate; this line says the narrowing happened, not that "
            "it was wrong",
        ]
        assert lines[0].startswith(
            "2 wave(s) for 2 bead(s), 0 serialisation(s), 2 against 2 running bead(s)"
        ), lines[0]

    def test_the_plan_names_each_bead_by_the_trackers_id(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        lines, payload = _plan(project, "gy2n", "flt2")
        planned = sorted(bead for wave in payload["waves"] for bead in wave["beads"])
        assert planned == ["beadloom-flt2", "beadloom-gy2n"]
        assert sorted(payload["rooms"]) == planned
        assert not any(line.startswith(("Wave 2: gy2n", "Wave 2: flt2")) for line in lines)

    def test_a_bead_typed_twice_is_planned_once(self, tracker: EdgeTracker, project: Path) -> None:
        lines, payload = _plan(project, "gy2n", "beadloom-gy2n")
        assert [scope["bead"] for scope in payload["scopes"]] == ["beadloom-gy2n"]
        assert lines[0].startswith("2 wave(s) for 1 bead(s), 0 serialisation(s)"), lines[0]


class TestAChildlessBeadIsNeverTheWorkItem:
    """The blocker step extends a closure; it never names a work item by itself."""

    def test_a_bead_the_review_bead_blocks_on_is_held_against_the_epic(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        lines, payload = _plan(project, "beadloom-tek4")
        assert payload["population"]["work_item"] == WORK_ITEM
        assert "beadloom-d5i5" not in payload["population"]["work_item"]
        assert (
            _block(lines, "In progress under this plan's work item, and compared against it:")[0]
            == f"  2 in-progress bead(s) under {WORK_ITEM} and not in this plan: {RUNNING}"
        )

    def test_the_running_bead_the_review_bead_blocks_on_is_held_against_the_epic(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        """The plan `beadloom-btyv` was launched on, at `26a87656`."""
        lines, payload = _plan(project, "beadloom-btyv")
        population = _block(lines, "Ready under this plan's work item and not in it:")
        assert population[0].endswith(f"(3 of 7 bead(s) under {WORK_ITEM} are ready)")
        assert payload["running"]["in_progress"] == ["beadloom-d5i5"]

    def test_the_review_bead_is_held_against_the_epic_and_not_the_bead_after_it(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        """`beadloom waves beadloom-d5i5` named `beadloom-7bi4`, which blocks on it."""
        _, payload = _plan(project, "beadloom-d5i5")
        assert payload["population"]["work_item"] == WORK_ITEM

    def test_a_bead_no_census_bead_is_under_names_no_work_item(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        """Neither a closure nor a blocker of one: the sentence is true, and kept."""
        tracker.beads["loose"] = CensusBead(status=OPEN, refs="cli", parent="")
        lines, payload = _plan(project, "loose")
        assert NO_COMMON_ITEM in "\n".join(lines)
        assert payload["population"]["work_item"] == ""


class TestTheParentFlag:
    """`--parent` reads the same closure, whichever form of the id it is given."""

    def test_a_short_parent_derives_the_plan_its_full_id_derives(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        short, short_payload = _plan(project, "--parent", "ba9w")
        full, full_payload = _plan(project, "--parent", WORK_ITEM)
        assert short == full
        assert short_payload == full_payload
        assert full[0].startswith("3 wave(s) for 3 bead(s)"), full[0]

    def test_a_parent_the_tracker_cannot_show_is_planned_as_typed(
        self, tracker: EdgeTracker, project: Path
    ) -> None:
        """The flag's contract for an id nobody holds is unchanged: an empty plan."""
        lines, payload = _plan(project, "--parent", "nobody")
        assert lines[0].startswith("0 wave(s) for 0 bead(s)"), lines[0]
        assert payload["population"]["work_item"] == "nobody"


def test_bd_writes_the_parent_edge_as_the_parent_field_and_answers_a_short_id_in_full(
    tmp_path: Path,
) -> None:
    """The premise of the double, read off a real tracker (BDL-074 A1).

    `bd create --graph` READS `parent_id`; `bd list --all --json` writes the same fact
    as the `parent` field beside the `parent-child` edge, and carries no `parent_id`
    key. `bd show` resolves a short id and answers with the tracker's own.
    """
    if shutil.which("bd") is None:
        pytest.skip("bd is not installed here; its answer cannot be observed")
    rig = a_bd_rig(tmp_path)
    plan = tmp_path / "plan.json"
    plan.write_text(
        json.dumps({"nodes": [{"key": "epic", "title": "epic", "type": "epic"}], "edges": []}),
        encoding="utf-8",
    )
    made = bd_in(rig, "create", "--graph", str(plan), "--json")
    if made.returncode != 0:
        pytest.skip(f"bd could not create a graph here: {made.stderr.strip()[:200]}")
    epic = json.loads(made.stdout)["ids"]["epic"]
    plan.write_text(
        json.dumps(
            {
                "nodes": [{"key": "c", "title": "child", "type": "task", "parent_id": epic}],
                "edges": [],
            }
        ),
        encoding="utf-8",
    )
    made = bd_in(rig, "create", "--graph", str(plan), "--json")
    assert made.returncode == 0, made.stderr
    child = json.loads(made.stdout)["ids"]["c"]

    listed = bd_in(rig, "list", "--all", "--json")
    shown = bd_in(rig, "show", child.split("-", 1)[1], "--json")

    assert listed.returncode == 0, listed.stderr
    row = next(r for r in json.loads(listed.stdout) if r["id"] == child)
    assert row["parent"] == epic
    assert "parent_id" not in row
    assert {"depends_on_id": epic, "type": PARENT_CHILD}.items() <= next(
        dep for dep in row["dependencies"] if dep["type"] == PARENT_CHILD
    ).items()
    assert shown.returncode == 0, shown.stderr
    record = json.loads(shown.stdout)
    assert (record[0] if isinstance(record, list) else record)["id"] == child
