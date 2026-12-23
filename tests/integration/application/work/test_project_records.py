"""Mandatory project record projections are repeatable, even after partial writes."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest
from tests.support.project_records import book, problem
from tests.support.transfer_authority import checkpoint, executor, prepared

from beadloom.application.work.project_model import Historical, Resolution
from beadloom.application.work.tracker import PartialOperationError, ProjectChange, TrackerError
from beadloom.application.work.transfer_model import Take

if TYPE_CHECKING:
    from pathlib import Path


def _setup(tmp_path: Path):
    project = prepared(tmp_path, issues=())
    log = book(project.rig)
    log.initialise("Owner's project principles.\n")
    project.records = log
    return project, log, project.rig.controls.root / "development"


def test_empty_initialisation_creates_no_fake_observation(tmp_path: Path) -> None:
    project, log, root = _setup(tmp_path)
    assert (
        (root / "ROADMAP.md").read_text(encoding="utf-8").startswith("Owner's project principles.")
    )
    assert (root / "Issues.md").is_file()
    assert list((root / "Issues").iterdir()) == []
    assert log.check().numbers == ()
    assert not (root / ".claude").exists()
    assert project.tracker.rows == []


def test_a_checkpoint_with_no_change_does_not_rewrite_any_project_record(tmp_path: Path) -> None:
    project, log, root = _setup(tmp_path)
    graph = project.activate()
    actor = executor(project, graph.tasks["dev"])
    base = project.rig.controls.binding.base
    actor.apply(actor.inspect(), Take(base), "claim")
    files = (root / "ROADMAP.md", root / "Issues.md")
    before = [p.stat().st_mtime_ns for p in files]
    actor.apply(actor.inspect(), checkpoint(base), "save")
    assert before == [p.stat().st_mtime_ns for p in files]
    assert log.check().numbers == ()
    roadmap = files[0].read_text(encoding="utf-8")
    assert "accurate-order-counts" in roadmap and "ORD-17" in roadmap
    assert "released" not in roadmap.lower()


def test_observation_survives_restart_and_an_updated_report_keeps_its_number(
    tmp_path: Path,
) -> None:
    project, log, root = _setup(tmp_path)
    graph = project.activate()
    actor = executor(project, graph.tasks["dev"])
    base = project.rig.controls.binding.base
    actor.apply(actor.inspect(), Take(base), "claim")
    report = replace(checkpoint(base), issues=(problem(),))
    view = actor.inspect()
    receipt = actor.apply(view, report, "save")
    assert actor.apply(view, report, "save") == receipt
    assert book(project.rig).check().numbers == (1,)
    path = root / "Issues/0001.md"
    assert path.read_text(encoding="utf-8").count("verified-regression") == 1
    assert "Issues/0001.md" in (root / "Issues.md").read_text(encoding="utf-8")
    assert "Issues/0001.md" in (root / "ROADMAP.md").read_text(encoding="utf-8")
    again = replace(report, previous=1, issues=(replace(problem(1), observed="Unclear result"),))
    actor.apply(actor.inspect(), again, "update")
    assert "Unclear result" in path.read_text(encoding="utf-8")
    assert log.check().numbers == (1,)
    assert log.check("ORD-17").blocking == (1,)
    with pytest.raises(TrackerError, match="unresolved_issues"):
        log.require_close("ORD-17", base)


def test_interruption_between_number_and_index_recovers_one_record(
    tmp_path: Path, monkeypatch
) -> None:
    project, log, root = _setup(tmp_path)
    graph = project.activate()
    actor = executor(project, graph.tasks["dev"])
    base = project.rig.controls.binding.base
    actor.apply(actor.inspect(), Take(base), "claim")
    write = log.write

    def fail(name, old, new):
        if name == "Issues.md":
            raise OSError("simulated write failure")
        write(name, old, new)

    with monkeypatch.context() as ctx:
        ctx.setattr(log, "write", fail)
        with pytest.raises(PartialOperationError):
            actor.apply(actor.inspect(), replace(checkpoint(base), issues=(problem(),)), "save")
    assert (root / "Issues/0001.md").is_file()
    assert "0001.md" not in (root / "Issues.md").read_text(encoding="utf-8")
    with pytest.raises(TrackerError):
        log.check()
    project.records = book(project.rig)
    renewed = executor(project, graph.tasks["dev"])
    renewed.retry_pending()
    assert len(project.tracker.comments(graph.tasks["dev"])) == 1
    assert log.check().numbers == (1,)
    assert (root / "Issues.md").read_text(encoding="utf-8").count("0001.md") == 1


@pytest.mark.parametrize("path", ["ROADMAP.md", "Issues.md", "Issues/0099.md"])
def test_an_unexplained_edit_blocks_before_assignment_creation(tmp_path: Path, path: str) -> None:
    project, _, root = _setup(tmp_path)
    (root / path).write_bytes(b"manual changes")
    with pytest.raises(TrackerError):
        project.activate()
    assert project.tracker.rows == []
    assert (root / path).read_bytes() == b"manual changes"


def test_historical_numbers_and_priorities_are_never_reset(tmp_path: Path) -> None:
    project = prepared(tmp_path)
    log = book(project.rig)
    log.initialise(
        "Roadmap prose\n",
        history=(
            Historical(42, "Earlier problem", "low", "closed", "Original evidence"),
            Historical(51, "Retired number", "low", "retired", "Reserved forever"),
        ),
    )
    project.records = log
    project.activate()
    change = ProjectChange("shop", "ORD-18", "delivery", (), "intake", observations=(problem(),))
    other = book(project.rig, "ORD-18")
    other.intake("observation", change)
    other.intake("observation", change)
    assert log.check().numbers == (42, 51, 52)
    assert log.check("ORD-17").blocking == ()
    assert "Original evidence" in (
        project.rig.controls.root / "development/Issues/0042.md"
    ).read_text(encoding="utf-8")
    assert len(project.tracker.rows) == 4


def test_a_fix_requires_verified_evidence_for_this_candidate(tmp_path: Path) -> None:
    project, log, root = _setup(tmp_path)
    project.activate()
    log.intake(
        "notice",
        ProjectChange(
            "shop", "ORD-17", "accurate-order-counts", (), "intake", observations=(problem(),)
        ),
    )
    change = Resolution(
        number=1,
        status="fixed",
        reason="Count refunds",
        owner="reviewer",
        evidence="untrusted",
        candidate=project.rig.controls.binding.base,
    )
    with pytest.raises(TrackerError):
        log.decide("bad", change)
    assert log.check("ORD-17").blocking == (1,)
    log.decide("good", replace(change, evidence="verified-fix"))
    log.require_close("ORD-17", change.candidate)
    with pytest.raises(TrackerError):
        log.require_close("ORD-17", "git:" + "b" * 40)
    log.decide("regression", replace(change, status="reopened", evidence="verified-regression"))
    assert log.check("ORD-17").blocking == (1,)
    body = (root / "Issues/0001.md").read_text(encoding="utf-8")
    assert "verified-fix" in body and "reopened" in body


def _notice(*issues):
    return ProjectChange(
        "shop", "ORD-17", "accurate-order-counts", (), "intake", observations=issues
    )


def test_unrecorded_finding_cannot_be_hidden_with_an_empty_checkpoint(tmp_path: Path) -> None:
    project, log, _ = _setup(tmp_path)
    actor = executor(project, project.activate().tasks["dev"])
    base = project.rig.controls.binding.base
    actor.apply(actor.inspect(), Take(base), "claim")
    log.findings = lambda key, candidate: frozenset({"verified-regression"})
    with pytest.raises(TrackerError, match="missing_finding"):
        actor.apply(actor.inspect(), checkpoint(base), "save")
    assert not project.tracker.comments(actor.task)
    with pytest.raises(TrackerError, match="missing_finding"):
        log.require_close("ORD-17", base)
    actor.apply(actor.inspect(), replace(checkpoint(base), issues=(problem(),)), "corrected")
    log.findings = lambda key, candidate: None
    with pytest.raises(TrackerError, match="findings_unavailable"):
        actor.apply(actor.inspect(), checkpoint(base, previous=1), "again")


def test_missing_collection_or_changed_priority_blocks_closure(tmp_path: Path) -> None:
    project, log, root = _setup(tmp_path)
    project.activate()
    changed = book(project.rig)
    changed.outcomes = (replace(changed.outcomes[0], priority="P2"), *changed.outcomes[1:])
    with pytest.raises(TrackerError, match="outcome_conflict"):
        changed.check()
    (root / "Issues").rmdir()
    with pytest.raises(TrackerError, match="missing_collection"):
        log.require_close("ORD-17", project.rig.controls.binding.base)


def test_matching_and_deferral_require_explicit_decisions(tmp_path: Path) -> None:
    project, log, root = _setup(tmp_path)
    project.activate()
    base = project.rig.controls.binding.base
    log.intake("notice", _notice(problem()))
    with pytest.raises(TrackerError, match="explicit_match_required"):
        log.intake("new", _notice(problem()))
    with pytest.raises(TrackerError, match="intent_mismatch"):
        log.intake("notice", _notice(problem(1)))
    log.intake(
        "other", _notice(replace(problem(), summary="Incorrect totals", evidence_id="verified-2"))
    )
    decision = Resolution(
        1, "duplicate", "Same inputs", "reviewer", "verified-match", base, duplicate_of=2
    )
    log.decide("match", decision)
    assert log.check().blocking == (1, 2)
    with pytest.raises(TrackerError, match="invalid_duplicate"):
        log.decide("cycle", replace(decision, number=2, duplicate_of=1))
    defer = Resolution(2, "deferred", "Pending owner data", "owner", "verified-delay", base)
    with pytest.raises(TrackerError, match="invalid_disposition"):
        log.decide("delay", defer)
    log.decide("approved", replace(defer, revisit="New data available"))
    log.require_close("ORD-17", base)
    log.verify = lambda decision: False
    with pytest.raises(TrackerError, match="unverified_disposition"):
        log.require_close("ORD-17", base)
    assert "New data available" in (root / "Issues/0002.md").read_text(encoding="utf-8")


def test_new_project_observation_invalidates_an_earlier_read_ticket(tmp_path: Path) -> None:
    project, log, _ = _setup(tmp_path)
    actor = executor(project, project.activate().tasks["dev"])
    base = project.rig.controls.binding.base
    actor.apply(actor.inspect(), Take(base), "claim")
    view = actor.inspect()
    log.intake("notification", _notice(problem()))
    with pytest.raises(TrackerError, match="stale_context"):
        actor.apply(view, checkpoint(base), "old")
    assert not project.tracker.comments(actor.task)
    actor.apply(actor.inspect(), checkpoint(base), "fresh")
    old = actor.reader()
    assert old.load().unresolved_issues == (1,)
    log.decide("corrected", Resolution(1, "fixed", "Recount", "reviewer", "verified-fix", base))
    assert old.current() is None
    assert actor.reader().load().unresolved_issues == ()


def test_preserve_owner_prose_but_refuse_to_replace_a_different_preimage(tmp_path: Path) -> None:
    fixture = prepared(tmp_path, issues=())
    log = book(fixture.rig)
    path = fixture.rig.controls.root / "development/ROADMAP.md"
    path.parent.mkdir()
    original = "Стратегия владельца.\n"
    path.write_text(original, encoding="utf-8")
    with pytest.raises(TrackerError):
        log.initialise("Different")
    assert path.read_text(encoding="utf-8") == original
    log.initialise(original)
    log.initialise(original)
    assert path.read_text(encoding="utf-8").startswith(original)


def test_intake_does_not_imply_permission_or_a_new_task(tmp_path: Path) -> None:
    project, log, _ = _setup(tmp_path)
    log.permit = lambda action, key: False
    with pytest.raises(TrackerError, match="not_authorised"):
        log.intake("unauthorised", _notice(problem()))
    with pytest.raises(TrackerError, match="unverified_observation"):
        book(project.rig).intake("invented", _notice(replace(problem(), evidence_id="unknown")))
    with pytest.raises(TrackerError, match="not_authorised"):
        book(project.rig).intake("other", replace(_notice(problem()), key="ORD-18"))
    assert log.check().numbers == ()
    assert not project.tracker.read()


@pytest.mark.parametrize("kind", ["task", "feature"])
def test_both_routes_require_an_approved_outcome(tmp_path: Path, kind: str) -> None:
    fixture = prepared(tmp_path, kind, issues=())
    log = book(fixture.rig)
    log.outcomes = log.outcomes[1:]
    log.initialise()
    fixture.records = log
    with pytest.raises(TrackerError, match="outcome_conflict"):
        fixture.activate()
    assert not fixture.tracker.read()


def test_unrelated_open_issue_does_not_block_work(tmp_path: Path) -> None:
    project, log, _ = _setup(tmp_path)
    project.activate()
    other = book(project.rig, "ORD-18")
    other.intake("other", replace(_notice(problem()), key="ORD-18", outcome="delivery"))
    assert log.check().blocking == (1,)
    log.require_close("ORD-17", project.rig.controls.binding.base)


def test_project_cannot_close_while_the_tracker_checkpoint_is_pending(tmp_path: Path) -> None:
    project, log, _ = _setup(tmp_path)
    actor = executor(project, project.activate().tasks["dev"])
    base = project.rig.controls.binding.base
    actor.apply(actor.inspect(), Take(base), "claim")
    project.tracker.lose_after = "comment"
    with pytest.raises(PartialOperationError):
        actor.apply(actor.inspect(), checkpoint(base), "save")
    with pytest.raises(TrackerError, match="item_busy"):
        log.require_close("ORD-17", base)
    actor.retry_pending()
    log.require_close("ORD-17", base)


def test_a_late_creator_cannot_be_replaced_by_a_pending_document(tmp_path, monkeypatch):
    from beadloom.application.work import projection

    path = tmp_path / "ROADMAP.md"
    original = projection._install_new

    def race(staged, target):
        target.write_bytes(b"Author's own text")
        original(staged, target)

    monkeypatch.setattr(projection, "_install_new", race)
    with pytest.raises(FileExistsError):
        projection.publish_exact(path, None, b"Managed copy")
    assert path.read_bytes() == b"Author's own text"
    assert list(tmp_path.iterdir()) == [path]


def test_an_external_link_cannot_be_mistaken_for_a_publication(tmp_path):
    from beadloom.application.work.projection import publish_exact, read_exact

    path = tmp_path / "BRIEF.md"
    other = tmp_path / "outside"
    other.write_bytes(b"Original")
    path.hardlink_to(other)
    with pytest.raises(TrackerError, match="document_conflict"):
        read_exact(path)
    with pytest.raises(TrackerError, match="document_conflict"):
        publish_exact(path, b"Original", b"Replacement")
    assert path.samefile(other) and path.stat().st_nlink == 2
    assert other.read_bytes() == b"Original"


@pytest.mark.parametrize(
    ("status", "numbers", "error"),
    [("retired", (42,), "unknown_issue"), ("open", (), "unlinked_observations")],
)
def test_archived_links_do_not_relax_current_obligations(tmp_path, status, numbers, error):
    project = prepared(tmp_path, issues=numbers)
    project.records = book(project.rig)
    project.records.initialise(
        history=(Historical(42, "Carried over", "low", status, "Record", ("ORD-17",)),)
    )
    with pytest.raises(TrackerError, match=error):
        project.activate()
    assert not project.tracker.rows
