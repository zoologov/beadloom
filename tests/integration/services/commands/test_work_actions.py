"""Wire actions use the host's actual planning, role and transfer services."""

from __future__ import annotations

from dataclasses import replace

import pytest

from beadloom.application.work.bridge import WorkHost
from beadloom.application.work.plan_model import DecisionProof
from tests.support.project_records import book
from tests.support.role_authority import B, C, Scenario, green, publication
from tests.support.transfer_authority import prepared
from tests.support.work_protocol import cli, mcp
from tests.support.work_protocol import role_host as _host


def _request(view, action, number, body):
    template = view["requests"][action]
    return {**template, "request_id": number, "input": body}


def _roundtrip(host, selector, action, request_id, body, *, first=cli):
    root = host.controls.binding.root
    before = cli(root, selector, host)
    assert before == mcp(root, selector, host)
    assert action in before["allowed_actions"], before
    request = _request(before, action, request_id, body)
    other = mcp if first == cli else cli
    accepted = first(root, request, host, write=True)
    assert accepted["outcome"] == "ok", accepted
    assert other(root, request, host, write=True) == accepted
    assert accepted["version"] == before["version"] + 1
    assert "context_receipt" not in accepted
    assert not accepted["allowed_actions"]
    return accepted


def test_planning_to_activation_replays_across_transports(tmp_path):
    f = prepared(tmp_path, issues=(), approve=False)
    f.records = book(f.rig)
    f.records.initialise()
    rig = f.rig
    service = rig.service()
    host = WorkHost(rig.journal, rig.controls.channel(), f.ports(), b"k" * 32, planner=service)
    key = {"key": "ORD-17"}
    for stage in ("scope", "brief"):
        digest = service.digest(stage)
        body = dict(key="ORD-17", stage=stage, digest=digest)
        _roundtrip(host, key, "submit_plan", "submit-" + stage, dict(body, artifact_id=stage))
        ref = "decision-" + stage
        rig.decisions[ref] = DecisionProof(
            project="shop", owner="shop-owner", reference=ref, decision="approve", **body
        )
        _roundtrip(
            host,
            key,
            "decide_plan",
            ref,
            dict(body, decision="approve", decision_id=ref),
            first=mcp,
        )
    ready = cli(rig.controls.root, key, host)
    create = ready["requests"]["create"]["input"]
    request = _request(ready, "create", "bind", dict(create, goal="invented"))
    refused = mcp(rig.controls.root, request, host, write=True)
    assert refused["outcome"] == "conflict" and not f.tracker.read()
    created = _roundtrip(host, key, "create", "create", create)
    assert len(created["tasks"]) == len(f.tracker.rows) == 4


def _save(candidate, **fields):
    body = dict(
        candidate=candidate,
        previous=0,
        done=["verified"],
        decisions=["D1"],
        questions=[],
        blockers=[],
        issues=[],
        next_action="Verify the next role",
    )
    return body | fields


def _task(s, role):
    return dict(task=s.ids[role])


def _role(s, role, round_id, *, revision=None, claim=1):
    options = dict(claim=claim, lease=role + round_id)
    host = _host(s, role, **options)
    selector = _task(s, role)
    _roundtrip(host, selector, "claim", "claim-" + role + round_id, dict(candidate=s.revision))
    s.revision = revision or s.revision
    _roundtrip(
        host, selector, "checkpoint", "point-" + role + round_id, _save(s.revision), first=mcp
    )
    return _host(s, role, **options)


def _finish(s, role, r, **options):
    host = _role(s, role, r, **options)
    return _roundtrip(
        host, _task(s, role), "finish_role", "finish-" + role + r, dict(candidate=s.revision)
    )


def _verdict(s, r, decision):
    s.verdict = decision
    reviewer = _role(s, "review", r, claim=int(r))
    return reviewer, _roundtrip(
        reviewer,
        _task(s, "review"),
        "review",
        "review-" + r,
        dict(
            candidate=s.revision,
            decision=decision,
            findings=["R1"] if decision == "request_changes" else [],
            evidence_ids=["proof-review.verdict"],
        ),
        first=mcp,
    )


def test_role_cycle_and_completion_are_independent_of_the_transport(tmp_path):
    s = Scenario(tmp_path)
    _finish(s, "dev", "1", revision=B)
    _finish(s, "test", "1")
    _, rejected = _verdict(s, "1", "request_changes")
    _roundtrip(
        _host(s),
        dict(entry="coordinator", key="ORD-17"),
        "return_for_changes",
        "redo",
        dict(candidate=B, review_id=rejected["request_id"]),
        first=mcp,
    )
    _finish(s, "dev", "2", revision=C, claim=2)
    _finish(s, "test", "2", claim=2)
    reviewer, _ = _verdict(s, "2", "approve")
    _roundtrip(reviewer, _task(s, "review"), "finish_role", "reviewed", dict(candidate=C))
    _finish(s, "tech-writer", "1")
    cert = s.coordinator().certificate()
    s.channel = publication(cert)
    s.remote = green(cert)
    done = _roundtrip(
        _host(s), dict(key="ORD-17"), "complete", "done", dict(candidate=C), first=mcp
    )
    assert done["candidate"] == C
    assert sum(str(row).count("WORK COMPLETE") for row in s.project.tracker.rows) == 1


def test_transfer_and_verified_measurement_through_the_other_transport(tmp_path):
    s = Scenario(tmp_path)
    selector = _task(s, "dev")
    host = _host(s, "dev")
    _roundtrip(host, selector, "claim", "claim", dict(candidate=s.revision))
    _roundtrip(host, selector, "checkpoint", "save", _save(s.revision))
    root = s.rig.controls.root
    view = cli(root, selector, host)
    forged = _request(
        view, "record_check", "forged", dict(candidate=s.revision, evidence_id="fake")
    )
    assert mcp(root, forged, host, write=True)["outcome"] == "refused"
    observed = _roundtrip(
        host,
        selector,
        "record_check",
        "check",
        dict(candidate=s.revision, evidence_id="run-suite"),
    )
    assert observed["measurement"]["check"] == "suite"
    assert observed["measurement"]["candidate"] == s.revision
    assert observed["measurement"]["outcome"] == "passed"
    _roundtrip(host, selector, "offer", "first", dict(checkpoint=1, recipient="next"))
    renewed = _host(s, "dev", lease="renewed")
    _roundtrip(
        renewed,
        selector,
        "withdraw",
        "cancel",
        dict(checkpoint=1, reason="unavailable"),
        first=mcp,
    )
    _roundtrip(
        _host(s, "dev", lease="renewed", claim=2),
        selector,
        "offer",
        "second",
        dict(checkpoint=1, recipient="other"),
    )
    result = _roundtrip(
        _host(s, "dev", principal="other", lease="other", claim=2),
        selector,
        "accept",
        "accept",
        dict(checkpoint=1, candidate=s.revision),
        first=mcp,
    )
    assert result["owner"] == "other" and result["claim_version"] == 3


def test_interrupted_creation_is_found_by_assignment_then_resumed_once(tmp_path):
    from tests.support.work_protocol import planning_host

    f, host = planning_host(tmp_path)
    root = f.rig.controls.root
    f.tracker.lose_after = "allocate"
    before = cli(root, {"key": "ORD-17"}, host)
    request = dict(before["requests"]["create"], request_id="initial")
    partial = mcp(root, request, host, write=True)
    assert partial["outcome"] == "partial"
    task = f.tracker.rows[0]["id"]
    restarted = replace(host, planner=f.rig.service())
    pending = cli(root, {"task": task}, restarted)
    assert pending["pending_request"] == "initial"
    created = cli(root, pending["requests"]["create"], restarted, write=True)
    assert created["outcome"] == "ok"
    assert mcp(root, request, host, write=True) == created
    assert f.tracker.events == ["allocate"]
    activated = mcp(root, {"key": "ORD-17"}, restarted)
    assert activated["tasks"] == created["tasks"] and not activated["allowed_actions"]


def test_a_pending_role_close_recovers_through_the_other_transport(tmp_path):
    s = Scenario(tmp_path)
    host = _role(s, "dev", "1", revision=B)
    root = s.rig.controls.root
    view = mcp(root, _task(s, "dev"), host)
    request = dict(view["requests"]["finish_role"], request_id="close")
    s.project.tracker.lose_after = "close"
    assert cli(root, request, host, write=True)["outcome"] == "partial"
    pending = mcp(root, _task(s, "dev"), host)
    retry = pending["requests"]["finish_role"]
    assert mcp(root, retry, host, write=True)["outcome"] == "ok"
    assert s.project.tracker.events.count("close") == 1


@pytest.mark.parametrize("action", ["offer", "checkpoint"])
@pytest.mark.parametrize("interruption", ["none", "seal", "records"])
def test_a_retired_sender_cannot_write_or_strand_a_transfer(
    tmp_path, monkeypatch, action, interruption
):
    from beadloom.application.work.git_handoff import GitWorkspaces, Measurements
    from beadloom.application.work.item import Item
    from beadloom.application.work.leases import LeaseRegistry
    from beadloom.infrastructure.work_host.journal import Operations

    s = Scenario(tmp_path, project=prepared(tmp_path, issues=(), versioned=True))
    root = s.rig.controls.root
    selector = _task(s, "dev")
    registry = LeaseRegistry(authenticate=lambda: "dev")
    grant = registry.issue(s.controls("dev").binding)
    s.take("dev", lease=grant.generation)
    retired = []
    with s.rig.journal.locked() as tx:
        approval = Item.unpack(tx.read("ORD-17").payload).approval

    def retire(token, seal):
        assert seal.lease == grant.generation
        registry.revoke(grant, lambda _: True)
        # A retired workspace cannot report another progress measurement.
        s.steps = 10
        retired.append(token)
        return "sealed"

    def measure(binding, revision, paths):
        evidence = s.rooms.verify(binding, revision, approval)
        return Measurements(evidence.evidence, evidence.pending, evidence.implementers)

    def rooms():
        return GitWorkspaces(s.rig.journal, measure, retire)

    sender = _host(s, "dev", lease=grant.generation)
    sender = replace(
        sender,
        controls=replace(sender.controls, current=lambda: registry.current(grant)),
        rooms=rooms(),
    )
    recipient = replace(_host(s, "dev", principal="second", lease="recipient"), rooms=rooms())
    view = cli(root, selector, sender)
    body = (
        dict(checkpoint=1, recipient="second")
        if action == "offer"
        else _save(s.revision, previous=1, offer_to="second")
    )
    request = _request(view, action, "send", body)
    confirm = Operations.confirm

    def suspend(tx, request_id, step, proof):
        if request_id == "send" and step == "freeze" and interruption == "seal":
            raise ConnectionError("stopped after sealing")
        if request_id == "send" and step == "records" and interruption == "records":
            raise ConnectionError("stopped after projection")
        confirm(tx, request_id, step, proof)

    with monkeypatch.context() as patch:
        patch.setattr(Operations, "confirm", suspend)
        response = mcp(root, request, sender, write=True)
    assert registry.current(grant) is None
    assert cli(root, selector, sender)["reason"] == "stale_binding"
    assert cli(root, request, sender, write=True)["reason"] == "stale_binding"
    if interruption != "none":
        assert response["outcome"] == "partial"
        assert cli(root, selector, recipient)["reason"] == "item_busy"
        fresh = registry.issue(grant)
        renewed = _host(s, "dev", lease=fresh.generation)
        renewed = replace(
            renewed,
            controls=replace(renewed.controls, current=lambda: registry.current(fresh)),
            rooms=rooms(),
        )
        pending = cli(root, selector, renewed)
        assert pending.get("allowed_actions") == [action], pending
        retry = pending["requests"][action]
        changed = dict(
            retry,
            input={**retry["input"], "recipient" if action == "offer" else "offer_to": "other"},
        )
        assert cli(root, changed, renewed, write=True)["reason"] == "intent_mismatch"
        s.denied.add(action)
        assert cli(root, retry, renewed, write=True)["reason"] == "action_not_allowed"
        s.denied.clear()
        if interruption == "records":
            seal = s.rig.journal.directory / f"sealed-{retired[0]}.json"
            original = seal.read_bytes()
            seal.write_bytes(b"{}")
            assert cli(root, retry, renewed, write=True)["outcome"] == "partial"
            seal.write_bytes(original)
        response = cli(root, retry, renewed, write=True)
    assert response["outcome"] == "ok", response
    assert len(retired) == 1
    assert len(s.project.tracker.comments(s.ids["dev"])) == (1 if action == "offer" else 2)
    assert registry.current(grant) is None
    ready = cli(root, selector, recipient)
    assert ready["allowed_actions"] == ["accept"]
    result = cli(
        root, dict(ready["requests"]["accept"], request_id="accept"), recipient, write=True
    )
    assert result["owner"] == "second" and result["claim_version"] == 2


def test_a_maintainer_can_only_reoffer_the_original_frozen_checkpoint(tmp_path):
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    selector = _task(s, "dev")
    s.take("dev")
    _roundtrip(
        _host(s, "dev"), selector, "offer", "original", dict(checkpoint=1, recipient="gone")
    )

    def recovery(claim):
        return replace(
            _host(s, "dev", principal="lead", lease="lead-grant", claim=claim), maintainer=True
        )

    stale = _host(s, "dev", principal="gone", lease="gone-grant")
    first = cli(root, selector, stale)["requests"]["accept"]
    assert cli(root, selector, replace(recovery(1), maintainer=False))["reason"] == "not_recipient"
    s.denied.add("withdraw")
    denied = cli(root, selector, recovery(1))
    assert "requests" not in denied and "Added failing test" not in str(denied)
    s.denied.clear()
    view = cli(root, selector, recovery(1))
    assert view.get("allowed_actions") == ["withdraw"], view
    assert "Added failing test" not in str(view) and "Reproduce the failure." not in str(view)
    cancelled = _roundtrip(
        recovery(1),
        selector,
        "withdraw",
        "cancel",
        dict(checkpoint=1, reason="sender unavailable"),
    )
    assert cancelled["claim_version"] == 2
    assert mcp(root, dict(first, request_id="old-accept"), stale, write=True)["outcome"] != "ok"
    for actor in (
        _host(s, "dev", claim=2),
        _host(s, "dev", claim=2, lease="lead-grant"),
        replace(recovery(2), maintainer=False),
    ):
        assert "requests" not in cli(root, selector, actor)
    view = mcp(root, selector, recovery(2))
    assert view["allowed_actions"] == ["offer"]
    assert "Added failing test" not in str(view)
    s.rooms.available = False
    assert "requests" not in cli(root, selector, recovery(2))
    s.rooms.available = True
    s.steps = 8
    _roundtrip(
        recovery(2), selector, "offer", "reoffer", dict(checkpoint=1, recipient="successor")
    )
    assert len(s.rooms.frozen) == 1
    assert s.project.tracker.rows[0]["assignee"] == "dev"
    other = _host(s, "dev", principal="successor", lease="new", claim=2)
    assert "Added failing test" in str(cli(root, selector, other)["checkpoint"])
    result = _roundtrip(
        other, selector, "accept", "accept", dict(checkpoint=1, candidate=s.revision)
    )
    assert result["owner"] == "successor" and result["claim_version"] == 3


@pytest.mark.parametrize("interrupted", [False, True])
def test_documentation_advances_an_approved_head_and_restarts_verification(tmp_path, interrupted):
    from beadloom.application.work.item import Item
    from beadloom.application.work.tracker import TrackerError

    s = Scenario(tmp_path)
    root = s.rig.controls.root
    s.through_test()
    s.review()
    s.take("tech-writer")
    tech = _host(s, "tech-writer")
    selector = _task(s, "tech-writer")
    _roundtrip(tech, selector, "record_check", "run-B", dict(candidate=B, evidence_id="run-suite"))
    view = cli(root, selector, tech)
    request = _request(view, "checkpoint", "docs-C", _save(C, previous=1, done=["Updated docs"]))
    s.denied.add("checkpoint")
    assert cli(root, request, tech, write=True)["outcome"] == "refused"
    s.denied.clear()
    s.missing.add("workspace.seal")
    missing = mcp(root, request, tech, write=True)
    assert missing["outcome"] == "partial" and missing["missing"][0] == "retire"
    assert "reopen" not in s.project.tracker.events
    s.missing.clear()
    request = cli(root, selector, tech)["requests"]["checkpoint"]
    if interrupted:
        s.project.tracker.lose_after = "reopen"
    result = cli(root, request, tech, write=True)
    if interrupted:
        assert result["outcome"] == "partial"
        restarted = _host(s, "tech-writer")
        retry = mcp(root, selector, restarted)["requests"]["checkpoint"]
        result = mcp(root, retry, restarted, write=True)
    assert result["outcome"] == "ok" and result["candidate"] == C, result
    assert mcp(root, request, tech, write=True) == result
    assert s.project.tracker.events.count("reopen") == 4
    assert all(
        row["status"] == "open" and not row.get("assignee") for row in s.project.tracker.rows
    )
    with s.rig.journal.locked() as tx:
        item = Item.unpack(tx.read("ORD-17").payload)
    assert item.created.tasks == s.ids
    assert item.round == 2 and not item.current("approve") and not item.current("finish_role")
    assert not item.measurements and "tech-writer" in item.authors
    assert [e.subject.candidate for e in item.history if e.action == "approve"] == [B]
    active = (s.project.folder / "ACTIVE.md").read_text(encoding="utf-8")
    assert active.count("Updated docs") == 1
    with pytest.raises(TrackerError, match="roles_incomplete"):
        s.coordinator().certificate()
    s.revision = C
    assert s.coordinator().inspect().ready == (s.ids["dev"],)
    assert cli(root, selector, _host(s, "tech-writer", claim=2))["reason"] == "stale_claim"
    s.finish("dev", claim=2, lease="new-dev")
    s.finish("test", claim=2, lease="new-test")
    s.review(claim=2, lease="new-review")
    s.finish("tech-writer", claim=2, lease="new-docs")
    cert = s.coordinator().certificate()
    assert cert.candidate == C and cert.round == 2
    assert all(event.subject.candidate == C for event in (*cert.finished, *cert.reviews))


@pytest.mark.parametrize("cut", ["none", "confirm", "controls", "reopen"])
def test_retiring_the_tech_writer_can_finish_only_the_reserved_revision(
    tmp_path, monkeypatch, cut
):
    from beadloom.application.work.item import Item
    from beadloom.application.work.leases import LeaseRegistry
    from beadloom.infrastructure.work_host.journal import Operations

    s = Scenario(tmp_path)
    root = s.rig.controls.root
    s.through_test()
    s.review()
    role = "tech-writer"
    selector = _task(s, role)
    registry = LeaseRegistry(authenticate=lambda: role)
    grant = registry.issue(s.controls(role).binding)
    s.take(role, lease=grant.generation)
    measured = []
    revoked = []

    def measure(who, rule):
        if rule == "workspace.seal":
            measured.append(who)
            if registry.current(grant):
                registry.revoke(grant, lambda _: True)
                revoked.append(who)
        return s.measure(who, rule)

    s.sources = replace(s.sources, measure=measure)
    actor = _host(s, role, lease=grant.generation)
    controls = actor.controls
    actor = replace(
        actor,
        controls=replace(
            controls,
            current=lambda: registry.current(grant),
            integration=lambda: None if cut == "controls" and revoked else controls.integration(),
        ),
    )
    view = cli(root, selector, actor)
    request = _request(view, "checkpoint", "docs-C", _save(C, previous=1, done=["Updated docs"]))
    confirm = Operations.confirm

    def suspend(tx, request_id, step, proof):
        if request_id == "docs-C" and step == "retire" and cut == "confirm":
            raise ConnectionError("stopped after retiring the old grant")
        confirm(tx, request_id, step, proof)

    if cut == "reopen":
        s.project.tracker.lose_after = "reopen"
    with monkeypatch.context() as patch:
        patch.setattr(Operations, "confirm", suspend)
        response = mcp(root, request, actor, write=True)
    assert registry.current(grant) is None
    assert cli(root, selector, actor)["reason"] == "stale_binding"
    if cut != "none":
        assert response["outcome"] == "partial", response
        with s.rig.journal.locked() as tx:
            op = tx.pending("ORD-17")
            assert op.request.id == "docs-C"
            assert op.effects[0][0] == "retire"
            assert bool(op.effects[0][1]) == (cut == "reopen")
        if cut != "reopen":
            assert "reopen" not in s.project.tracker.events
            assert len(s.project.tracker.comments(selector["task"])) == 1
        fresh = registry.issue(grant)
        renewed = _host(s, role, lease=fresh.generation)
        control = replace(renewed.controls, current=lambda: registry.current(fresh))
        assert cli(root, selector, replace(renewed, controls=control))["reason"] == "stale_claim"
        renewed = replace(
            renewed,
            controls=replace(
                control,
                replaces=lambda b, old, rid: (b, old, rid) == (fresh, grant.generation, "docs-C"),
            ),
        )
        pending = cli(root, selector, renewed)
        assert pending["allowed_actions"] == ["checkpoint"]
        assert pending["proposed_destinations"] == [name for name, _ in op.effects]
        retry = pending["requests"]["checkpoint"]
        forged = dict(retry, input={**retry["input"], "candidate": B})
        assert mcp(root, forged, renewed, write=True)["reason"] == "intent_mismatch"
        if cut == "reopen":
            s.stale.add("proof-workspace.seal")
            assert mcp(root, retry, renewed, write=True)["outcome"] == "partial"
            assert s.project.tracker.events.count("reopen") == 1
            s.stale.clear()
        response = cli(root, retry, renewed, write=True)
        assert mcp(root, retry, renewed, write=True) == response
    assert response["outcome"] == "ok", response
    assert response["effects"][0] == {"destination": "retire", "state": "verified"}
    assert len(revoked) == 1 and all(who == revoked[0] for who in measured)
    assert len(measured) == (2 if cut in {"confirm", "controls"} else 1)
    assert s.project.tracker.events.count("reopen") == 4
    assert len(s.project.tracker.comments(selector["task"])) == 2
    with s.rig.journal.locked() as tx:
        assert tx.pending("ORD-17") is None
        item = Item.unpack(tx.read("ORD-17").payload)
    assert item.round == 2 and item.candidate == C
    assert item.history[-1].subject.generation == grant.generation
    assert item.history[-1].evidence[0].subject == revoked[0]
    assert s.coordinator().inspect().ready == (s.ids["dev"],)


def test_repeated_rejections_keep_each_earlier_finding_until_fresh_approval(tmp_path):
    from beadloom.application.work.item import Item
    from beadloom.application.work.role_model import Review, Rework

    s = Scenario(tmp_path)
    root = s.rig.controls.root
    s.through_test()
    old = s.review("request_changes")
    coordinator = s.coordinator()
    coordinator.apply(coordinator.inspect(), Rework(B, old.request), "return")
    s.finish("dev", at=C, claim=2, lease="new-dev")
    s.finish("test", claim=2, lease="new-test")

    def measure(who, rule):
        proof = s.measure(who, rule)
        if who.round == 2 and rule == "review.verdict":
            return replace(proof, findings=("R2", "R1"))
        if rule == "review.resolved":
            return replace(proof, findings=("R1", "R2"))
        return proof

    s.sources = replace(s.sources, measure=measure)
    reviewer = s.take("review", claim=2, lease="new-review")
    change = Review(C, "request_changes", ("R2", "R1"), ("proof-review.verdict",))
    second = reviewer.apply(reviewer.inspect(), change, s.request())
    coordinator = s.coordinator()
    coordinator.apply(coordinator.inspect(), Rework(C, second.request), "return-2")
    dev = _host(s, "dev", claim=3, lease="third-dev")
    assert cli(root, _task(s, "dev"), dev)["rework_findings"] == ["R1", "R2"]
    head = "git:" + "d" * 40
    s.finish("dev", at=head, claim=3, lease="third-dev")
    test = _host(s, "test", claim=3, lease="third-test")
    assert mcp(root, _task(s, "test"), test)["rework_findings"] == ["R1", "R2"]
    s.finish("test", claim=3, lease="third-test")
    s.review(claim=3, lease="third-review")
    s.finish("tech-writer")
    cert = s.coordinator().certificate()
    assert cert.reviews[0].refs == ("R1", "R2")
    with s.rig.journal.locked() as tx:
        item = Item.unpack(tx.read("ORD-17").payload)
    assert item.rework_findings("dev") == ()
    assert item.required_resolutions(s.ids["review"]) == ("R1", "R2")
    # Conversion can open another round without adding a rejection.
    later = replace(item, round=item.round + 1)
    assert later.rework_findings("test") == ("R1", "R2")
    assert later.rework_findings("review") == ()
    assert later.required_resolutions("other-review") == ()
    prior = next(e for e in later.history if e.action == "request_changes")
    other = replace(
        prior,
        subject=replace(prior.subject, task="other-review"),
        findings=("R3",),
    )
    split = replace(later, history=(*later.history, other))
    assert split.rework_findings("dev") == ("R1", "R2", "R3")
    assert split.required_resolutions("other-review") == ("R3",)
    assert split.required_resolutions(s.ids["review"]) == ("R1", "R2")


def test_creator_and_fresh_worker_get_the_original_bindings_after_progress(tmp_path):
    from tests.support.work_protocol import planning_host

    project, host = planning_host(tmp_path)
    root = project.rig.controls.root
    before = cli(root, {"key": "ORD-17"}, host)
    command = dict(before["requests"]["create"], request_id="first")
    created = cli(root, command, host, write=True)
    s = Scenario(tmp_path, project=project, activate=False)
    s.ids = created["tasks"]
    dev = _host(s, "dev")
    assert (
        _roundtrip(dev, _task(s, "dev"), "claim", "take", {"candidate": s.revision})["owner"]
        == "dev"
    )
    restored = replace(host, planner=project.rig.service())
    replayed = mcp(root, dict(command, request_id="new"), restored, write=True)
    assert replayed == created
    now = mcp(root, {"key": "ORD-17"}, restored)
    assert now["version"] > replayed["version"]
    expected = {
        r["id"]: [d["depends_on_id"] for d in r["dependencies"]] for r in project.tracker.read()
    }
    assert len(expected) == 4 and sum(map(len, expected.values())) == 3
    assert replayed["dependencies"] == now["dependencies"] == expected
    assert replayed["documents"] == now["documents"]
    assert now["allowed_actions"] == [] and "context_receipt" not in now
    view = mcp(root, _task(s, "dev"), _host(s, "dev"))
    assert view["document_paths"] == {
        p.stem: str(p.relative_to(root))
        for p in (project.folder / "BRIEF.md", project.folder / "ACTIVE.md")
    }
    assert set(view["document_paths"].values()) == set(replayed["documents"])
    assert project.tracker.events == ["allocate", "claim"]


def test_checkpoint_binds_both_checked_versions_and_replays_the_old_digests(tmp_path):
    from dataclasses import asdict

    from beadloom.application.work.projection import digest
    from tests.support.project_records import problem

    s = Scenario(tmp_path)
    s.take("dev", at=B)
    host = _host(s, "dev")
    root = s.rig.controls.root
    files = [root / "development" / name for name in ("ROADMAP.md", "Issues.md")]
    expected = {p.name: digest(p.read_bytes()) for p in files}
    mtimes = [p.stat().st_mtime_ns for p in files]
    before = cli(root, _task(s, "dev"), host)
    command = _request(before, "checkpoint", "empty", _save(B, previous=1))
    response = cli(root, command, host, write=True)
    assert response["record_digests"] == expected
    assert [p.stat().st_mtime_ns for p in files] == mtimes
    issue = {k: v for k, v in asdict(problem()).items() if v is not None}
    latest = _roundtrip(
        host, _task(s, "dev"), "checkpoint", "new", _save(B, previous=2, issues=[issue])
    )
    assert latest["record_digests"] == {p.name: digest(p.read_bytes()) for p in files}
    assert latest["record_digests"] != expected
    assert mcp(root, command, _host(s, "dev"), write=True) == response


def test_author_and_owner_are_independent_across_transfer_and_withdrawal(tmp_path):
    s = Scenario(tmp_path)
    s.take("dev", principal="original")
    root = s.rig.controls.root
    task = _task(s, "dev")
    host = _host(s, "dev", principal="original")
    _roundtrip(host, task, "offer", "pass", dict(checkpoint=1, recipient="next"))
    incoming = _host(s, "dev", principal="next", lease="replacement")
    _roundtrip(incoming, task, "accept", "take", dict(checkpoint=1, candidate=s.revision))
    accepted = _host(s, "dev", principal="next", lease="replacement", claim=2)
    point = mcp(root, task, accepted)
    assert point["owner"] == "next" and point["checkpoint"]["author"] == "original"
    from click.testing import CliRunner

    from beadloom.services.cli import main

    terminal = CliRunner().invoke(
        main, ["flow", "--task", task["task"], "--project", str(root)], obj={"work_host": accepted}
    )
    assert terminal.exit_code == 0
    assert "Checkpoint author  original" in terminal.output
    assert "Owner  next" in terminal.output and "ORD-17/ACTIVE.md" in terminal.output
    assert point["context_receipt"] not in terminal.output
    _roundtrip(accepted, task, "offer", "again", dict(checkpoint=1, recipient="third"))
    renewed = _host(s, "dev", principal="next", lease="new", claim=2)
    _roundtrip(renewed, task, "withdraw", "cancel", dict(checkpoint=1, reason="unavailable"))
    resumed = _host(s, "dev", principal="next", lease="new", claim=3)
    assert cli(root, task, resumed)["checkpoint"]["author"] == "original"
    _roundtrip(resumed, task, "checkpoint", "own", _save(s.revision, previous=1))
    assert mcp(root, task, resumed)["checkpoint"]["author"] == "next"


def test_replacement_dev_sees_verified_facts_but_no_private_issue_notes(tmp_path):
    import json
    from dataclasses import asdict

    from beadloom.application.work.projection import digest
    from tests.support.project_records import problem

    s = Scenario(tmp_path)
    root = s.rig.controls.root
    s.through_test()
    s.take("review")
    reviewer = _host(s, "review")
    issue = {k: v for k, v in asdict(problem()).items() if v is not None}
    issue["workaround"] = "private-workaround"
    _roundtrip(
        reviewer,
        _task(s, "review"),
        "checkpoint",
        "finding",
        _save(B, previous=1, issues=[issue], done=["private-verdict"]),
    )
    read = mcp(root, _task(s, "review"), reviewer)
    assert "ACTIVE" not in read["document_paths"]
    assert "author" not in read["checkpoint"] and "issue_records" not in read
    s.verdict = "request_changes"
    rejection = _roundtrip(
        reviewer,
        _task(s, "review"),
        "review",
        "reject",
        dict(
            candidate=B, decision=s.verdict, findings=["R1"], evidence_ids=["proof-review.verdict"]
        ),
    )
    _roundtrip(
        _host(s),
        dict(key="ORD-17"),
        "return_for_changes",
        "redo",
        dict(candidate=B, review_id=rejection["request_id"]),
    )
    dev = _host(s, "dev", claim=2, lease="new", principal="replacement")
    view = mcp(root, _task(s, "dev"), dev)
    assert not list(dev.controls.binding.workspace.iterdir())
    path = "development/Issues/0001.md"
    assert view["issue_records"] == [
        {
            "number": 1,
            "path": path,
            "digest": digest((root / path).read_bytes()),
            "observations": [
                {
                    "observed": "0",
                    "expected": "1",
                    "candidate": B,
                    "evidence_id": "verified-regression",
                }
            ],
        }
    ]
    assert "private-verdict" not in json.dumps(view) and "private-workaround" not in json.dumps(
        view
    )
    assert "issue_records" not in cli(root, dict(key="ORD-17"), _host(s))
    (root / path).write_text("untrusted", encoding="utf-8")
    denied = cli(root, _task(s, "dev"), dev)
    assert denied["outcome"] != "ok" and "issue_records" not in denied


def test_own_review_findings_and_coordinator_evidence_do_not_grant_completion(tmp_path):
    from beadloom.application.work.role_model import Rework

    s = Scenario(tmp_path)
    root = s.rig.controls.root
    s.through_test()
    rejection = s.review("request_changes")
    lead = s.coordinator()
    lead.apply(lead.inspect(), Rework(B, rejection.request), s.request())
    s.finish("dev", at=C, claim=2, lease="new-dev")
    s.finish("test", claim=2, lease="new-test")
    for actor, expected in (("review", ["R1"]), ("other", [])):
        host = _host(s, "review", principal=actor, claim=2, lease="new-review")
        scoped = mcp(root, _task(s, "review"), host)
        assert scoped["required_resolutions"] == expected
        assert {"reviews", "protected_checks", "issue_records", "document_checks"}.isdisjoint(
            scoped
        )
        assert "ACTIVE" not in scoped["document_paths"]
    s.review(claim=2, lease="new-review")
    s.finish("tech-writer")
    cert = s.coordinator().certificate()
    s.channel = publication(cert)
    host = _host(s)
    key = dict(key="ORD-17")
    waiting = cli(root, key, host)
    assert waiting["item_status"] == "open" and waiting["status"] == "closed"
    reviews = waiting["reviews"]
    assert [r["candidate"] for r in reviews] == [B, C]
    assert reviews[-1]["reviewer"] == "review" and reviews[-1]["refs"] == ["R1"]
    assert "proof-review.resolved" in reviews[-1]["evidence_ids"]
    assert {v["rule"] for v in waiting["document_checks"]} == {"documents.check", "documents.refs"}
    assert all(v["candidate"] == C and v["result"] == "passed" for v in waiting["document_checks"])
    assert len(waiting["protected_checks"]) == 2
    assert all(v["outcome"] == "pending" for v in waiting["protected_checks"])
    command = dict(waiting["requests"]["complete"], request_id="done")
    assert mcp(root, command, host, write=True)["reason"] == "stale_head"
    s.remote = replace(green(cert), candidate=B)
    assert cli(root, key, host)["protected_checks"] == waiting["protected_checks"]
    s.remote = green(cert)
    ready = mcp(root, key, host)
    assert ready["context_receipt"] == waiting["context_receipt"]
    assert {v["name"] for v in ready["protected_checks"] if v["outcome"] == "success"} == {
        "workflow",
        "suite",
    }
    assert cli(root, command, host, write=True)["outcome"] == "ok"
    assert cli(root, key, host)["item_status"] == "completed"


def test_protected_check_display_refuses_blank_names_and_issuers(tmp_path):
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    cert = s.through_docs()
    s.channel = publication(cert)
    host = _host(s)
    policy = host.controls.integration()
    workflow, suite = green(cert).checks
    for name, issuer in (("suite", ""), ("suite", " \t "), ("", "runner"), ("  ", "runner")):
        required = (policy.required[0], (name, issuer))
        controls = replace(
            host.controls, integration=lambda req=required: replace(policy, required=req)
        )
        scoped = replace(host, controls=controls)
        checks = (workflow, replace(suite, name=name, issuer=issuer))
        s.remote = replace(green(cert), checks=checks)
        view = mcp(root, {"key": "ORD-17"}, scoped)
        assert [c["outcome"] for c in view["protected_checks"]] == ["success", "pending"]
        denied = cli(
            root, dict(view["requests"]["complete"], request_id="try"), scoped, write=True
        )
        assert denied["outcome"] == "refused" and not denied["effects"]
    s.remote = green(cert)
    current = cli(root, {"key": "ORD-17"}, host)
    assert [c["outcome"] for c in current["protected_checks"]] == ["success", "success"]


def test_missing_delivery_still_allows_a_corrected_submission(tmp_path):
    project = prepared(tmp_path, issues=(), approve=False)
    rig = project.rig
    complete = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(complete, delivery=None)
    service = rig.service()
    for stage in ("scope", "brief"):
        service.apply(rig.draft(service, stage, "submit-" + stage))
        service.apply(rig.approve(service, stage, "approve-" + stage))
    host = WorkHost(
        rig.journal, rig.controls.channel(), project.ports(), b"k" * 32, planner=service
    )
    key = {"key": "ORD-17"}
    view = cli(rig.controls.root, key, host)
    assert view == mcp(rig.controls.root, key, host)
    assert view["allowed_actions"] == ["submit_plan"]
    assert view["missing"] == ["delivery"]
    assert "create" not in view["requests"]
    rig.artifacts["fixed"] = complete
    corrected = dict(**key, stage="brief", artifact_id="fixed", digest=service.digest("fixed"))
    _roundtrip(host, key, "submit_plan", "resubmit", corrected)
    assert service.inspect().draft.artifact_id == "fixed"
    assert not project.tracker.events


def test_rejected_scope_survives_restart_replay_and_resubmission(tmp_path):
    project = prepared(tmp_path, approve=False)
    rig = project.rig
    service = rig.service()
    service.apply(rig.draft(service, "scope", "start"))
    veto = rig.approve(service, "scope", "decision-1", "request_changes")
    receipt = service.apply(veto)
    assert rig.service().apply(veto) == receipt
    host = WorkHost(
        rig.journal, rig.controls.channel(), project.ports(), b"k" * 32, planner=rig.service()
    )
    key = {"key": "ORD-17"}
    view = cli(rig.controls.root, key, host)
    assert view == mcp(rig.controls.root, key, replace(host, planner=rig.service()))
    assert not view["approvals"] and view["draft"] is None
    assert view["version"] == 2 and view["allowed_actions"] == ["submit_plan"]
    assert view["last_rejection"] == {
        "stage": "scope",
        "digest": receipt.digest,
        "decision": "request_changes",
        "decision_id": "decision-1",
    }
    rig.artifacts["scope"] = replace(rig.artifacts["scope"], outcome="new")
    service.apply(rig.draft(service, "scope", "amended"))
    fresh = cli(rig.controls.root, key, replace(host, planner=rig.service()))
    assert fresh["last_rejection"] == view["last_rejection"]
    assert fresh["draft"]["digest"] != receipt.digest
    assert not project.tracker.events


@pytest.mark.parametrize(
    ("checks", "reason"),
    [
        ((), "delivery_missing"),
        (("suite", "suite"), "duplicate_test"),
        (("suite ",), "invalid_test_evidence"),
    ],
)
def test_required_checks_block_creation_until_corrected_and_approved(tmp_path, checks, reason):
    _assert_delivery_gap(tmp_path, "required_checks", checks, reason)


@pytest.mark.parametrize(
    ("paths", "reason"),
    [
        (("src/A.py", "src/a.py"), "unsafe_path"),
        ((".git/config",), "unsafe_path"),
        (tuple(f"src/{i}.py" for i in range(4097)), "too_many_paths"),
    ],
)
def test_paths_block_creation_until_corrected_and_approved(tmp_path, paths, reason):
    _assert_delivery_gap(tmp_path, "allowed_paths", paths, reason)


def _assert_delivery_gap(tmp_path, field, values, reason):
    from beadloom.application.work.tracker import TrackerError

    project = prepared(tmp_path, approve=False)
    rig = project.rig
    service = rig.service()
    complete = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(
        complete, delivery=replace(complete.delivery, **{field: values})
    )
    for stage in ("scope", "brief"):
        service.apply(rig.draft(service, stage, "submit-" + stage))
        service.apply(rig.approve(service, stage, "approve-" + stage))
    host = WorkHost(
        rig.journal, rig.controls.channel(), project.ports(), b"k" * 32, planner=rig.service()
    )
    key = {"key": "ORD-17"}
    view = cli(rig.controls.root, key, host)
    assert view == mcp(rig.controls.root, key, host)
    assert view["allowed_actions"] == ["submit_plan"] and "create" not in view["requests"]
    assert view["missing"] == [field] and view["delivery_error"] == reason
    assert service.inspect().actions == ("submit_plan",)
    assert view["next_stage"] == "brief" and "approved_input" not in view
    with pytest.raises(TrackerError, match=reason):
        project.activate()
    assert not project.tracker.events and not project.folder.exists()
    rig.artifacts["corrected"] = complete
    corrected = dict(
        **key, stage="brief", artifact_id="corrected", digest=service.digest("corrected")
    )
    _roundtrip(host, key, "submit_plan", "resubmit", corrected)
    assert "create" not in cli(rig.controls.root, key, host)["allowed_actions"]
    service.apply(rig.approve(service, "brief", "fixed"))
    assert "create" in mcp(rig.controls.root, key, host)["requests"]
    assert not project.tracker.events


def test_split_brief_keeps_every_ref_on_inspection_and_claim(tmp_path):
    import sqlite3
    from contextlib import closing

    from tests.support.in_memory_graph import add_node

    project = prepared(tmp_path, issues=(), approve=False)
    rig = project.rig
    root = rig.controls.root
    database = root / ".beadloom/beadloom.db"
    with closing(sqlite3.connect(database)) as db:
        add_node(db, "search", "feature")
        db.commit()
    refs = ("orders", "search")
    rig.artifacts["scope"] = replace(rig.artifacts["scope"], refs=refs)
    brief = rig.artifacts["brief"]
    body = brief.documents[0][1].replace(
        b"\n\n## Intent",
        b"\n| branches | search | observed | none | yes | approved |\n\n## Intent",
    )
    graph = (brief.graph[0], replace(brief.graph[1], refs=("search",)))
    rig.artifacts["brief"] = replace(brief, refs=refs, graph=graph, documents=(("BRIEF", body),))
    service = rig.service()
    for stage in ("scope", "brief"):
        service.apply(rig.draft(service, stage, "submit-" + stage))
        service.apply(rig.approve(service, stage, "approve-" + stage))
    s = Scenario(tmp_path, project=project)
    host = _host(s, "dev")
    task = {"task": s.ids["dev"]}
    view = mcp(root, task, host)
    assert view["refs"] == list(refs)
    claim = _request(view, "claim", "take", {"candidate": view["candidate"]})
    with closing(sqlite3.connect(database)) as db:
        db.execute("DELETE FROM nodes WHERE ref_id = 'search'")
        db.commit()
    refused = cli(root, task, host)
    assert refused["reason"] == "unresolved_refs" and not refused["allowed_actions"]
    assert "unresolved_refs" not in refused  # Only the other assignment names search.
    assert mcp(root, claim, host, write=True)["reason"] == "unresolved_refs"
    assert project.tracker.events == ["allocate"]


def test_stale_dev_checkpoint_requires_measurements_for_the_new_candidate(tmp_path, monkeypatch):
    s = Scenario(tmp_path, extra=True)
    s.take("dev", principal="first", at=B)
    s.take("second", principal="other", at=C)
    host = _host(s, "dev", principal="first")
    root, task = s.rig.controls.root, {"task": s.ids["dev"]}
    view = cli(root, task, host)
    assert view == mcp(root, task, host)
    assert view["candidate"] == C and "checkpoint" in view["allowed_actions"]
    assert "checkpoint" not in view and view["changed_paths"] == ["src/orders.py"]
    assert view["evidence"] and {e["candidate"] for e in view["evidence"]} == {C}
    assert view["pending"] == {}
    monkeypatch.setattr(s.rooms, "verify", lambda *_: None)
    refused = mcp(root, task, host)
    assert refused["reason"] == "candidate_unavailable" and not refused["allowed_actions"]
    assert "context_receipt" not in refused
