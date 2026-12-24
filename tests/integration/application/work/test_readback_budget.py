"""Verify that read costs scale with independent decisions, without sharing authority."""

from collections import ChainMap
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from threading import Event, get_ident

import pytest
from tests.support.managed_integration import ChangingTarget, MeasuredReadback

from beadloom.application.work.coordinator import Coordinator
from beadloom.application.work.protocol import dispatch
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.journal import Operations


@pytest.fixture(scope="module")
def pending(tmp_path_factory):
    """All refusal tests leave the original pending operation intact."""
    probe = MeasuredReadback(tmp_path_factory.mktemp("interrupted"))
    probe.retry = probe.call()["requests"]["complete"]
    yield probe
    assert probe.case.journal_state() == (18, True, 1)
    assert probe.case.forge.calls == 1


def _denied(answer):
    assert answer["outcome"] != "ok"
    assert not answer.get("protected_checks")
    assert not answer.get("context_receipt")


def test_same_session_rechecks_every_read_after_a_changed_result(pending, monkeypatch):
    api = pending.case.trial.api
    with monkeypatch.context() as change:
        change.setitem(api.runs[1], "conclusion", "failure")
        _denied(pending.call())
        assert pending.samples[-1]
    assert pending.call()["trust"] == "managed"
    assert len(pending.samples[-1]) == 64


@pytest.mark.parametrize("damage", ["network", "tip", "issuer", "attempt", "signature"])
def test_change_after_initial_read_prevents_a_managed_response(pending, monkeypatch, damage):
    case = pending.case
    api = case.trial.api

    def change(endpoint, count):
        if count == 33:
            if damage == "network":
                raise TimeoutError("unavailable")
            if damage == "tip":
                monkeypatch.setattr(case.forge, "tip", "8" * 40)
            if damage == "issuer":
                monkeypatch.setitem(api.runs[0]["app"], "id", 1)
            if damage == "attempt":
                # All jobs still pass and belong to this new attempt.
                monkeypatch.setitem(api.run, "run_attempt", 2)
                for job in api.jobs:
                    monkeypatch.setitem(job, "run_attempt", 2)
            if damage == "signature":
                monkeypatch.setitem(case.state["current"], "signature", "00" * 64)

    monkeypatch.setattr(pending, "before_get", change)
    _denied(pending.call())
    assert len(pending.samples[-1]) >= 33


def test_project_records_with_a_different_provider_still_require_their_own_probe(
    pending, monkeypatch
):
    other = []

    def offline():
        other.append(True)
        raise TimeoutError("records provider offline")

    book = pending.host.ports.records
    monkeypatch.setattr(book, "controls", replace(book.controls, readback=offline))
    _denied(pending.call())
    assert other


@pytest.mark.parametrize("damage", ["target", "decision", "lease", "isolation", "signature"])
def test_separate_record_channel_must_verify_its_own_closure(pending, monkeypatch, damage):
    """Only the project book loses evidence. The coordinator stays fully authorised."""
    host = pending.host
    reader = host.controls.readback
    calls = []
    live = True

    def observe():
        calls.append("forge")
        # Two report reads during inspect, followed by the two ends of the
        # first closure check, all on the independent record channel.
        if calls.count("forge") == 4:
            if damage == "target":
                with monkeypatch.context() as change:
                    change.setattr(pending.case.forge, "tip", "9" * 40)
                    return reader()
            if damage == "decision":
                return replace(reader(), decision="another-decision")
        return reader()

    def revalidate(proof):
        nonlocal live
        calls.append("local")
        if damage == "signature":
            raise ValueError("untrusted_result")
        if damage in {"lease", "isolation"}:
            live = False
        reader.revalidate(proof)

    separate = replace(
        host.controls,
        readback=replace(reader, observe=observe, revalidate=revalidate),
        current=lambda: None if not live and damage == "lease" else host.controls.current(),
        isolation=lambda: (
            None if not live and damage == "isolation" else host.controls.isolation()
        ),
    )
    monkeypatch.setattr(host.ports.records, "controls", separate)
    _denied(pending.call(pending.retry))
    assert host.controls.current() == host.controls.binding
    assert calls[:4] == ["forge", "forge", "forge", "local"]
    assert calls.count("forge") == (4 if damage in {"target", "decision"} else 3)
    assert pending.case.journal_state() == (18, True, 1)


def test_concurrent_reader_cannot_use_another_requests_observation(pending, monkeypatch):
    observed, resume = Event(), Event()
    caller = get_ident()

    def interrupt(endpoint, count):
        if get_ident() == caller:
            raise TimeoutError("second reader offline")
        if count == 33:
            observed.set()
            assert resume.wait(60)

    monkeypatch.setattr(pending, "before_get", interrupt)
    with ThreadPoolExecutor(max_workers=1) as pool:
        original = pool.submit(pending.call)
        try:
            assert observed.wait(60)
            _denied(pending.call())
        finally:
            resume.set()
        assert original.result(timeout=60)["trust"] == "managed"
    assert [len(batch) for batch in pending.samples[-2:]] == [64, 1]


@pytest.mark.parametrize("change", ["isolation", "lease", "expiry"])
def test_local_checks_stay_live_after_final_forge_sample(pending, monkeypatch, change):
    host = pending.host
    controls = host.controls
    revoked = False

    def comments(task):
        nonlocal revoked
        if len(pending.samples[-1]) == 64:
            revoked = True
            if change == "expiry":
                monkeypatch.setitem(pending.case.state, "now", 200)
        return original(task)

    original = host.ports.tracker.comments
    monkeypatch.setattr(host.ports.tracker, "comments", comments)
    channel = replace(
        controls,
        current=lambda: None if revoked and change == "lease" else controls.current(),
        isolation=lambda: None if revoked and change == "isolation" else controls.isolation(),
    )
    monkeypatch.setattr(host.ports.records, "controls", channel)
    _denied(pending.call(host=replace(host, controls=channel)))
    assert revoked


def test_change_before_effect_confirmation_stops_recovery(pending, monkeypatch):
    original = Operations.recover
    observations = []

    def recover(tx, request, steps, *, authorise, **kwargs):
        def verify():
            observations.append(len(pending.samples[-1]))
            if len(observations) == 3:
                monkeypatch.setitem(pending.case.trial.api.runs[1], "conclusion", "failure")
            return authorise()

        return original(tx, request, steps, authorise=verify, **kwargs)

    monkeypatch.setattr(Operations, "recover", recover)
    _denied(pending.call(pending.retry))
    assert len(observations) == 3
    assert observations[0] < observations[1] < observations[2] < len(pending.samples[-1])
    assert pending.case.journal_state() == (18, True, 1)


def test_confirmation_during_final_observation_invalidates_pending_view(tmp_path):
    probe = MeasuredReadback(tmp_path)

    def confirm(endpoint, count):
        if count == 33:
            with probe.host.journal.locked() as tx:
                pending = tx.pending("ORD-17")
                assert pending.effects == (("completion", None),)
                tx.confirm(pending.request.id, "completion", pending.token)

    probe.before_get = confirm
    result = probe.call()
    _denied(result)
    assert result["reason"] == "stale_version"
    probe.before_get = None
    assert probe.call()["effects"] == [{"destination": "completion", "state": "verified"}]


@pytest.mark.parametrize("damage", ["expiry", "tip", "attempt", "marker"])
def test_change_during_retired_writer_check_cannot_authorise_commit(tmp_path, monkeypatch, damage):
    probe = MeasuredReadback(tmp_path)
    request = probe.call()["requests"]["complete"]
    original = Operations.commit
    committing = False

    def commit(*args, **kwargs):
        nonlocal committing
        committing = True
        return original(*args, **kwargs)

    def settled(token):
        if committing and damage == "expiry":
            probe.case.state["now"] = 200
        if committing and damage == "tip":
            probe.case.forge.tip = "9" * 40
        if committing and damage == "marker":
            tracker = probe.case.ready.project.tracker
            tracker._task(probe.case.request["task"])["messages"].pop()
        return probe.host.ports.settled(token)

    def replaces(*args):
        if committing and damage == "attempt":
            api = probe.case.trial.api
            api.run["run_attempt"] = 2
            for job in api.jobs:
                job["run_attempt"] = 2
        return probe.host.controls.replaces(*args)

    monkeypatch.setattr(Operations, "commit", commit)
    channel = replace(probe.host.controls, replaces=replaces)
    monkeypatch.setattr(probe.host.ports.records, "controls", channel)
    host = replace(probe.host, controls=channel, ports=replace(probe.host.ports, settled=settled))
    _denied(probe.call(request, host=host))
    assert committing
    assert probe.case.journal_state() == (18, True, int(damage != "marker"))


@pytest.fixture(scope="module")
def revocable(tmp_path_factory):
    # A refused commit can leave an already confirmed effect. Each test reads
    # its own fresh ticket, including the current evidence, before resuming.
    return MeasuredReadback(tmp_path_factory.mktemp("revocable"))


@pytest.mark.parametrize("lost", ["replacement", "settled", "complete"])
@pytest.mark.parametrize("during", ["forge", "enrollment"])
@pytest.mark.parametrize("boundary", ["inspect", "reserve", "observe", "confirm", "commit"])
def test_withdrawal_during_last_observation_stops_this_boundary(
    revocable, monkeypatch, boundary, during, lost
):
    probe = revocable
    host = probe.host
    request = None if boundary == "inspect" else probe.call()["requests"]["complete"]
    revoke_at = 33 if boundary == "inspect" else None
    active = True
    accepted = []

    def revoke(endpoint, count):
        nonlocal active
        if during == "forge" and count == revoke_at:
            active = False

    class Evidence(ChainMap):
        def __getitem__(self, key):
            nonlocal active
            if key == "policy" and revoke_at and len(probe.samples[-1]) == revoke_at + 31:
                # The last independent GET has returned. Local revalidation is
                # reading enrollment after checking the detached publication.
                active = False
            return super().__getitem__(key)

    def monitor(method, stages):
        def guarded(*args, authorise, **kwargs):
            def verify():
                nonlocal revoke_at
                here = next(stages)
                if here == boundary:
                    revoke_at = len(probe.samples[-1]) + 33
                allowed = authorise()
                if allowed:
                    accepted.append(here)
                return allowed

            return method(*args, authorise=verify, **kwargs)

        return guarded

    def replaces(*args):
        return (active or lost != "replacement") and host.controls.replaces(*args)

    def settled(token):
        return (active or lost != "settled") and host.ports.settled(token)

    def permit(binding, action):
        return (active or action != lost) and host.ports.roles.permit(binding, action)

    stages = iter(("reserve", "observe", "confirm", "commit"))
    monkeypatch.setattr(Operations, "recover", monitor(Operations.recover, stages))
    monkeypatch.setattr(Operations, "commit", monitor(Operations.commit, stages))
    channel = replace(host.controls, replaces=replaces)
    monkeypatch.setattr(host.ports.records, "controls", channel)
    roles = replace(host.ports.roles, permit=permit)
    ports = replace(host.ports, settled=settled, roles=roles)
    if during == "enrollment":
        monkeypatch.setattr(probe.case, "state", Evidence(probe.case.state))
    monkeypatch.setattr(probe, "before_get", revoke)
    result = probe.call(request, host=replace(host, controls=channel, ports=ports))
    assert not active and channel.current() == channel.binding
    assert boundary not in accepted
    _denied(result)
    assert probe.case.journal_state() == (18, True, 1)


def test_direct_inspection_requires_permission_after_the_final_probe(pending, monkeypatch):
    host = pending.host
    coordinator = Coordinator(host.journal, host.controls, host.ports, host.rooms, gate=host.gate)
    pending.active.batch = []

    def revoke(endpoint, count):
        if count == 65:
            pending.case.ready.denied.add("complete")

    monkeypatch.setattr(pending, "before_get", revoke)
    try:
        with pytest.raises(TrackerError, match="not_authorised"):
            coordinator.inspect()
    finally:
        pending.case.ready.denied.discard("complete")


@pytest.mark.parametrize(
    "damage", ["permission", "expiry", "tip", "arrived", "late_marker", "late_withdrawal"]
)
def test_original_writer_rechecks_before_publishing_after_settlement(tmp_path, damage):
    case = ChangingTarget(tmp_path)
    case.land()
    host = case._host(case.controls)
    waiting = None
    arrived = False
    settlements = 0

    def settled(token):
        nonlocal waiting, settlements
        waiting = token
        settlements += 1
        if damage == "permission":
            case.ready.denied.add("complete")
        if damage == "expiry":
            case.state["now"] = 200
        if damage == "tip":
            case.forge.tip = "8" * 40
        return host.ports.settled(token)

    def arrive():
        nonlocal arrived
        if waiting and not arrived:
            arrived = True
            host.ports.tracker.comment(
                case.request["task"],
                f"WORK COMPLETE [flow:{waiting}] ORD-17 {case.cert.candidate}",
            )

    def during_read(path):
        case.sync(path)
        if damage == "arrived":
            arrive()

    # The verifier's clock retains the original mapping. Observe enrollment
    # without copying the state or diverting clock updates to a second store.
    class Evidence(ChainMap):
        def __getitem__(self, key):
            if key == "policy" and settlements == 2:
                if damage == "late_marker":
                    arrive()
                if damage == "late_withdrawal":
                    case.ready.denied.add("complete")
            return super().__getitem__(key)

    case.state = Evidence(case.state)
    case.trial.api.change = during_read
    result = dispatch(
        case.root,
        case.request,
        write=True,
        tracker=lambda _: (),
        host=replace(host, ports=replace(host.ports, settled=settled)),
    )
    assert waiting and case.forge.calls == 1
    if damage == "expiry":
        with pytest.raises(ValueError, match="checkpoint_changed"):
            case.verifier.journal()
    if damage in {"arrived", "late_marker"}:
        assert arrived and result["outcome"] == "ok"
        assert case.journal_state() == (19, False, 1)
    else:
        _denied(result)
        assert case.journal_state() == (18, True, 0)
