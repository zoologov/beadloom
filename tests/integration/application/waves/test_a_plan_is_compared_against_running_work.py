"""BDL-UX #283 — a wave plan is compared against the beads already running beside it.

`beadloom waves --parent <work-item>` takes its bead list from `bd ready`, and a
bead in progress is not ready. Measured in BDL-069 on 2026-09-11: `--parent`
answered `1 wave(s) for 1 bead(s), 0 serialisation(s)` for `beadloom-8lmj` while
`beadloom-h7b3` ran under the same epic, and the pair named explicitly serialised
over `cli-commands -> agent-prime`. The answer was right about its population and
silent about the running bead, and `0 serialisation(s)` reads as "nothing
conflicts".

Reproduced red on a bd 1.0.4 rig before this change: an epic with one bead in
progress and one ready, both declaring `billing`.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import TYPE_CHECKING, Any

import pytest

from beadloom.application.waves import (
    FINDING_RUNNING_NOT_COMPARED,
    REASON_BLOCKED_BY_BEAD,
    REASON_SHARED_NODE,
    REASON_UNRESOLVED_SCOPE,
    RUNNING_NO_WORK_ITEM,
    RUNNING_STATUS_UNOBSERVED,
    RUNNING_WAVE,
    TRACKER_IN_PROGRESS,
    BeadRecord,
    RunningConflict,
    RunningWork,
    TrackerBead,
    TrackerCensus,
    conflicts_with_running,
    derive_population,
    plan_waves,
    resolve_scopes,
    running_findings,
    running_lines,
    running_population,
    running_summary,
    running_wave_line,
)
from beadloom.infrastructure.db import create_schema, open_db
from beadloom.services.bd_seam import BdResult
from tests.support.bd_rig import a_bd_rig, a_bead, bd_in

if TYPE_CHECKING:
    from pathlib import Path

#: An epic holding one bead in progress, one ready, and one closed.
CENSUS = TrackerCensus(
    beads=(
        TrackerBead(bead_id="epic", status="open"),
        TrackerBead(bead_id="running", parent="epic", status=TRACKER_IN_PROGRESS),
        TrackerBead(bead_id="new", parent="epic", status="open"),
        TrackerBead(bead_id="done", parent="epic", status="closed"),
        TrackerBead(bead_id="elsewhere", status=TRACKER_IN_PROGRESS),
    ),
    ready=("epic", "new"),
)


@pytest.fixture()
def conn(tmp_path: Path) -> Any:
    connection = open_db(tmp_path / "beadloom.db")
    create_schema(connection)
    for ref in ("billing", "shipping"):
        connection.execute(
            "INSERT INTO nodes (ref_id, kind, summary, source) VALUES (?, ?, ?, ?)",
            (ref, "feature", ref, f"src/{ref}/"),
        )
    connection.commit()
    yield connection
    connection.close()


def _record(bead: str, refs: str = "", blocked_by: tuple[str, ...] = ()) -> BeadRecord:
    declaration = f"do the work.\nrefs: {refs}" if refs else "do the work."
    return BeadRecord(
        bead_id=bead, declaration=declaration, blocked_by=frozenset(blocked_by)
    )


class TestWhichBeadsAreRunningBesideAPlan:
    def test_an_in_progress_bead_under_the_work_item_is_running(self) -> None:
        population = derive_population(("new",), CENSUS, work_item="epic")
        work = running_population(population, CENSUS)
        assert work.derived
        assert work.work_item == "epic"
        assert work.in_progress == ("running",)

    def test_an_in_progress_bead_under_another_item_is_not(self) -> None:
        population = derive_population(("new",), CENSUS, work_item="epic")
        assert "elsewhere" not in running_population(population, CENSUS).in_progress

    def test_a_bead_the_plan_holds_is_planned_rather_than_running(self) -> None:
        population = derive_population(("new", "running"), CENSUS, work_item="epic")
        assert running_population(population, CENSUS).in_progress == ()

    def test_a_plan_with_no_work_item_compares_nothing_and_says_why(self) -> None:
        population = derive_population(("new",), None)
        work = running_population(population, None)
        assert not work.derived
        assert work.reason == RUNNING_NO_WORK_ITEM

    def test_a_census_carrying_no_status_is_unobserved_rather_than_idle(self) -> None:
        """A row without a status is not a bead known to be idle."""
        census = TrackerCensus(
            beads=(TrackerBead(bead_id="epic"), TrackerBead(bead_id="a", parent="epic")),
            ready=("a",),
        )
        population = derive_population(("a",), census, work_item="epic")
        work = running_population(population, census)
        assert not work.derived
        assert work.reason == RUNNING_STATUS_UNOBSERVED


class TestThePairsAgainstRunningWork:
    def test_a_shared_node_serialises_the_planned_bead_behind_the_running_one(
        self, conn: Any
    ) -> None:
        planned = resolve_scopes(conn, [_record("new", "billing")])
        running = resolve_scopes(conn, [_record("running", "billing")])
        found = conflicts_with_running(conn, planned, running, [])
        assert found == (
            RunningConflict("new", "running", REASON_SHARED_NODE, "billing"),
        )

    def test_the_orientation_is_kept_whatever_the_ids_sort_as(self, conn: Any) -> None:
        planned = resolve_scopes(conn, [_record("z-new", "billing")])
        running = resolve_scopes(conn, [_record("a-running", "billing")])
        (conflict,) = conflicts_with_running(conn, planned, running, [])
        assert (conflict.planned, conflict.running) == ("z-new", "a-running")

    def test_disjoint_scopes_compare_independent(self, conn: Any) -> None:
        planned = resolve_scopes(conn, [_record("new", "billing")])
        running = resolve_scopes(conn, [_record("running", "shipping")])
        assert conflicts_with_running(conn, planned, running, []) == ()

    def test_a_running_bead_with_no_declaration_serialises_as_unknown(
        self, conn: Any
    ) -> None:
        """Unknown is not independent, for running work as for planned work."""
        planned = resolve_scopes(conn, [_record("new", "billing")])
        running = resolve_scopes(conn, [_record("running")])
        (conflict,) = conflicts_with_running(conn, planned, running, [])
        assert conflict.reason == REASON_UNRESOLVED_SCOPE

    def test_a_planned_bead_blocked_by_running_work_names_the_blocker(
        self, conn: Any
    ) -> None:
        records = [_record("new", "billing", ("running",)), _record("running", "shipping")]
        planned = resolve_scopes(conn, records[:1])
        running = resolve_scopes(conn, records[1:])
        (conflict,) = conflicts_with_running(conn, planned, running, records)
        assert conflict == RunningConflict(
            "new", "running", REASON_BLOCKED_BY_BEAD, "running"
        )


class TestThePlanCarriesTheComparison:
    def test_a_conflict_with_running_work_is_not_a_serialisation_within_the_plan(
        self, conn: Any
    ) -> None:
        plan = plan_waves(
            [_record("new", "billing")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "billing")],
        )
        assert plan.conflicts == ()
        assert [wave.beads for wave in plan.waves] == [("new",)]
        assert plan.running.conflicts == (
            RunningConflict("new", "running", REASON_SHARED_NODE, "billing"),
        )
        assert plan.running.compared == ("running",)

    def test_it_is_not_a_finding(self, conn: Any) -> None:
        """A serialisation is a decision the shape makes, not a defect of it."""
        plan = plan_waves(
            [_record("new", "billing")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "billing")],
        )
        assert not any(FINDING_RUNNING_NOT_COMPARED in f for f in plan.findings)

    def test_a_running_bead_with_no_record_is_a_finding(self, conn: Any) -> None:
        plan = plan_waves(
            [_record("new", "billing")], conn=conn, census=CENSUS, work_item="epic"
        )
        assert plan.running.not_compared == ("running",)
        assert any(
            f.startswith(FINDING_RUNNING_NOT_COMPARED) and "running" in f
            for f in plan.findings
        )

    def test_a_record_for_a_bead_outside_the_work_item_is_not_compared(
        self, conn: Any
    ) -> None:
        plan = plan_waves(
            [_record("new", "billing")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "shipping"), _record("elsewhere", "billing")],
        )
        assert plan.running.compared == ("running",)
        assert plan.running.conflicts == ()

    def test_a_plan_with_no_census_states_it_compared_no_running_work(
        self, conn: Any
    ) -> None:
        plan = plan_waves([_record("new", "billing")], conn=conn)
        assert not plan.running.derived
        assert running_findings(plan.running) == ()


class TestRunningWorkHoldsTheFirstWave:
    """BDL-UX #453 — a bead serialised against running work is not placed beside it.

    Measured at `2f99ca11`: `waves beadloom-3x0f beadloom-tek4` with `beadloom-m0eg`
    in progress printed `2 against 1 running bead(s)` and `Wave 1: beadloom-3x0f`,
    and the coordinator launched `3x0f` beside `m0eg`. The pair was compared — the
    same derivation and the same four questions as within a plan — but the shape
    was laid out from the plan's own conflicts only, so the running conflict moved
    no bead. A running bead is in progress NOW, which is what wave 1 means.
    """

    def test_a_bead_sharing_a_node_with_a_running_bead_is_placed_after_wave_one(
        self, conn: Any
    ) -> None:
        plan = plan_waves(
            [_record("new", "billing")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "billing")],
        )
        assert plan.running.conflicts == (
            RunningConflict("new", "running", REASON_SHARED_NODE, "billing"),
        )
        assert plan.wave_of("new") == RUNNING_WAVE + 1

    def test_a_bead_independent_of_the_running_one_stays_beside_it(
        self, conn: Any
    ) -> None:
        plan = plan_waves(
            [_record("new", "billing"), _record("free", "shipping")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "billing")],
        )
        assert plan.wave_of("free") == RUNNING_WAVE
        assert plan.wave_of("new") == RUNNING_WAVE + 1
        assert plan.conflicts == ()

    def test_the_pair_is_judged_the_same_in_the_plan_and_against_running_work(
        self, conn: Any
    ) -> None:
        """One derivation and one comparison: the same pair, the same reason and detail."""
        within = plan_waves(
            [_record("new", "billing"), _record("running", "billing")], conn=conn
        )
        beside = plan_waves(
            [_record("new", "billing")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "billing")],
        )
        (in_plan,) = within.conflicts
        (against_running,) = beside.running.conflicts
        assert (in_plan.reason, in_plan.detail) == (
            against_running.reason,
            against_running.detail,
        )
        assert within.wave_of("new") != within.wave_of("running")
        assert beside.wave_of("new") != RUNNING_WAVE

    def test_a_running_bead_with_no_declaration_holds_every_planned_bead_back(
        self, conn: Any
    ) -> None:
        """Unknown is not independent, so nothing of the plan starts beside it."""
        plan = plan_waves(
            [_record("new", "billing"), _record("free", "shipping")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running")],
        )
        assert plan.wave_of("new") == RUNNING_WAVE + 1
        assert plan.wave_of("free") == RUNNING_WAVE + 1

    def test_a_bead_the_running_one_blocks_starts_after_it(self, conn: Any) -> None:
        plan = plan_waves(
            [_record("new", "billing", ("running",))],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "shipping")],
        )
        assert plan.wave_of("new") == RUNNING_WAVE + 1

    def test_the_plans_own_serialisations_follow_the_held_back_bead(
        self, conn: Any
    ) -> None:
        """The measured plan (a): 3x0f behind m0eg, then tek4 behind 3x0f."""
        plan = plan_waves(
            [_record("a", "billing"), _record("b", "billing, shipping")],
            conn=conn,
            census=_census_with("running", ("a", "b")),
            work_item="epic",
            running=[_record("running", "billing")],
        )
        assert [(wave.index, wave.beads) for wave in plan.waves] == [
            (2, ("a",)),
            (3, ("b",)),
        ]
        assert plan.wave_count == 3

    def test_a_plan_no_running_bead_holds_back_is_numbered_as_before(
        self, conn: Any
    ) -> None:
        plan = plan_waves(
            [_record("new", "billing")],
            conn=conn,
            census=CENSUS,
            work_item="epic",
            running=[_record("running", "shipping")],
        )
        assert [(wave.index, wave.beads) for wave in plan.waves] == [(1, ("new",))]
        assert plan.wave_count == 1


class TestTheFirstWaveNamesTheRunningWork:
    def test_the_line_names_the_running_beads_compared(self) -> None:
        work = RunningWork(
            work_item="epic",
            in_progress=("r1", "r2"),
            compared=("r1", "r2"),
            conflicts=(RunningConflict("new", "r1", REASON_SHARED_NODE, "billing"),),
            reason="",
        )
        assert running_wave_line(work) == "  in progress, not in this plan: r1, r2"

    def test_no_line_when_running_work_holds_nothing_back(self) -> None:
        work = RunningWork(
            work_item="epic", in_progress=("r",), compared=("r",), reason=""
        )
        assert running_wave_line(work) is None


def _census_with(running: str, ready: tuple[str, ...]) -> TrackerCensus:
    """An epic holding *running* in progress and *ready* open beads."""
    return TrackerCensus(
        beads=(
            TrackerBead(bead_id="epic", status="open"),
            TrackerBead(bead_id=running, parent="epic", status=TRACKER_IN_PROGRESS),
            *(TrackerBead(bead_id=b, parent="epic", status="open") for b in ready),
        ),
        ready=("epic", *ready),
    )


class TestWhatTheComparisonSays:
    def test_the_summary_counts_conflicts_over_the_running_beads_compared(self) -> None:
        work = RunningWork(
            work_item="epic",
            in_progress=("r1", "r2"),
            compared=("r1", "r2"),
            conflicts=(RunningConflict("new", "r1", REASON_SHARED_NODE, "billing"),),
            reason="",
        )
        assert running_summary(work) == "1 against 2 running bead(s)"

    def test_the_summary_names_what_it_did_not_compare(self) -> None:
        work = RunningWork(
            work_item="epic", in_progress=("r1", "r2"), compared=("r1",), reason=""
        )
        assert running_summary(work) == "0 against 1 running bead(s) (1 not compared)"

    def test_an_underived_comparison_never_prints_a_count(self) -> None:
        assert running_summary(RunningWork()) == "running work not compared"

    def test_the_block_names_each_conflict_planned_bead_first(self) -> None:
        work = RunningWork(
            work_item="epic",
            in_progress=("running",),
            compared=("running",),
            conflicts=(RunningConflict("new", "running", REASON_SHARED_NODE, "billing"),),
            reason="",
        )
        block = "\n".join(running_lines(work))
        assert "1 in-progress bead(s) under epic and not in this plan: running" in block
        assert "Serialised against running work:" in block
        assert "new waits for running — shared_node: billing" in block

    def test_the_block_says_when_nothing_is_running(self) -> None:
        work = RunningWork(work_item="epic", reason="")
        block = "\n".join(running_lines(work))
        assert "no bead under epic is in progress outside this plan" in block

    def test_the_block_says_when_running_work_shares_nothing(self) -> None:
        work = RunningWork(
            work_item="epic", in_progress=("r",), compared=("r",), reason=""
        )
        assert "no bead of this plan conflicts with them" in "\n".join(
            running_lines(work)
        )

    def test_the_block_states_the_reason_nothing_was_compared(self) -> None:
        block = "\n".join(running_lines(RunningWork()))
        assert "NOT COMPARED" in block
        assert RUNNING_NO_WORK_ITEM in block

    def test_waits_for_names_the_running_beads_one_planned_bead_is_behind(self) -> None:
        work = RunningWork(
            work_item="epic",
            in_progress=("r1", "r2"),
            compared=("r1", "r2"),
            conflicts=(
                RunningConflict("new", "r2", REASON_SHARED_NODE, "billing"),
                RunningConflict("new", "r1", REASON_SHARED_NODE, "billing"),
            ),
            reason="",
        )
        assert work.waits_for("new") == ("r1", "r2")
        assert work.waits_for("other") == ()


class TestTheTrackerAnswerItIsReadFrom:
    def test_the_census_reader_keeps_bds_status(self) -> None:
        from beadloom.services.commands.waves import _census_beads

        rows = [
            {"id": "a", "status": "in_progress", "dependencies": []},
            {"id": "b", "dependencies": []},
        ]
        beads = _census_beads(json.dumps(rows))
        assert beads is not None
        assert [bead.status for bead in beads] == ["in_progress", None]

    def test_only_in_progress_beads_outside_the_plan_are_shown(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        from beadloom.services.commands.waves import _running_records

        shown: list[str] = []

        def fake(args: list[str], *, cwd: str | None = None) -> BdResult:
            shown.append(args[1])
            record = {"id": args[1], "title": "t", "description": "refs: billing"}
            return BdResult(returncode=0, stdout=json.dumps([record]), stderr="")

        monkeypatch.setattr("beadloom.services.bd_seam.run_bd", fake, raising=True)
        census = TrackerCensus(
            beads=(
                TrackerBead(bead_id="a", status=TRACKER_IN_PROGRESS),
                TrackerBead(bead_id="b", status=TRACKER_IN_PROGRESS),
                TrackerBead(bead_id="c", status="open"),
            ),
            ready=("c",),
        )
        records = _running_records(census, ("b",), tmp_path)
        assert shown == ["a"]
        assert [record.bead_id for record in records] == ["a"]

    def test_a_bead_the_tracker_cannot_show_is_left_out_rather_than_raised(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        from beadloom.services.commands.waves import _running_records

        def fake(args: list[str], *, cwd: str | None = None) -> BdResult:
            return BdResult(returncode=1, stdout="", stderr="no issue found")

        monkeypatch.setattr("beadloom.services.bd_seam.run_bd", fake, raising=True)
        census = TrackerCensus(
            beads=(TrackerBead(bead_id="a", status=TRACKER_IN_PROGRESS),), ready=()
        )
        assert _running_records(census, (), tmp_path) == []

    def test_bd_spells_the_status_the_way_this_comparison_reads_it(
        self, tmp_path: Path
    ) -> None:
        """The premise of the defect, read off a real tracker: a bead in progress
        carries `in_progress` in `bd list` and is absent from `bd ready`.

        The tracker is a throwaway rig rather than this repository's (BDL-074 A1):
        the claim is about how bd spells a status, and this repository's tracker
        made it depend on whether anything happened to be in progress here.
        """
        if shutil.which("bd") is None:
            pytest.skip("bd is not installed here; its answer cannot be observed")
        rig = _a_tracker_with_one_bead_in_progress(tmp_path)
        listed = subprocess.run(
            ["bd", "list", "--all", "--json"],  # noqa: S607
            cwd=rig,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        ready = subprocess.run(
            ["bd", "ready", "--json", "--limit", "0"],  # noqa: S607
            cwd=rig,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        if listed.returncode != 0 or ready.returncode != 0:
            pytest.skip("the tracker here did not answer")
        rows = json.loads(listed.stdout)
        assert all("status" in row for row in rows)
        running = {row["id"] for row in rows if row["status"] == TRACKER_IN_PROGRESS}
        ready_ids = {row["id"] for row in json.loads(ready.stdout)}
        assert running, "the rig holds a bead in progress, so an empty set is a defect"
        assert not running & ready_ids



def _a_tracker_with_one_bead_in_progress(tmp_path: Path) -> Path:
    """A fresh bd rig holding one bead in progress."""
    rig = a_bd_rig(tmp_path)
    bead = a_bead(rig, "one")
    if bd_in(rig, "update", bead, "--status", TRACKER_IN_PROGRESS).returncode != 0:
        pytest.skip("bd could not move the rig's bead to in progress")
    return rig
