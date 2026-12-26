"""Test host admission, output confinement and credential checks on every platform.

The separate workspace_write_confinement integration test probes the macOS kernel.
"""

from __future__ import annotations

from dataclasses import replace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.committed_project import commit_project, git
from tests.support.role_authority import Scenario
from tests.support.transfer_authority import checkpoint, prepared
from tests.support.work_protocol import cli, role_host

from beadloom.application.work.leases import LeaseRegistry
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.transfer import Transfers
from beadloom.application.work.transfer_model import Accept, Offer, Take
from beadloom.infrastructure.work_host.tree import TreeError, provision, seal

scenarios("../../../application/work-flow/enforced_workspace.feature")


@given(
    "a disposable fixture with protected canaries and an isolated executor",
    target_fixture="protected",
)
def _canaries(tmp_path):
    s = Scenario(tmp_path, project=prepared(tmp_path, versioned=True, issues=()))
    host = role_host(s, "dev")
    root = s.rig.controls.root
    work = host.controls.binding.workspace
    for name in (
        "other-worker/source",
        "credentials/writer",
        "credentials/signing",
        "credentials/publishing",
    ):
        path = tmp_path / name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b"canary\n")
    spec = provision(root, work, s.revision, ("src/orders.py",))
    view = cli(root, {"task": s.ids["dev"]}, host)
    request = dict(view["requests"]["claim"], request_id="probe")
    return s, host, spec, request, _protected(s)


def _protected(s):
    root = s.rig.controls.root
    paths = (root, root.parent / "other-worker", root.parent / "credentials")
    files = {f: f.read_bytes() for path in paths for f in path.rglob("*") if f.is_file()}
    with s.rig.journal.locked() as tx:
        return files, s.project.tracker.read(), tx.read("ORD-17"), tx.pending("ORD-17")


def _refuse(host, request, **changes):
    isolation = replace(host.controls.isolation(), **changes)
    channel = replace(host.controls, isolation=lambda: isolation)
    result = cli(channel.binding.root, request, replace(host, controls=channel), write=True)
    assert (result["outcome"], result["reason"]) == ("refused", "isolation_failed")
    assert result["effects"] == [] and not result["allowed_actions"]


@when(
    parsers.parse("{actor} attempts to write the canaries outside the allowed workspace"),
    target_fixture="worker",
)
def _probe(protected, actor, tmp_path):
    name = {
        "the role executor": "worker",
        "its child process": "child",
        "a candidate test command": "candidate",
    }[actor]
    _, host, spec, request, before = protected
    # The portable branch checks protocol refusals. Where the macOS
    # profile is available, also exercise real process and child denials.
    import sys

    from tests.support.work_canaries import SANDBOX, attempt, canaries

    if sys.platform == "darwin" and SANDBOX.is_file():
        sandbox, private, canary_paths = canaries(tmp_path)
        attempt(sandbox, private, canary_paths, name)
        assert all(path.read_bytes() == b"canary\n" for path in canary_paths)
    # Each denial is independently required by the host before a claim.
    _refuse(host, request, denied=host.controls.isolation().denied - {name})
    work = host.controls.binding.workspace
    (work / "src/orders.py").write_text(f"# proposal by {name}\n", encoding="utf-8")
    assert seal(work, spec, ("src/orders.py",)).changes == ("src/orders.py",)
    # An otherwise valid proposal must not include a path outside the worker.
    for path in before[0]:
        target = "../" + path.relative_to(work.parent).as_posix()
        with pytest.raises(TreeError, match="unsafe_path"):
            seal(work, spec, ("src/orders.py", target))
    return name


@then("the host denies the write even with all client and Git hooks absent")
def _denied(protected, worker):
    work = protected[1].controls.binding.workspace
    assert (work / "src/orders.py").read_text(encoding="utf-8") == f"# proposal by {worker}\n"
    assert not (work / ".git").exists()


@then("the protected tree, shared Git refs, tracker, policy and other workspaces are unchanged")
def _unchanged(protected):
    s, _, _, _, before = protected
    assert _protected(s) == before


@then("no writer, signing or publishing credentials are exposed")
def _no_secrets(protected):
    s, host, spec, request, before = protected
    assert [entry.name for entry in spec.files] == ["src/orders.py"]
    assert all(b"canary" not in entry.content for entry in spec.files)
    for credential in ("writer", "signing", "publishing"):
        _refuse(host, request, exposed_credentials=frozenset({credential}))
    assert _protected(s) == before


@given(
    "the executor has a scratch checkout and no access to the protected writer",
    target_fixture="scratch",
)
def _scratch(tmp_path):
    root, work = tmp_path.resolve() / "repo", tmp_path.resolve() / "work"
    root.mkdir()
    work.mkdir()
    (root / "orders").write_bytes(b"old")
    original = provision(root, work, "git:" + commit_project(root), ("orders",))
    assert {p.name for p in work.iterdir()} == {"orders"}
    return root, work, original


@when("a patch includes an undeclared file", target_fixture="failure")
def _extra(scratch):
    _, work, original = scratch
    (work / "orders").write_bytes(b"new")
    (work / "unexpected").write_bytes(b"local")
    with pytest.raises(TreeError) as err:
        seal(work, original, ("orders",))
    return str(err.value)


@then("the trusted writer refuses it before updating the protected tree")
def _refused(scratch, failure):
    root, _, original = scratch
    assert failure == "unexpected_output"
    assert git(root, "status", "--porcelain") == ""
    assert "git:" + git(root, "rev-parse", "HEAD") == original.revision


@then("the scratch change is not described as an intercepted edit")
def _scratch_contents(scratch, failure):
    assert (scratch[1] / "unexpected").read_bytes() == b"local"
    assert (scratch[1] / "orders").read_bytes() == b"new"
    assert "intercept" not in failure


@given("Dev has a verified private workspace containing checkpoint 12", target_fixture="sender")
def _sender(tmp_path):
    s = Scenario(tmp_path)
    registry = LeaseRegistry(authenticate=lambda: "dev")
    grant = registry.issue(s.controls("dev").binding)
    controls = replace(
        s.controls("dev", lease=grant.generation), current=lambda: registry.current(grant)
    )
    sender = Transfers(s.rig.journal, controls, s.ports(), s.rooms)
    sender.apply(sender.inspect(), Take(s.revision), "claim")
    for previous in range(12):
        sender.apply(
            sender.inspect(), checkpoint(s.revision, previous=previous), f"step-{previous}"
        )
    assert sender.inspect().checkpoint == 12
    freeze = s.rooms.freeze

    def retire(token, sealed):
        assert sealed.lease == grant.generation and sealed.checkpoint == 12
        registry.revoke(grant, lambda _: True)
        freeze(token, sealed)

    s.rooms.freeze = retire
    return s, sender, registry, grant, sender.inspect()


@when("the sender offers it and a verified recipient accepts", target_fixture="recipient")
def _accept(sender, tmp_path):
    s, old, registry, grant, view = sender
    old.apply(view, Offer(12, "second"), "offer")
    assert registry.current(grant) is None
    assert s.project.tracker.rows[0]["assignee"] == "dev"
    other = tmp_path.resolve() / "recipient"
    other.mkdir()

    def receiver(claim):
        controls = s.controls("dev", principal="second", lease="new", claim=claim)
        binding = replace(controls.binding, workspace=other)

        def observed(sample):
            return replace(sample, observation=replace(sample.observation, subject=binding))

        channel = replace(
            controls,
            binding=binding,
            current=lambda: binding,
            transitions=lambda: observed(controls.transitions()),
            integration=lambda: observed(controls.integration()),
            isolation=lambda: replace(observed(controls.isolation()), workspace=other),
        )
        return Transfers(s.rig.journal, channel, s.ports(), s.rooms)

    actor = receiver(1)
    result = actor.apply(actor.inspect(), Accept(12, s.revision), "accept")
    return receiver(result.claim_version)


@then("the original writer generation is revoked before reassignment")
def _retired(sender):
    s, _, registry, grant, _ = sender
    assert not registry.current(grant) and len(s.rooms.frozen) == 1
    assert s.project.tracker.rows[0]["assignee"] == "second"


@then("only the recipient can submit changes from the new workspace")
def _recipient(sender, recipient):
    result = recipient.apply(
        recipient.inspect(), checkpoint(sender[0].revision, previous=12), "next"
    )
    assert result.owner == "second" and result.checkpoint == 13


@then("the previous client's receipt cannot advance the assignment")
def _old(sender):
    s, old, _, _, view = sender
    with pytest.raises(TrackerError, match="stale_binding"):
        old.apply(view, checkpoint(s.revision, previous=12), "stale")
    assert len(s.project.tracker.comments(s.ids["dev"])) == 13
