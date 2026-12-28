"""Verify a detached publication on a clean Git clone with no tracker or local journal."""

from __future__ import annotations

import json
from dataclasses import replace

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.gate_workflow import workflow_step
from beadloom.application.work.acceptance import require_protected
from beadloom.application.work.item import Item
from beadloom.application.work.role_model import Complete, Finish
from beadloom.application.work.tracker import TrackerError
from beadloom.services.cli import main
from tests.support.committed_project import git
from tests.support.order_journey import _commit
from tests.support.role_authority import B, C, Scenario, green, publication
from tests.support.transfer_authority import prepared
from tests.support.work_protocol import catalog, cli

scenarios("../../../application/ci-gate/enforced_gate.feature")


def _gate(root, channel):
    result = CliRunner().invoke(
        main, ["ci", "--project", str(root), "--format", "json"], obj={"work_gate": channel}
    )
    report = json.loads(result.stdout)
    (step,) = [row for row in report["steps"] if row["name"] == "workflow"]
    return result.exit_code, report, step


@pytest.fixture(scope="module")
def published(tmp_path_factory):
    parent = tmp_path_factory.mktemp("writer")
    s = Scenario(parent, project=prepared(parent, versioned=True, issues=()))
    root = s.rig.controls.root
    (root / "src/orders.py").write_bytes(b"def count(rows): return len(set(rows))\n")
    head = _commit(root, ["src/orders.py"], "candidate")
    s.finish("dev", at=head)
    s.finish("test")
    s.review()
    s.finish("tech-writer")
    return root, s.coordinator().certificate()


@given("the protected project requires a workflow decision", target_fixture="direct")
@given("the workflow step is mandatory for this project", target_fixture="runner")
def _clone(published, tmp_path):
    source, cert = published
    git(tmp_path, "clone", "--quiet", "--local", str(source), "runner")
    root = (tmp_path / "runner").resolve()
    assert "git:" + git(root, "rev-parse", "HEAD") == cert.candidate
    return root, cert


@given(
    parsers.re(
        r"(?P<condition>(?:the verified|the candidate contains|the only review|the PR deletes"
        r"|only an untrusted|the trusted evidence|sealed workspace|the isolation record).+)"
    ),
    target_fixture="provider",
)
def _case(runner, condition):
    root, cert = runner
    if condition.startswith("the verified"):
        return publication(cert), "obligations verified"
    if condition.startswith("the candidate contains"):
        (root / "unapproved").write_bytes(b"extra")
        head = _commit(root, ["unapproved"], "outside approved scope")
        changed = replace(cert, candidate=head, paths=(*cert.paths, "unapproved"))
        return publication(changed), "scope_conflict"
    if condition.startswith("the only review"):
        (review,) = cert.reviews
        stale = replace(review, subject=replace(review.subject, candidate=cert.base))
        return publication(replace(cert, reviews=(stale,))), "independent_review_required"
    if condition.startswith("the PR deletes"):
        config = ".beadloom/config.yml"
        (root / config).unlink()
        # Keep the local drift check on the original head.
        channel = publication(cert)
        code, report, step = _gate(root, channel)
        assert code == 1 and not report["ok"]
        assert step["status"] == "FAIL" and "policy_changed" in step["summary"]
        # Now bind the actual PR head. The trusted scope stays unchanged.
        # The Git diff must reject the protected path before reading the certificate.
        head = _commit(root, [config], "delete the mandatory workflow policy")
        assert head == "git:" + git(root, "rev-parse", "HEAD")
        assert git(root, "diff", "--name-status", cert.candidate[4:], head[4:]) == "D\t" + config
        target = replace(channel.current(root), candidate=head)
        return replace(channel, current=lambda _: target), "candidate_diff_conflict"
    if condition.startswith("only an untrusted"):
        (root / "evidence.json").write_bytes(b'{"verdict":"PASS"}')
        return publication(cert, load=lambda _: None), "certificate_unavailable"
    if condition.startswith("the trusted evidence"):
        return None, "workflow_provider_unavailable"
    if condition.startswith("sealed workspace"):
        channel = publication(cert, verified=lambda p: p.rule != "workspace.seal")
        return channel, "unverified:workspace.seal"
    assert condition.startswith("the isolation record")
    record = cert.obligations[-1]
    assert record.rule == "isolation.history"
    stale = replace(record, subject=replace(record.subject, candidate=cert.base))
    changed = replace(cert, obligations=(*cert.obligations[:-1], stale))
    return publication(changed), "stale_final_duty"


@when(
    "a clean CI runner evaluates the proposed candidate without the local tracker",
    target_fixture="verdict",
)
def _run(runner, provider):
    root, _ = runner
    assert not (root / ".beads").exists() and not (root / "private").exists()
    return _gate(root, provider[0])


@then(parsers.parse('the workflow step reports "{outcome}" and the reason'))
def _outcome(verdict, provider, outcome):
    step = verdict[2]
    assert step["status"] == outcome, step
    assert provider[1] in step["summary"]


@then(parsers.parse("the Gate exits {code:d}"))
def _exit(verdict, code):
    assert verdict[0] == code and verdict[1]["ok"] == (code == 0), verdict[1]["steps"]


@then("no required remote job depends on its own final result")
def _not_circular(runner, verdict):
    _, cert = runner
    assert "workflow" not in dict(cert.tests)
    assert "protected_check" not in verdict[2]["summary"]
    with pytest.raises(TrackerError, match="stale_head"):
        require_protected(cert, None, (("workflow", "trusted-ci"),))


@given(
    "the trusted writer submitted a verified candidate to the protected verifier",
    target_fixture="verified",
)
@given("the local Gate passed and the suite is a separate required job", target_fixture="verified")
def _verified(tmp_path):
    s = Scenario(tmp_path)
    cert = s.through_docs()
    s.channel = publication(cert)
    assert workflow_step(s.rig.controls.root, s.channel).status == "PASS"
    return s, cert


@given("review and CI passed for that candidate")
def _verified_remote(verified):
    s, cert = verified
    assert cert.reviews[0].action == "approve"
    s.remote = green(cert)
    require_protected(cert, s.remote, s.controls().integration().required)


@when("the base changes before the authorised integration")
def _base(verified):
    s, _ = verified
    s.remote = replace(s.remote, base=C)


@then("the target update is refused until the new candidate is verified")
def _target(verified):
    s, cert = verified
    with pytest.raises(TrackerError, match="stale_head"):
        require_protected(cert, s.remote, s.controls().integration().required)


def _cannot_complete(s, reason):
    c = s.coordinator()
    with pytest.raises(TrackerError, match=reason):
        c.apply(c.inspect(), Complete(B), "early")
    assert s.coordinator().inspect().actions == ("complete",)
    assert "WORK COMPLETE" not in str(s.project.tracker.read())


@then("the old success cannot be used for completion")
def _expired(verified):
    _cannot_complete(verified[0], "stale_head")


@when("an agent asks to complete the item before that job reports")
def _pending(verified):
    s, cert = verified
    head = green(cert)
    s.remote = replace(head, checks=head.checks[:1])
    _cannot_complete(s, "protected_check:suite")


@then("the item stays open and the missing check is named")
def _open(verified):
    s, _ = verified
    assert s.coordinator().inspect().actions == ("complete",)
    assert s.controls().integration().required[-1] == ("suite", "runner")


@then("a successful check from an earlier head cannot satisfy it")
def _old_head(verified):
    s, cert = verified
    head = green(cert)
    gate, suite = head.checks
    s.remote = replace(head, checks=(gate, replace(suite, candidate=C)))
    _cannot_complete(s, "protected_check:suite")


@given(
    "a candidate was produced without any Beadloom commands or Git hooks",
    target_fixture="unverified",
)
def _direct(direct):
    root, cert = direct
    assert not (root / ".git/hooks/pre-commit").exists()
    (root / "src/orders.py").write_bytes(b"def count(rows): return 1\n")
    head = _commit(root, ["src/orders.py"], "direct change")
    return replace(cert, candidate=head)


@when("the candidate reaches the protected integration boundary", target_fixture="decision")
def _direct_check(direct, unverified):
    return _gate(direct[0], publication(unverified, load=lambda _: None))


@then("missing workflow evidence stops integration")
def _refused(decision):
    assert decision[0] == 1 and "certificate_unavailable" in decision[2]["summary"]


@then("a neutral or skipped job cannot replace an explicit passing decision")
def _neutral(unverified):
    head = green(unverified)
    gate, suite = head.checks
    for status in ("neutral", "skipped"):
        with pytest.raises(TrackerError, match="protected_check:workflow"):
            require_protected(
                unverified,
                replace(head, checks=(replace(gate, outcome=status), suite)),
                (("workflow", "trusted-ci"),),
            )


@given(
    "the first inspection finds an existing patch inside the requested scope",
    target_fixture="intake",
)
def _intake(tmp_path):
    s = Scenario(tmp_path, project=prepared(tmp_path, versioned=True, issues=()))
    root = s.rig.controls.root
    (root / "notes").write_bytes(b"keep")
    (root / "src/orders.py").write_bytes(b"def count(rows): return 2\n")
    diff = git(root, "diff", "--", "src/orders.py")
    assert "+def count" in diff
    # Record the source before the first claim. The imported commit keeps a
    # distinct author and the identity of the exact dirty input.
    origin = (git(root, "rev-parse", "HEAD"), git(root, "hash-object", "src/orders.py"))
    assert git(root, "diff", "--name-only") == "src/orders.py"
    return s, root, diff, origin


@given("the project requires a failing test recorded before implementation")
def _red(intake):
    s, _, _, _ = intake

    def prior_evidence(subject, rule):
        if rule == "dev.red":
            # A real failing result on the original revision cannot be borrowed
            # by the later claim. Other duties still receive current evidence.
            assert subject.candidate != subject.base
            return s.measure(replace(subject, candidate=subject.base), rule)
        return s.measure(subject, rule)

    s.sources = replace(s.sources, measure=prior_evidence)


@when(
    "the executor claims the task after the edit and submits a passing test", target_fixture="late"
)
def _late(intake):
    s, root, _, (_, blob) = intake
    head = _commit(root, ["src/orders.py"], "import prior patch\n\nIntake-Blob: " + blob)
    actor = s.take("dev", at=head)
    assert actor.inspect().candidate == head
    with pytest.raises(TrackerError) as err:
        actor.apply(actor.inspect(), Finish(head), "only-green")
    return str(err.value)


@then("the existing patch remains attributed to its original state")
def _original(intake):
    s, root, diff, (base, blob) = intake
    with s.rig.journal.locked() as tx:
        item = Item.unpack(tx.read(s.rig.controls.binding.key).payload)
    assert item is not None
    assert item.base == "git:" + base
    commit = item.candidate.removeprefix("git:")
    assert commit == git(root, "rev-parse", "HEAD")
    assert git(root, "rev-parse", commit + "^") == base
    assert git(root, "rev-parse", commit + ":src/orders.py") == blob
    assert (
        git(root, "show", "-s", "--format=%(trailers:key=Intake-Blob,valueonly)", commit) == blob
    )
    assert git(root, "show", "-s", "--format=%ae", commit) == "test@example.invalid"
    assert item.claims[s.ids["dev"]].owner == s.controls("dev").binding.principal
    assert (
        git(root, "diff", s.rig.controls.binding.base[4:], "HEAD", "--", "src/orders.py") == diff
    )


@then("acceptance is refused for missing prior evidence")
def _denied(intake, late):
    assert late == "unverified:dev.red"
    assert not intake[0].coordinator().inspect().finished


@then("no unrelated local edit is changed")
def _unrelated(intake):
    assert (intake[1] / "notes").read_bytes() == b"keep"


@given("the trusted binding requires a project-wide conversion", target_fixture="legacy")
def _legacy(tmp_path):
    control = tmp_path / ".beadloom"
    control.mkdir()
    (control / "flow.yml").write_bytes(b"tools: [claude]\n")
    return tmp_path


@when("a caller attempts a workflow mutation in the new release", target_fixture="blocked")
def _mutation(legacy):
    return cli(
        legacy,
        dict(
            contract_version=1,
            action="claim",
            project="shop",
            task="shop-1",
            expected_version=1,
            expected_claim_version=0,
            authority_epoch="old",
            context_receipt="old",
            request_id="first",
            input={"candidate": B},
        ),
        write=True,
    )


@then(parsers.parse('the result is unavailable with reason "{reason}"'))
def _unavailable(blocked, reason):
    assert blocked["outcome"] == "unavailable" and blocked["reason"] == reason


@then("inspection and migration diagnostics remain available")
def _diagnostics(legacy):
    assert cli(legacy, {})["allowed_actions"] == []
    step = _gate(legacy, None)[2]
    assert step["status"] == "SKIP" and "migration_required" in step["summary"]


@then("no old tool, fallback writer or passing workflow result is available")
def _no_fallback(legacy, published):
    names = {t.name for t in catalog(legacy)}
    assert not names.intersection({"task_init", "checkpoint", "bead_context", "complete_bead"})
    code, _, step = _gate(legacy, publication(published[1]))
    assert code == 1 and step["status"] == "FAIL" and "migration_required" in step["summary"]
    assert not (legacy / ".beads").exists()
