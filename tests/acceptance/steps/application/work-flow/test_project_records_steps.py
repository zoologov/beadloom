"""Exercise the real project book, issue projection, approval and completion checks."""

from __future__ import annotations

import hashlib
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass, replace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.flow_controls import control_rig
from tests.support.in_memory_graph import add_edge, add_node
from tests.support.plan_authority import PlanningRig
from tests.support.project_records import book
from tests.support.project_records import problem as finding
from tests.support.role_authority import B, C, Scenario, green, publication
from tests.support.transfer_authority import Fixture, prepared
from tests.support.work_protocol import cli, mcp, role_host

from beadloom.application.work.catalog import templates
from beadloom.application.work.item import Item
from beadloom.application.work.plan_model import Artifact, Delivery, PlanningError, PlanNode
from beadloom.application.work.policy import read_policy
from beadloom.application.work.project_model import Outcome, Resolution
from beadloom.application.work.role_model import Review, Rework
from beadloom.application.work.tracker import ProjectChange, TrackerError
from beadloom.doc_sync.issue_numbers import read_log_numbers
from beadloom.infrastructure.db import create_schema
from beadloom.infrastructure.work_host.journal import Journal

scenarios("../../../application/work-flow/project_records.feature")


def _home(s):
    return s.rig.controls.root / "development"


def _intake(key="ORD-17", outcome="accurate-order-counts"):
    return ProjectChange("shop", key, outcome, (), "intake", observations=(finding(),))


def _command(s, role="dev", issues=()):
    host = role_host(s, role)
    view = cli(s.rig.controls.root, {"task": s.ids[role]}, host)
    req = dict(view["requests"]["checkpoint"], request_id="observation")
    req["input"].update(
        done=["Checked counts"],
        decisions=["D1"],
        questions=[],
        blockers=[],
        issues=[
            {key: value for key, value in asdict(i).items() if value is not None} for i in issues
        ],
        next_action="Verify counts",
    )
    return host, req


@dataclass(frozen=True)
class _Model:
    project: str
    key: str
    outcome: str
    goal: str
    acceptance: str
    path: str
    refs: tuple[str, ...]
    roles: tuple[str, ...]


@dataclass(kw_only=True)
class _Initial(Fixture):
    model: _Model
    kind: str


_MODELS = {
    "order service": _Model(
        "shop",
        "ORD-17",
        "accurate-totals",
        "Count refunded orders",
        "Keep repeated IDs.",
        "orders.py",
        ("orders", "refunds"),
        ("dev", "test", "review", "tech-writer"),
    ),
    "library": _Model(
        "codec",
        "LIB-3",
        "unicode-support",
        "Preserve Unicode in the codec",
        "Non-ASCII input round trips.",
        "codec.py",
        ("utf8",),
        ("dev", "test"),
    ),
    "documentation": _Model(
        "manual",
        "DOC-8",
        "offline-install",
        "Explain offline setup",
        "Every command links to its reference.",
        "guide.md",
        ("guide", "installation", "cli-reference"),
        ("tech-writer",),
    ),
}


def _records(initial):
    model = initial.model
    records = book(initial.rig, model.key)
    records.outcomes = (Outcome(model.outcome, model.goal, "P0", model.project + "-owner"),)
    return records


@given(
    parsers.parse("a new {project} project using the {route} route without client files"),
    target_fixture="initial",
)
def _new(tmp_path, project, route):
    model = _MODELS[project]
    folder = tmp_path / model.project
    controls = control_rig(folder)
    root = controls.root
    (root / model.path).write_text("# " + model.goal, encoding="utf-8")
    (root / ".beadloom/config.yml").write_text(
        f"work: {{version: 1, project_id: {model.project}}}\n",
        encoding="utf-8",
    )
    controls.binding = replace(
        controls.binding, project=model.project, key=model.key, policy=read_policy(root).digest
    )
    for field in ("transitions", "integration", "isolation"):
        provider = getattr(controls, field)
        observation = replace(provider.observation, subject=controls.binding)
        setattr(controls, field, replace(provider, observation=observation))
    with closing(sqlite3.connect(root / ".beadloom/beadloom.db")) as db, db:
        create_schema(db)
        for ref in model.refs:
            add_node(db, ref, "feature")
        for child in model.refs[1:]:
            add_edge(db, child, model.refs[0], "part_of")
    journal = Journal.initialise(
        folder.resolve() / "private", model.project, controls.binding.epoch
    )
    initial = _Initial(
        rig=PlanningRig(controls, journal, {}, {}),
        model=model,
        kind={"full": "feature", "BRIEF": "task"}[route],
    )
    assert not (root / ".claude").exists() and not (root / "AGENTS.md").exists()
    return initial


@when("trusted setup provisions the project and the operator starts planning")
def _setup(initial):
    initial.records = _records(initial)
    initial.records.initialise()
    model, rig = initial.model, initial.rig
    assert not rig.service().inspect().approvals and not initial.tracker.read()
    assert not initial.records.check().numbers
    graph = tuple(
        PlanNode(role, role, model.refs, model.roles[i - 1 : i] if i else ())
        for i, role in enumerate(model.roles)
    )
    axes = (
        "| Axis | Node | Sites | Owns unread | In scope | Why |\n"
        "|---|---|---|---|---|---|\n"
        + "".join(
            f"| branches | {ref} | observed | none | yes | approved |\n" for ref in model.refs
        )
    )
    specs = templates()
    for name in ("RFC", "BRIEF"):
        specs[name] = specs[name].replace("## Axes\n\n", "## Axes\n\n" + axes + "\n")
    delivery = Delivery(
        goal=model.goal,
        acceptance=(model.acceptance,),
        constraints=("Keep the public API.",),
        allowed_paths=(model.path,),
        required_checks=(model.outcome,),
    )
    stages = {"scope": ("SCOPE",)}
    if initial.kind == "feature":
        stages.update(prd=("PRD",), rfc=("RFC",), context_plan=("CONTEXT", "PLAN"))
    else:
        stages.update(brief=("BRIEF",))
    service = rig.service()
    for stage, names in stages.items():
        terminal = stage in ("brief", "context_plan")
        rig.artifacts[stage] = Artifact(
            key=model.key,
            stage=stage,
            kind=initial.kind,
            outcome=model.outcome,
            refs=model.refs,
            issues=(),
            documents=tuple(
                (name, (model.goal + "\n\n" + specs.get(name, "")).encode()) for name in names
            ),
            graph=graph if terminal else (),
            delivery=delivery if terminal else None,
        )
        binding = dict(project=model.project, key=model.key)
        service.apply(replace(rig.draft(service, stage, "submit-" + stage), **binding))
        token = "approve-" + stage
        decision = rig.approve(service, stage, token)
        rig.decisions[token] = replace(rig.decisions[token], **binding)
        service.apply(replace(decision, **binding))
    assert "create" in service.inspect().actions


@then("the project has ROADMAP.md, Issues.md and a bound Issues directory")
def _files(initial):
    home = _home(initial)
    assert (home / "ROADMAP.md").is_file() and (home / "Issues.md").is_file()
    assert list((home / "Issues").iterdir()) == [] and initial.records.check().numbers == ()


@then("the templates include ROADMAP, ISSUES and ISSUE without local product names")
def _templates(initial):
    for name in ("ROADMAP", "ISSUES", "ISSUE"):
        result = cli(initial.rig.controls.root, {"entry": "templates", "document": name})
        assert result["document"] == name and result["content"].strip()
        assert all(
            word not in result["content"].lower()
            for word in (
                "beadloom",
                "shop",
                "claude",
                "ord-17",
                initial.model.key.lower(),
                initial.model.outcome,
            )
        )


@then("the planner must link the work to an approved outcome before activation")
def _unlinked(initial):
    alternate = _records(initial)
    alternate.outcomes = alternate.outcomes[1:]
    initial.records = alternate
    with pytest.raises(TrackerError, match="outcome_conflict"):
        initial.activate()
    assert not initial.tracker.read()


@then("the project may start with an empty index and no observations")
def _empty(initial):
    initial.records = _records(initial)
    created = initial.activate()
    model = initial.model
    expected = set(model.roles) | ({"parent"} if initial.kind == "feature" else set())
    assert created.key == model.key and created.tasks.keys() == expected
    assert not initial.records.check(model.key).numbers
    with initial.rig.journal.locked() as tx:
        item = Item.unpack(tx.read(model.key).payload)
        assert item.approval.outcome == model.outcome and item.approval.goal == model.goal
        assert item.approval.allowed_paths == (model.path,)
        assert all(spec.refs == model.refs for spec in item.approval.assignments)
    roadmap = (_home(initial) / "ROADMAP.md").read_text(encoding="utf-8")
    assert model.key in roadmap and model.goal in roadmap and model.outcome in roadmap
    assert not read_log_numbers((_home(initial) / "Issues.md").read_text(encoding="utf-8")).defined


@given(
    "a planner finds a missing requirement before an assignment exists", target_fixture="proposal"
)
def _before(tmp_path):
    p = prepared(tmp_path, issues=(), approve=False)
    p.records = book(p.rig)
    p.records.initialise()
    return p


@when("the planner records the observation in the scope submission")
def _submit(proposal):
    rig = proposal.rig
    for _ in range(2):
        proposal.records.intake("found", _intake())
    rig.artifacts["scope"] = replace(rig.artifacts["scope"], issues=(1,))
    session = rig.service()
    session.apply(rig.draft(session, "scope", "proposal"))


@then("the writer records the issue with its project key and evidence")
def _observed(proposal):
    home = _home(proposal)
    assert proposal.records.check().numbers == (1,)
    assert (home / "Issues.md").read_text(encoding="utf-8").count("Issues/0001.md") == 1
    text = (home / "Issues/0001.md").read_text(encoding="utf-8")
    assert (
        text.count("verified-regression") == 1
        and "ORD-17" in text
        and "Expected 1. Observed 0." in text
    )


@then("no implementation task, priority change or approval is implied")
def _unapproved(proposal):
    view = proposal.rig.service().inspect()
    assert not view.approvals and view.draft.stage == "scope" and "create" not in view.actions
    assert not proposal.tracker.read()
    text = (_home(proposal) / "ROADMAP.md").read_text(encoding="utf-8")
    assert "accurate-order-counts · P0 · owner-1" in text and "proposed" in text
    # Owner approval of a plan omitting that observation still cannot create work.
    rig = proposal.rig
    planner = rig.service()
    planner.apply(rig.approve(planner, "scope", "scope-approval"))
    with pytest.raises(PlanningError, match="scope_changed"):
        rig.draft(planner, "brief", "brief")
    rig.artifacts["scope"] = replace(rig.artifacts["scope"], issues=())
    planner.apply(rig.draft(planner, "scope", "empty"))
    planner.apply(rig.approve(planner, "scope", "empty-scope"))
    planner.apply(rig.draft(planner, "brief", "brief"))
    planner.apply(rig.approve(planner, "brief", "brief-approval"))
    with pytest.raises(TrackerError, match="unlinked_observations"):
        proposal.activate()
    assert not proposal.tracker.read()


def _files_before(s):
    paths = (_home(s) / "ROADMAP.md", _home(s) / "Issues.md")
    return [(p.read_bytes(), p.stat().st_mtime_ns) for p in paths]


@given(
    "an assigned task has no change to strategy, status, blockers or known findings",
    target_fixture="unchanged",
)
def _assigned(tmp_path):
    s = Scenario(tmp_path)
    s.take("dev", at=B)
    return s, _files_before(s), s.records.check().digest


@when("the caller submits a checkpoint with an explicit empty issues list", target_fixture="saved")
def _no_change(unchanged):
    s, _, _ = unchanged
    host, req = _command(s)
    assert req["input"]["issues"] == []
    saved = cli(s.rig.controls.root, req, host, write=True)
    assert mcp(s.rig.controls.root, req, role_host(s, "dev"), write=True) == saved
    return saved


@then("the authority verifies both project records and names the versions checked")
def _version(unchanged, saved):
    s, before, version = unchanged
    assert {"destination": "records", "state": "verified"} in saved["effects"]
    assert saved["record_digests"] == {
        name: "sha256:" + hashlib.sha256(body).hexdigest()
        for name, (body, _) in zip(("ROADMAP.md", "Issues.md"), before, strict=True)
    }
    read = mcp(s.rig.controls.root, {"task": s.ids["dev"]}, role_host(s, "dev"))
    assert (
        read["version"] == saved["version"]
        and read["record_digest"] == version == book(s.rig).check().digest
    )


@then("neither record is rewritten and no issue number is allocated")
def _unchanged(unchanged):
    s, before, _ = unchanged
    assert _files_before(s) == before and s.records.check().numbers == ()


@then("omitting the issues field is rejected")
def _omit(unchanged):
    s, before, _ = unchanged
    host, req = _command(s)
    del req["input"]["issues"]
    rows = s.project.tracker.read()
    assert (
        mcp(s.rig.controls.root, dict(req, request_id="omit"), host, write=True)["outcome"]
        == "invalid"
    )
    assert s.project.tracker.read() == rows and _files_before(s) == before


@given(
    "an independent review of ORD-17 reports a refunded order counted as zero at B",
    target_fixture="rejected",
)
def _at_b(tmp_path):
    s = Scenario(tmp_path)
    s.through_test()
    s.take("review")
    host, req = _command(s, "review", (finding(),))
    assert req["input"]["candidate"] == B and req["input"]["issues"][0]["observed"] == "0"
    return s, host, req


@when(
    "the authority records the finding and a replacement executor inspects the task",
    target_fixture="replacement",
)
def _replace(rejected):
    s, host, req = rejected
    root = s.rig.controls.root
    saved = cli(root, req, host, write=True)
    assert saved["outcome"] == "ok", saved
    s.verdict = "request_changes"
    reviewer = s.coordinator("review")
    verdict = reviewer.apply(
        reviewer.inspect(),
        Review(B, "request_changes", ("R1",), ("proof-review.verdict",)),
        s.request(),
    )
    lead = s.coordinator()
    lead.apply(lead.inspect(), Rework(B, verdict.request), s.request())
    new = role_host(s, "dev", principal="replacement", claim=2, lease="new")
    selector = {"task": s.ids["dev"]}
    view = mcp(root, selector, new)
    assert cli(root, selector, new) == view
    return saved, view


@then("it resolves the approved outcome and one issue with the expected count of one")
def _read(rejected, replacement):
    s, _, _ = rejected
    _, view = replacement
    assert view["roadmap_outcome"] == "accurate-order-counts" and view["rework_findings"] == ["R1"]
    assert view["issues"] == view["unresolved_issues"] == [1]
    (record,) = view["issue_records"]
    assert record["number"] == 1 and record["path"] == "development/Issues/0001.md"
    (observed,) = record["observations"]
    assert (observed["observed"], observed["expected"]) == ("0", "1")
    assert observed["candidate"] == B and observed["evidence_id"] == "verified-regression"
    path = s.rig.controls.root / record["path"]
    assert record["digest"] == "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    text = path.read_text(encoding="utf-8")
    assert B in text and "Expected 1. Observed 0." in text and s.ids["review"] in text
    with pytest.raises(TrackerError, match="unresolved_issues"):
        s.records.require_close("ORD-17", B)


@then("retrying the same request creates no additional record")
def _replay(rejected, replacement):
    s, host, req = rejected
    before = s.records.check()
    assert mcp(s.rig.controls.root, req, host, write=True) == replacement[0]
    assert before == book(s.rig).check() and before.numbers == (1,)


@then("a verified correction at C keeps the same number and original evidence")
def _correct(rejected, replacement):
    s, host, req = rejected
    s.finish("dev", principal="replacement", claim=2, lease="new", at=C)
    s.finish("test", claim=2, lease="fresh-test")
    s.records.decide("fix", Resolution(1, "fixed", "Count refunds", "reviewer", "verified-fix", C))
    s.records.require_close("ORD-17", C)
    fresh = role_host(s, "review", claim=2, lease="fresh-review")
    review = mcp(s.rig.controls.root, {"task": s.ids["review"]}, fresh)
    assert review["candidate"] == C and review["required_resolutions"] == ["R1"]
    assert "issue_records" not in review
    assert "ACTIVE" not in review["document_paths"]
    assert "Checked counts" not in str(review)
    s.review(claim=2, lease="fresh-review")
    # Replay must retain the versions checked at B, even after the correction at C.
    index = (_home(s) / "Issues.md").read_bytes()
    assert (
        replacement[0]["record_digests"]["Issues.md"]
        != "sha256:" + hashlib.sha256(index).hexdigest()
    )
    assert cli(s.rig.controls.root, req, host, write=True) == replacement[0]
    body = (_home(s) / "Issues/0001.md").read_text(encoding="utf-8")
    assert "verified-fix" in body and body.count("verified-regression") == 1 and B in body
    assert s.records.check("ORD-17").numbers == (1,) and not s.records.check().blocking


@then("the roadmap cannot claim a merge or release on test evidence alone")
def _no_delivery(rejected):
    text = (_home(rejected[0]) / "ROADMAP.md").read_text(encoding="utf-8")
    assert "in progress" in text and "merged" not in text and "released" not in text


@given("a numbered issue was written but its index update failed", target_fixture="cut")
def _cut(tmp_path, monkeypatch):
    s = Scenario(tmp_path)
    s.take("dev", at=B)
    host, req = _command(s, issues=(finding(),))
    req["input"]["offer_to"] = "incoming"
    original = s.records.write

    def fail(name, old, new):
        if name == "Issues.md":
            raise OSError("interrupted index")
        original(name, old, new)

    with monkeypatch.context() as patch:
        patch.setattr(s.records, "write", fail)
        result = cli(s.rig.controls.root, req, host, write=True)
    assert result["outcome"] == "partial" and "records" in result["missing"], result
    path = _home(s) / "Issues/0001.md"
    assert path.is_file() and "0001.md" not in (_home(s) / "Issues.md").read_text(encoding="utf-8")
    return s, req, path.read_bytes()


@when("the sender attempts to offer the checkpoint", target_fixture="pending")
def _retry_offer(cut):
    s, req, _ = cut
    return mcp(s.rig.controls.root, {"task": req["task"]}, role_host(s, "dev"))


@then("the authority blocks the transfer and identifies the partial effect")
def _incomplete(cut, pending):
    s, req, _ = cut
    assert pending["allowed_actions"] == ["checkpoint"] and "records" in pending["missing"]
    other = role_host(s, "dev", principal="incoming", lease="replacement")
    denied = mcp(s.rig.controls.root, {"task": req["task"]}, other)
    assert denied["reason"] == "item_busy" and not denied["allowed_actions"]


@when("the original request resumes after repair")
def _resume(cut, pending):
    s, req, _ = cut
    resumed = pending["requests"]["checkpoint"]
    assert resumed["input"] == req["input"] and resumed["request_id"] == req["request_id"]
    result = mcp(s.rig.controls.root, resumed, role_host(s, "dev"), write=True)
    assert result["offered_to"] == "incoming" and result["checkpoint"] == 2


@then("one record and one matching index entry exist for the original number")
def _one(cut):
    s, req, original = cut
    assert (_home(s) / "Issues/0001.md").read_bytes() == original
    assert (_home(s) / "Issues.md").read_text(encoding="utf-8").count("Issues/0001.md") == 1
    assert (
        book(s.rig).check().numbers == (1,) and len(s.project.tracker.comments(req["task"])) == 2
    )


def _completion(s):
    root = s.rig.controls.root
    cert = s.coordinator().certificate()
    s.channel = publication(cert)
    s.remote = green(cert)
    view = cli(root, {"key": "ORD-17"}, role_host(s))
    return dict(view["requests"]["complete"], request_id="done")


@given(parsers.parse("all required code checks pass and {problem}"), target_fixture="invalid")
def _invalid(tmp_path, problem):
    fixture = prepared(tmp_path, "feature", issues=(), issue_log=True)
    s = Scenario(tmp_path, "feature", project=fixture)
    s.through_docs()
    home = _home(s)
    missing = "the roadmap is missing"
    priority = "the approved outcome has been silently reprioritised"
    milestone = "a roadmap milestone contradicts the verified delivery state"
    collection = "the Issues collection was removed from configuration"
    index = "a numbered record has no matching index entry"
    fix = "a claimed fix has no current evidence"
    omitted = "a required finding was omitted by an empty checkpoint list"
    deferred = "an acceptance blocker was deferred without an authorised decision"
    if problem in (index, fix, deferred, collection):
        s.records.intake("found", _intake())
        change = Resolution(1, "fixed", "Correct", "independent", "verified-now", B)
        if problem == deferred:
            change = replace(change, status="deferred", revisit="Next approval")
        s.records.decide("valid", change)
    command = _completion(s)
    reason = "project_record_conflict"
    path = home / "ROADMAP.md"
    if problem == missing:
        path.unlink()
    elif problem == priority:
        s.records.outcomes = (
            replace(s.records.outcomes[0], priority="P3"),
            *s.records.outcomes[1:],
        )
        reason = "outcome_conflict"
    elif problem == milestone:
        path.write_text(
            path.read_text(encoding="utf-8").replace("in progress", "released"), encoding="utf-8"
        )
    elif problem == collection:
        assert (home / "Issues.md").is_file() and (home / "Issues/0001.md").is_file()
        config = s.rig.controls.root / ".beadloom/config.yml"
        before = config.read_text(encoding="utf-8")
        assert "issue_log:" in before
        config.write_text(before.split("issue_log:")[0], encoding="utf-8")
        reason = "policy_changed"
    elif problem == index:
        (home / "Issues.md").write_text("# Project issues\n", encoding="utf-8")
        assert (home / "Issues/0001.md").exists()
    elif problem in (fix, deferred):
        s.records.verify = lambda decision: False
        reason = "unverified_disposition"
    elif problem == omitted:
        s.records.findings = lambda key, candidate: frozenset({"verified-regression"})
        reason = "missing_finding"
    else:
        pytest.fail(problem)
    return s, command, reason, s.project.tracker.read()


@when("a caller requests completion through the CLI or generic bridge", target_fixture="result")
def _complete(invalid):
    s, command, _, _ = invalid
    return mcp(s.rig.controls.root, command, role_host(s), write=True)


@then("the workflow Gate identifies the missing or contradictory evidence")
def _refusal(invalid, result):
    assert result["outcome"] == "refused" and result["reason"] == invalid[2], result
    assert result["missing"] == [invalid[2]]


@then("the item stays open")
def _open(invalid):
    s, _, _, before = invalid
    assert s.project.tracker.read() == before
    assert next(row for row in before if row["id"] == s.ids["parent"])["status"] == "open"


@given("all required evidence for an item is verified", target_fixture="case")
def _green(tmp_path):
    s = Scenario(tmp_path, "feature")
    s.through_docs()
    return s


@given("an issue owned by an unrelated outcome is still open")
def _other(case):
    book(case.rig, "ORD-18").intake("other", _intake("ORD-18", "delivery"))


@when("the coordinator reconciles both records")
def _reconcile(case):
    req = _completion(case)
    answer = cli(case.rig.controls.root, req, role_host(case), write=True)
    assert answer["outcome"] == "ok" and answer["item"] == "ORD-17"


@then("the unrelated issue stays open without blocking the current item")
def _independent(case):
    assert book(case.rig).check("ORD-17").blocking == ()
    assert book(case.rig, "ORD-18").check("ORD-18").blocking == (1,)
    assert (
        next(r for r in case.project.tracker.read() if r["id"] == case.ids["parent"])["status"]
        == "closed"
    )
