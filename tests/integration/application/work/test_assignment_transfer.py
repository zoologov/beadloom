"""Authority-side claim and checkpoint recovery with disposable independent callers."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest
from tests.support.transfer_authority import Workspaces, checkpoint, executor, prepared

from beadloom.application.work.inspection import Selection, inspect_work
from beadloom.application.work.tracker import PartialOperationError, TrackerError
from beadloom.application.work.transfer_model import Accept, Offer, Take, Withdraw
from beadloom.infrastructure.work_host.journal import JournalError

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def work(tmp_path: Path):
    fixture = prepared(tmp_path)
    graph = fixture.activate()
    task = graph.tasks["dev"]
    rooms = Workspaces()
    first = executor(fixture, task, workspaces=rooms)
    return fixture, task, rooms, first, fixture.rig.controls.binding.base


def test_one_task_survives_the_offer_and_change_of_principal(work) -> None:
    fixture, task, rooms, first, base = work
    claim = first.apply(first.inspect(), Take(base), "take")
    assert claim.claim_version == 1
    old = first.inspect()
    offer = first.apply(old, checkpoint(base, "dev-B"), "checkpoint")
    assert offer.checkpoint == 1
    assert fixture.tracker.rows[0]["assignee"] == "dev-A"
    assert len(rooms.frozen) == 1
    assert not first.inspect().actions
    receiver = executor(fixture, task, name="dev-B", generation="lease-B", workspaces=rooms)
    view = receiver.inspect()
    assert view.actions == ("accept",)
    assert view.owner == "dev-A" and view.offered_to == "dev-B"
    snapshot = inspect_work(
        fixture.rig.controls.root, Selection(task=task), reader=receiver.reader()
    )
    assert snapshot["trust"] == "confirmed_read"
    assert snapshot["decisions"][0]["id"] == "D1"
    assert snapshot["evidence"][0]["actual"] == "3"
    assert "Added failing test" in str(snapshot["checkpoint"])
    assert snapshot["next"] == ["Reproduce the failure."]
    accepted = receiver.apply(view, Accept(1, base), "accept")
    assert accepted.owner == "dev-B" and accepted.claim_version == 2
    assert receiver.apply(view, Accept(1, base), "accept") == accepted
    assert fixture.tracker.events.count("accept") == 1
    with pytest.raises((TrackerError, JournalError)):
        first.apply(old, checkpoint(base), "old")
    assert fixture.tracker.rows[0]["assignee"] == "dev-B"
    assert len(fixture.tracker.comments(task)) == 1
    fresh = executor(fixture, task, name="dev-B", generation="lease-B", claim=2, workspaces=rooms)
    assert "checkpoint" in fresh.inspect().actions


def test_blocked_and_unclaimed_assignments_cannot_save_work(work) -> None:
    fixture, _task, rooms, first, base = work
    blocked = executor(fixture, "shop-2", name="test", role="test", workspaces=rooms)
    with pytest.raises(TrackerError):
        blocked.apply(blocked.inspect(), Take(base), "blocked")
    with pytest.raises(TrackerError):
        first.apply(first.inspect(), checkpoint(base), "unclaimed")
    assert fixture.tracker.events == ["allocate"]


def test_a_lost_claim_response_is_verified_instead_of_reclaimed(work) -> None:
    fixture, task, rooms, first, base = work
    fixture.tracker.lose_after = "claim"
    with pytest.raises(PartialOperationError):
        first.apply(first.inspect(), Take(base), "take")
    restarted = executor(fixture, task, workspaces=rooms)
    view = restarted.inspect()
    assert view.pending == "take"
    receipt = restarted.apply(view, Take(base), "take")
    assert receipt.owner == "dev-A"
    assert fixture.tracker.events.count("claim") == 1


@pytest.mark.parametrize("failure", ["comment", "project_records"])
def test_a_partial_checkpoint_blocks_transfer_and_repairs_only_missing_effects(
    work, failure: str
) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    if failure == "comment":
        fixture.tracker.lose_after = "comment"
    else:
        fixture.records.fail = True
    body = checkpoint(base, "dev-B")
    with pytest.raises(PartialOperationError) as err:
        first.apply(first.inspect(), body, "save")
    assert err.value.request_id == "save" and "active" in err.value.missing
    assert len(fixture.tracker.comments(task)) == 1
    assert first.inspect().checkpoint == 0
    with pytest.raises((JournalError, TrackerError)):
        executor(fixture, task, name="dev-B", workspaces=rooms).inspect()
    fixture.records.fail = False
    fresh = executor(fixture, task, workspaces=rooms)
    fresh.apply(fresh.inspect(), body, "save")
    assert len(fixture.tracker.comments(task)) == 1
    active = (fixture.folder / "ACTIVE.md").read_text(encoding="utf-8")
    assert active.count("Added failing test") == 1
    assert active.count(f"| `{task}` | in progress |") == 1


def test_unrelated_edits_to_active_require_reconciliation(work) -> None:
    fixture, task, _rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    path = fixture.folder / "ACTIVE.md"
    original = path.read_bytes()
    view = first.inspect()
    path.write_bytes(original + b"human edit")
    with pytest.raises(TrackerError, match="document_conflict"):
        first.apply(view, checkpoint(base), "checkpoint")
    assert path.read_bytes() == original + b"human edit"
    assert not fixture.tracker.comments(task)


def test_a_withdrawal_requires_a_fresh_lease_and_fences_the_offer(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    first.apply(first.inspect(), checkpoint(base), "save")
    first.apply(first.inspect(), Offer(1, "dev-B"), "offer")
    other = executor(fixture, task, name="dev-B", generation="lease-B", workspaces=rooms)
    offered = other.inspect()
    with pytest.raises(TrackerError):
        first.apply(first.inspect(), Withdraw(1, "Cancelled"), "old-lease")
    restored = executor(fixture, task, generation="fresh-A", workspaces=rooms)
    receipt = restored.apply(restored.inspect(), Withdraw(1, "Cancelled"), "withdraw")
    assert receipt.owner == "dev-A" and receipt.claim_version == 2
    with pytest.raises((TrackerError, JournalError)):
        other.apply(offered, Accept(1, base), "stale")
    assert fixture.tracker.rows[0]["assignee"] == "dev-A"


def test_only_one_actor_can_consume_an_offer_under_contention(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    first.apply(first.inspect(), checkpoint(base, "dev-B"), "save")
    sessions = [
        executor(fixture, task, name="dev-B", generation=f"lease-{i}", workspaces=rooms)
        for i in range(2)
    ]
    views = [s.inspect() for s in sessions]

    def race(i: int) -> bool:
        try:
            sessions[i].apply(views[i], Accept(1, base), f"consume-{i}")
        except (JournalError, TrackerError):
            return False
        return True

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(race, [0, 1])) == [False, True]
    assert fixture.tracker.events.count("accept") == 1


def test_reassignment_after_lost_response_is_not_repeated(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    first.apply(first.inspect(), checkpoint(base, "dev-B"), "save")
    fixture.tracker.lose_after = "accept"
    receiver = executor(fixture, task, name="dev-B", generation="lease-B", workspaces=rooms)
    with pytest.raises(PartialOperationError):
        receiver.apply(receiver.inspect(), Accept(1, base), "receive")
    restarted = executor(fixture, task, name="dev-B", generation="lease-B", workspaces=rooms)
    assert restarted.apply(restarted.inspect(), Accept(1, base), "receive").claim_version == 2
    assert fixture.tracker.events.count("accept") == 1


def test_a_forged_context_or_modified_retry_has_no_effect(work) -> None:
    fixture, _task, _rooms, first, base = work
    view = first.inspect()
    with pytest.raises(TrackerError, match="stale_context"):
        first.apply(replace(view, context_receipt="forged"), Take(base), "take")
    first.apply(view, Take(base), "take")
    with pytest.raises(JournalError, match="intent_mismatch"):
        first.apply(view, Take("git:" + "b" * 40), "take")
    assert fixture.tracker.events.count("claim") == 1


def test_an_unreachable_candidate_or_missing_freeze_receipt_never_transfers(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    first.apply(first.inspect(), checkpoint(base, "dev-B"), "save")
    receiver = executor(fixture, task, name="dev-B", generation="lease-B", workspaces=rooms)
    other = executor(fixture, task, name="dev-C", generation="lease-C", workspaces=rooms)
    with pytest.raises(TrackerError):
        other.inspect()
    for missing in ("available", "candidate_ok"):
        setattr(rooms, missing, False)
        with pytest.raises(TrackerError):
            receiver.apply(receiver.inspect(), Accept(1, base), "accept")
        setattr(rooms, missing, True)
    assert fixture.tracker.rows[0]["assignee"] == "dev-A"


def test_a_changed_checkout_or_missing_tracker_blocks_the_read_channel(work) -> None:
    fixture, task, _rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    first.apply(first.inspect(), checkpoint(base), "save")
    fixture.tracker.unavailable = True
    with pytest.raises(TrackerError):
        first.inspect()
    fixture.tracker.unavailable = False
    fixture.tracker.rows[0]["assignee"] = "intruder"
    with pytest.raises(TrackerError):
        first.inspect()
    assert not fixture.tracker.comments(task)[1:]


def test_copied_records_from_another_tracker_do_not_confer_ownership(work) -> None:
    import copy

    fixture, task, rooms, _, base = work
    other = copy.deepcopy(fixture.tracker)
    other.identity = "a disconnected tracker"
    clone = executor(
        fixture, task, workspaces=rooms, ports=replace(fixture.ports(), tracker=other)
    )
    with pytest.raises(TrackerError, match="binding_mismatch"):
        clone.apply(clone.inspect(), Take(base), "mine")
    assert other.events == ["allocate"]


def test_a_declared_graph_that_changes_during_a_live_claim_is_not_ignored(work) -> None:
    fixture, _, _, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    fixture.tracker.rows[1]["dependencies"] = []
    with pytest.raises(TrackerError, match="assignment_changed"):
        first.inspect()


def test_reuse_of_a_retired_claim_cannot_advance_the_new_owner(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    first.apply(first.inspect(), checkpoint(base, "dev-B"), "save")
    recipient = executor(fixture, task, name="dev-B", generation="open-B", workspaces=rooms)
    recipient.apply(recipient.inspect(), Accept(1, base), "accept")
    with pytest.raises(TrackerError):
        first.inspect()
    with pytest.raises(TrackerError):
        recipient.inspect()


def test_changed_payload_after_a_partial_comment_cannot_overwrite_the_first(work) -> None:
    fixture, task, _, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    fixture.tracker.lose_after = "comment"
    with pytest.raises(PartialOperationError):
        first.apply(first.inspect(), checkpoint(base), "save")
    with pytest.raises(JournalError, match="intent_mismatch"):
        first.apply(first.inspect(), replace(checkpoint(base), done=("other",)), "save")
    assert len(fixture.tracker.comments(task)) == 1


def test_one_durable_seal_and_a_new_git_commit_survive_a_process_restart(tmp_path: Path) -> None:
    from tests.support.committed_project import git

    from beadloom.application.work.authority import Evidence
    from beadloom.application.work.git_handoff import GitWorkspaces, Measurements

    fixture = prepared(tmp_path, versioned=True)
    graph = fixture.activate()
    task = graph.tasks["dev"]
    root = fixture.rig.controls.root
    base = fixture.rig.controls.binding.base
    actor = fixture.rig.controls.binding
    retired = []

    def measure(binding, revision, paths):
        evidence = Evidence(
            reference="run-1",
            check="regression",
            candidate=revision,
            policy=actor.policy,
            environment="CPython",
            command="test_orders",
            scope="orders",
            outcome="failed",
            expected="2",
            actual="3",
        )
        return Measurements((evidence,), (("suite", "blocked"),), ("dev-A",))

    def terminate(token, seal):
        retired.append(seal.lease)
        return "retirement-confirmed"

    def channel():
        return GitWorkspaces(fixture.rig.journal, measure, terminate)

    first = executor(fixture, task, workspaces=channel())
    first.apply(first.inspect(), Take(base), "take")
    (root / "tests").mkdir()
    (root / "tests/test_orders.py").write_text("assert 3 == 2\n", encoding="utf-8")
    git(root, "add", "--", "tests/test_orders.py")
    git(
        root,
        "-c",
        "user.name=Dev",
        "-c",
        "user.email=dev@example.invalid",
        "commit",
        "-qm",
        "candidate",
    )
    candidate = "git:" + git(root, "rev-parse", "HEAD")
    first.apply(first.inspect(), checkpoint(candidate, "dev-B"), "save")
    receiver = executor(
        fixture,
        task,
        name="dev-B",
        candidate=candidate,
        generation="lease-B",
        workspaces=channel(),
    )
    view = receiver.inspect()
    read = inspect_work(root, Selection(task=task), reader=receiver.reader())
    assert read["candidate"] == candidate
    assert read["changed_paths"] == ["tests/test_orders.py"]
    assert retired == ["lease-A"]
    path = root / "tests/test_orders.py"
    path.write_text("local work\n", encoding="utf-8")
    with pytest.raises(TrackerError, match="candidate_unavailable"):
        receiver.apply(view, Accept(1, candidate), "accept")
    assert path.read_bytes() == b"local work\n"
    assert fixture.tracker.rows[0]["assignee"] == "dev-A"
    path.write_text("assert 3 == 2\n", encoding="utf-8")
    assert receiver.apply(view, Accept(1, candidate), "accept").owner == "dev-B"


def test_the_journal_recovers_the_exact_pending_command_by_task_only(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "first")
    fixture.tracker.lose_after = "comment"
    with pytest.raises(PartialOperationError):
        first.apply(first.inspect(), checkpoint(base, "dev-B"), "save")
    other = executor(fixture, task, name="dev-C", workspaces=rooms)
    with pytest.raises(TrackerError):
        other.retry_pending()
    restarted = executor(fixture, task, workspaces=rooms)
    receipt = restarted.retry_pending()
    assert (receipt.request_id, receipt.checkpoint, receipt.offered_to) == ("save", 1, "dev-B")
    assert len(fixture.tracker.comments(task)) == 1
    with pytest.raises(TrackerError, match="no_pending"):
        restarted.retry_pending()


def test_invalid_issue_status_cannot_be_written_as_evidence(work) -> None:
    from beadloom.application.work.transfer_model import Issue

    fixture, task, _, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    bad = Issue("Problem", "API", "1", "2", "wrong", "unknown", "e-1")
    with pytest.raises(TrackerError, match="invalid_observation"):
        first.apply(first.inspect(), replace(checkpoint(base), issues=(bad,)), "save")
    assert fixture.tracker.comments(task) == ()


def test_repeated_delivery_does_not_publish_after_external_comment_edit(work) -> None:
    fixture, task, _, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    fixture.tracker.lose_after = "comment"
    with pytest.raises(PartialOperationError):
        first.apply(first.inspect(), checkpoint(base), "save")
    fixture.tracker.rows[0]["messages"][0] += "edited"
    with pytest.raises(PartialOperationError):
        first.apply(first.inspect(), checkpoint(base), "save")
    assert len(fixture.tracker.comments(task)) == 1
    assert first.inspect().checkpoint == 0


def test_loss_of_the_active_projection_after_writing_repairs_only_the_receipt(
    work, monkeypatch
) -> None:
    from beadloom.application.work.projection import WorkingFiles

    fixture, task, _, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    publish = WorkingFiles.publish

    def fail_after(self, *args, **kwargs):
        publish(self, *args, **kwargs)
        raise OSError("simulated loss")

    with monkeypatch.context() as context:
        context.setattr(WorkingFiles, "publish", fail_after)
        with pytest.raises(PartialOperationError):
            first.apply(first.inspect(), checkpoint(base), "save")
    path = fixture.folder / "ACTIVE.md"
    already = path.stat().st_mtime_ns
    assert first.retry_pending().checkpoint == 1
    assert path.stat().st_mtime_ns == already and len(fixture.tracker.comments(task)) == 1


def test_ownership_is_rechecked_after_an_external_proof_before_commenting(work) -> None:
    from dataclasses import replace

    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "claim")

    def settled(_):
        fixture.tracker.rows[0]["assignee"] = "other"
        return True

    caller = executor(
        fixture, task, workspaces=rooms, ports=replace(fixture.ports(), settled=settled)
    )
    with pytest.raises(TrackerError):
        caller.apply(caller.inspect(), checkpoint(base), "changed")
    assert not fixture.tracker.comments(task)


def test_expired_grant_or_missing_evidence_cannot_publish_a_checkpoint(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    stale = replace(first.inspect(), context_receipt="0.old")
    with pytest.raises(TrackerError):
        first.apply(stale, checkpoint(base), "stale")
    rooms.candidate_ok = False
    with pytest.raises(TrackerError, match="candidate_unavailable"):
        first.apply(first.inspect(), checkpoint(base), "missing")
    assert not fixture.tracker.comments(task)


def test_a_checkpoint_cannot_be_offered_with_invalid_check_evidence(work) -> None:
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "claim")
    measure = rooms.verify
    rooms.verify = lambda *args: replace(measure(*args), pending=(), evidence=())
    with pytest.raises(TrackerError, match="incomplete_evidence"):
        first.apply(first.inspect(), checkpoint(base, "dev-B"), "empty")
    assert not fixture.tracker.comments(task)


def test_a_sealed_checkpoint_still_needs_protection_before_projecting_active(
    tmp_path, monkeypatch
):
    from tests.support.role_authority import Scenario

    from beadloom.application.work.leases import LeaseRegistry
    from beadloom.application.work.transfer import Transfers
    from beadloom.infrastructure.work_host.journal import Operations

    s = Scenario(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: "dev")
    grant = registry.issue(s.controls("dev").binding)
    controls = s.controls("dev", lease=grant.generation)
    lost = False
    original = s.rooms.freeze

    def seal(token, frozen):
        registry.revoke(grant, lambda _: True)
        original(token, frozen)

    s.rooms.freeze = seal
    channel = replace(
        controls,
        current=lambda: registry.current(grant),
        integration=lambda: None if lost else controls.integration(),
    )
    actor = Transfers(s.rig.journal, channel, s.ports(), s.rooms)
    actor.apply(actor.inspect(), Take(s.revision), "claim")
    confirm = Operations.confirm

    def disconnected(tx, request_id, step, proof):
        nonlocal lost
        confirm(tx, request_id, step, proof)
        if request_id == "offered" and step == "records":
            assert registry.current(grant) is None
            lost = True

    with monkeypatch.context() as patch:
        patch.setattr(Operations, "confirm", disconnected)
        with pytest.raises(PartialOperationError) as err:
            actor.apply(actor.inspect(), checkpoint(s.revision, "receiver"), "offered")
    assert err.value.missing == ("active",)
    assert "freeze" in err.value.verified and len(s.rooms.frozen) == 1
    assert b"transfer pending" not in (s.project.folder / "ACTIVE.md").read_bytes()
    with pytest.raises(TrackerError, match="stale_binding"):
        actor.retry_pending()
    fresh = registry.issue(grant)
    restored = replace(
        s.controls("dev", lease=fresh.generation), current=lambda: registry.current(fresh)
    )
    writer = Transfers(s.rig.journal, restored, s.ports(), s.rooms)
    assert writer.retry_pending().offered_to == "receiver"
    assert b"transfer pending" in (s.project.folder / "ACTIVE.md").read_bytes()
    assert len(s.rooms.frozen) == len(s.project.tracker.comments(s.ids["dev"])) == 1
    assert registry.current(grant) is None


def test_confirmed_checkpoint_survives_more_than_one_mib_of_notes(work) -> None:
    fixture, task, _, actor, base = work
    actor.apply(actor.inspect(), Take(base), "take")
    for previous in range(2):
        save = replace(checkpoint(base, previous=previous), done=("a" * 530_000,))
        actor.apply(actor.inspect(), save, f"save-{previous}")
    assert (fixture.folder / "ACTIVE.md").stat().st_size > 1_048_576
    actor.apply(actor.inspect(), checkpoint(base, previous=2), "last")
    view = inspect_work(fixture.rig.controls.root, Selection(task=task), reader=actor.reader())
    assert view["trust"] == "confirmed_read"
    assert view["checkpoint"]["number"] == 3


@pytest.mark.parametrize("conflict", [False, True])
def test_checkpoint_comment_arriving_during_settlement_is_never_repeated(work, conflict):
    from beadloom.application.work.transitions import comment

    fixture, task, rooms, actor, base = work
    actor.apply(actor.inspect(), Take(base), "take")
    save = checkpoint(base)
    fixture.settled = False
    with pytest.raises(PartialOperationError):
        actor.apply(actor.inspect(), save, "save")
    assert not fixture.tracker.comments(task)

    def settle(token):
        if not fixture.tracker.comments(task):
            fixture.tracker.comment(task, comment(save, token) + (" changed" if conflict else ""))
        return True

    fresh = executor(
        fixture, task, workspaces=rooms, ports=replace(fixture.ports(), settled=settle)
    )
    if conflict:
        with pytest.raises(PartialOperationError) as error:
            fresh.retry_pending()
        assert str(error.value.__cause__) == "comment_conflict"
        assert fresh.inspect().checkpoint == 0
    else:
        view = fresh.inspect()
        receipt = fresh.retry_pending()
        assert receipt.checkpoint == 1
        assert fresh.apply(view, save, "save") == receipt
    assert fixture.tracker.events.count("comment") == 1


def test_checkpoint_uses_the_complete_serialisation_at_the_comment_boundary():
    from dataclasses import asdict

    from beadloom.application.work.plan_model import canonical
    from beadloom.application.work.projection import digest
    from beadloom.application.work.transitions import comment

    token = "b" * 64
    header = f"CHECKPOINT 1 [flow:{token}] "
    save = replace(checkpoint("git:" + "a" * 40), done=("январь",))
    space = 65_535 - len(comment(save, token).encode())
    exact = replace(save, next_action=save.next_action + "x" * space)
    assert comment(exact, token) == header + canonical(asdict(exact))
    larger = replace(exact, next_action=exact.next_action + "x")
    assert comment(larger, token) == header + digest(canonical(asdict(larger)).encode())


@pytest.mark.parametrize("action", ["claim", "comment"])
def test_no_tracker_mutation_when_grant_lapses_while_waiting(work, action):
    fixture, task, rooms, first, base = work
    if action == "comment":
        first.apply(first.inspect(), Take(base), "take")

    def settled(_):
        rooms.candidate_ok = False
        return True

    caller = executor(
        fixture, task, workspaces=rooms, ports=replace(fixture.ports(), settled=settled)
    )
    before = list(fixture.tracker.events)
    command = Take(base) if action == "claim" else checkpoint(base)
    with pytest.raises(TrackerError):
        caller.apply(caller.inspect(), command, "interrupted")
    assert fixture.tracker.events == before
    assert not fixture.tracker.comments(task)


@pytest.mark.parametrize(
    ("delay", "reason"), [(0, "stale_context"), (100, "stale_context"), (0, "not_authorised")]
)
def test_checkpoint_expires_during_final_candidate_read(tmp_path, monkeypatch, delay, reason):
    from tests.support.role_authority import Scenario
    from tests.support.work_protocol import role_host

    s = Scenario(tmp_path)
    s.take("dev")
    # Keep every control live beyond both the client and the native receipt.
    for name in ("transitions", "integration", "isolation"):
        proof = getattr(s.rig.controls, name)
        setattr(
            s.rig.controls,
            name,
            replace(proof, observation=replace(proof.observation, expires_at=900)),
        )
    host = role_host(s, "dev")
    now = host.controls.clock()
    waiting = False

    def settled(_):
        nonlocal waiting
        waiting = True
        return True

    verify = s.rooms.verify

    def slow_candidate(*args):
        nonlocal now
        if waiting:
            if reason == "not_authorised":
                s.denied.add("checkpoint")
            else:
                now = expiry
        return verify(*args)

    root = s.rig.controls.root
    task = s.ids["dev"]
    host = replace(
        host,
        controls=replace(host.controls, clock=lambda: now),
        ports=replace(host.ports, settled=settled),
    )
    view = host.inspect(root, Selection(task=task))
    expiry = int(view["context_receipt"].partition(".")[0])
    command = dict(
        view["requests"]["checkpoint"],
        request_id="save",
        input=dict(
            candidate=s.revision,
            previous=1,
            done=["Rechecked"],
            decisions=["D1"],
            questions=[],
            blockers=[],
            issues=[],
            next_action="Verify the next role",
        ),
    )
    now += delay  # The host may issue its internal receipt later than the client's.
    monkeypatch.setattr(s.rooms, "verify", slow_candidate)
    before = list(s.project.tracker.events)
    active = s.project.folder / "ACTIVE.md"
    image = active.read_bytes()
    with pytest.raises(PartialOperationError) as error:
        host.apply(root, command)
    assert str(error.value.__cause__) == reason
    if reason == "not_authorised":
        s.denied.remove("checkpoint")
        waiting = False
        monkeypatch.setattr(s.rooms, "verify", verify)
    else:
        assert now == expiry
    assert s.project.tracker.events == before
    assert active.read_bytes() == image
    fresh = host.inspect(root, Selection(task=task))["requests"]["checkpoint"]
    assert host.apply(root, fresh)["checkpoint"] == 2
    assert s.project.tracker.events == [*before, "comment"]


def test_lost_comment_response_can_be_reconciled_by_one_replacement(work):
    fixture, task, rooms, first, base = work
    first.apply(first.inspect(), Take(base), "take")
    fixture.tracker.lose_after = "comment"
    with pytest.raises(PartialOperationError):
        first.apply(first.inspect(), checkpoint(base), "save")
    assert len(fixture.tracker.comments(task)) == 1
    fresh = executor(fixture, task, workspaces=rooms, generation="lease-B")
    with pytest.raises(TrackerError, match="stale_claim"):
        fresh.retry_pending()
    fresh._controls = replace(
        fresh._controls,
        replaces=lambda who, old, rid: (
            (who.generation, old, rid) == ("lease-B", "lease-A", "save")
        ),
    )
    assert fresh.retry_pending().checkpoint == 1
    assert len(fixture.tracker.comments(task)) == 1
    assert fresh.inspect().checkpoint == 1
    with pytest.raises(TrackerError, match="stale_claim"):
        first.inspect()
