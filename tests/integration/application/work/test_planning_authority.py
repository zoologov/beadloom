"""Scope decisions, versioned approval chains and replays across process lifetimes."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

import pytest
from tests.support.plan_authority import planning_rig

from beadloom.application.work.plan_model import PlanningError, PlanNode
from beadloom.infrastructure.work_host.journal import JournalError

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize("kind", ["task", "chore", "bug", "feature", "epic"])
def test_only_the_terminal_approval_allows_allocation(tmp_path: Path, kind: str) -> None:
    fixture = planning_rig(tmp_path, kind)
    stages = (
        ("scope", "prd", "rfc", "context_plan")
        if kind in ("feature", "epic")
        else ("scope", "brief")
    )
    for i, stage in enumerate(stages):
        service = fixture.service()
        view = service.inspect()
        assert view.version == 2 * i and view.next_stage == stage
        assert "create" not in view.actions
        assert view.draft is None
        submitted = service.apply(fixture.draft(service, stage, "submit-" + stage))
        assert submitted.version == 2 * i + 1
        assert "create" not in service.inspect().actions
        with pytest.raises(PlanningError, match="approval_required"):
            service.authorise_creation(service.inspect(), submitted.digest)
        decision = fixture.approve(service, stage, "approve-" + stage)
        agreed = service.apply(decision)
        assert agreed.version == 2 * i + 2
        assert agreed.digest == submitted.digest
    final = fixture.service()
    ready = final.inspect()
    assert "create" in ready.actions
    assert final.authorise_creation(ready, agreed.digest) == fixture.artifacts[stages[-1]]
    assert not (fixture.controls.root / ".beads").exists()


def test_replay_precedes_version_comparison_but_not_identity(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    req = fixture.draft(service, "scope", "lost-response")
    receipt = service.apply(req)
    service.apply(fixture.approve(service, "scope", "confirm"))
    restarted = fixture.service()
    assert restarted.apply(req) == receipt
    assert restarted.inspect().version == 2
    with pytest.raises(JournalError, match="intent_mismatch"):
        restarted.apply(replace(req, body=replace(req.body, artifact_id="different")))
    with pytest.raises(PlanningError, match="authority_mismatch"):
        restarted.apply(replace(req, authority_epoch="retired"))


def test_a_declared_approval_without_a_verified_owner_decision_is_refused(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    service.apply(fixture.draft(service, "scope", "start"))
    req = fixture.approve(service, "scope", "forged")
    fixture.decisions["forged"] = replace(fixture.decisions["forged"], owner="worker")
    with pytest.raises(PlanningError, match="decision_unverified"):
        service.apply(req)
    assert service.inspect().version == 1


def test_rejection_requires_a_new_submission_and_does_not_advance(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    service.apply(fixture.draft(service, "scope", "start"))
    veto = service.apply(fixture.approve(service, "scope", "veto", "request_changes"))
    assert veto.version == 2
    assert service.inspect().next_stage == "scope"
    assert service.inspect().draft is None
    assert service.inspect().approvals == ()
    with pytest.raises(PlanningError, match="stage_mismatch"):
        service.apply(fixture.draft(service, "brief", "early"))


@pytest.mark.parametrize("changed", ["CONTEXT", "PLAN", "graph", "scope"])
def test_changed_inputs_invalidate_an_earlier_plan(tmp_path: Path, changed: str) -> None:
    fixture = planning_rig(tmp_path, "epic")
    service = fixture.service()
    for stage in ("scope", "prd", "rfc", "context_plan"):
        service.apply(fixture.draft(service, stage, "start-" + stage))
        last = service.apply(fixture.approve(service, stage, "ok-" + stage))
    ready = service.inspect()
    name = "context_plan" if changed != "scope" else "scope"
    old = fixture.artifacts[name]
    if changed == "graph":
        nodes = tuple(
            replace(n, depends_on=(*n.depends_on, "extra")) if n.role == "test" else n
            for n in old.graph
        )
        new = replace(old, graph=(*nodes, PlanNode("extra", "dev", ("orders",), ())))
    elif changed == "scope":
        new = replace(old, outcome="different")
    else:
        new = replace(
            old,
            documents=tuple((n, b + b"modified" if n == changed else b) for n, b in old.documents),
        )
    fixture.artifacts[name] = new
    with pytest.raises(PlanningError, match="approval_changed"):
        service.authorise_creation(ready, last.digest)
    assert "create" not in service.inspect().actions
    replacement = fixture.draft(service, name, "revision")
    service.apply(replacement)
    assert service.inspect().draft.stage == name
    assert len(service.inspect().approvals) == (0 if name == "scope" else 3)


def test_same_request_with_a_fresh_receipt_survives_a_restart(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    initial = fixture.service()
    req = fixture.draft(initial, "scope", "retry")
    restarted = fixture.service()
    with pytest.raises(PlanningError, match="stale_context"):
        restarted.apply(req)
    refreshed = replace(req, context_receipt=restarted.inspect().context_receipt)
    assert restarted.apply(refreshed).version == 1
    assert restarted.apply(req).version == 1


def test_context_expiry_and_control_loss_fail_before_any_effect(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    req = fixture.draft(service, "scope", "delayed")
    fixture.controls.now = 60
    with pytest.raises(PlanningError):
        service.apply(req)
    fixture.controls.now = 50
    fixture.controls.isolation = None
    with pytest.raises(PlanningError, match="isolation_unverified"):
        service.apply(req)
    with fixture.journal.locked() as tx:
        assert tx.read("ORD-17").version == 0 and tx.pending("ORD-17") is None


def test_an_extra_developer_cannot_bypass_the_test_assignment(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path, "feature")
    service = fixture.service()
    for stage in ("scope", "prd", "rfc"):
        service.apply(fixture.draft(service, stage, "submit-" + stage))
        service.apply(fixture.approve(service, stage, "approve-" + stage))
    plan = fixture.artifacts["context_plan"]
    fixture.artifacts["context_plan"] = replace(
        plan, graph=(*plan.graph, PlanNode("extra", "dev", ("orders",), ()))
    )
    with pytest.raises(PlanningError, match="invalid_graph"):
        service.digest("context_plan")
    assert service.inspect().version == 6


def test_a_forged_ticket_does_not_reserve_a_request(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    request = fixture.draft(service, "scope", "forged")
    for bad in ["", "1.not-a-ticket", request.context_receipt + "a", "unknown"]:
        with pytest.raises(PlanningError, match="stale_context"):
            service.apply(replace(request, context_receipt=bad))
    assert service.inspect().version == 0


def test_a_decision_must_match_the_actual_submission(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    service.apply(fixture.draft(service, "scope", "start"))
    approval = fixture.approve(service, "scope", "ruling")
    with pytest.raises(PlanningError, match="decision_mismatch"):
        service.apply(replace(approval, body=replace(approval.body, digest="sha256:" + "b" * 64)))
    assert service.inspect().version == 1


def test_a_stale_principal_cannot_read_a_prior_receipt(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    request = fixture.draft(service, "scope", "submit")
    service.apply(request)
    fixture.controls.live = False
    with pytest.raises(PlanningError, match="authority_mismatch"):
        service.apply(request)


def test_a_missing_reference_or_wrong_document_kind_blocks_submission(tmp_path: Path) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    with pytest.raises(PlanningError, match="unknown_artifact"):
        service.digest("missing")
    fixture.artifacts["scope"] = replace(
        fixture.artifacts["scope"], documents=(("BRIEF", b"text"),)
    )
    with pytest.raises(PlanningError, match="incomplete_documents"):
        service.digest("scope")


def test_control_loss_in_a_late_artifact_read_rolls_back_the_decision(tmp_path: Path) -> None:
    from beadloom.application.work.planning import Planner

    fixture = planning_rig(tmp_path)
    reads = []

    def load(name):
        reads.append(name)
        if len(reads) == 2:
            fixture.controls.isolation = None
        return fixture.artifacts.get(name)

    service = Planner(
        fixture.journal,
        fixture.controls.channel(),
        owner="shop-owner",
        artifact=load,
        decision=fixture.decisions.get,
        permissions=lambda _: frozenset({"submit_plan"}),
    )
    digest = fixture.service().digest("scope")
    from beadloom.application.work.plan_model import Submission

    request = fixture.request(service, Submission("scope", "scope", digest), "new")
    with pytest.raises(PlanningError, match="isolation_unverified"):
        service.apply(request)
    with fixture.journal.locked() as tx:
        assert tx.read("ORD-17").version == 0
        assert tx.pending("ORD-17") is None


def test_receipt_expiry_is_independent_of_refreshed_control_proofs(tmp_path: Path) -> None:
    rig = planning_rig(tmp_path)
    service = rig.service()
    request = rig.draft(service, "scope", "expired")
    rig.controls.now = 500.0
    for name in ("transitions", "integration", "isolation"):
        record = getattr(rig.controls, name)
        sample = replace(record.observation, observed_at=490.0, expires_at=510.0)
        setattr(rig.controls, name, replace(record, observation=sample))
    with pytest.raises(PlanningError, match="stale_context"):
        service.apply(request)
    assert service.inspect().version == 0


def test_a_second_version_zero_request_loses_after_the_first_commit(tmp_path: Path) -> None:
    rig = planning_rig(tmp_path)
    first = rig.service()
    second = rig.service()
    left = rig.draft(first, "scope", "first")
    right = rig.draft(second, "scope", "second")
    first.apply(left)
    with pytest.raises(JournalError, match="stale_version"):
        second.apply(right)
    assert second.inspect().version == 1


@pytest.mark.parametrize(
    "change", ["cycle", "wrong_ref", "duplicate_ref", "duplicate", "unknown_role", "no_outcome"]
)
def test_an_invalid_assignment_graph_cannot_receive_a_digest(tmp_path: Path, change: str) -> None:
    fixture = planning_rig(tmp_path)
    service = fixture.service()
    service.apply(fixture.draft(service, "scope", "start"))
    service.apply(fixture.approve(service, "scope", "ok"))
    draft = fixture.artifacts["brief"]
    first = draft.graph[0]
    if change == "cycle":
        first = replace(first, depends_on=("test",))
    elif change == "wrong_ref":
        first = replace(first, refs=("other",))
    elif change == "duplicate_ref":
        first = replace(first, refs=first.refs * 2)
    elif change == "duplicate":
        first = replace(first, key="review")
    elif change == "unknown_role":
        first = replace(first, role="unassigned")
    elif change == "no_outcome":
        draft = replace(draft, outcome="")
    fixture.artifacts["brief"] = replace(draft, graph=(first, *draft.graph[1:]))
    with pytest.raises(PlanningError):
        service.digest("brief")
    assert not service.inspect().draft


def test_controlled_replay_cannot_use_the_same_id_as_another_principal(tmp_path: Path) -> None:

    rig = planning_rig(tmp_path)
    first = rig.service()
    request = rig.draft(first, "scope", "same-id")
    first.apply(request)
    rig.controls.binding = replace(rig.controls.binding, principal="other")
    with pytest.raises(JournalError, match="intent_mismatch"):
        rig.service().apply(request)


def test_review_cannot_be_the_first_brief_assignment(tmp_path: Path) -> None:
    rig = planning_rig(tmp_path)
    service = rig.service()
    service.apply(rig.draft(service, "scope", "start"))
    service.apply(rig.approve(service, "scope", "ok"))
    brief = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(brief, graph=(PlanNode("r", "review", ("orders",), ()),))
    with pytest.raises(PlanningError, match="invalid_graph"):
        service.digest("brief")


@pytest.mark.parametrize("ref", ["orders/api", "orders.", "orders,api", "orders next"])
def test_scope_must_round_trip_through_tracker_before_approval(tmp_path, ref):
    rig = planning_rig(tmp_path)
    rig.artifacts["scope"] = replace(rig.artifacts["scope"], refs=(ref,))
    service = rig.service()
    with pytest.raises(PlanningError, match="incomplete_scope"):
        service.digest("scope")
    assert service.inspect().version == 0


@pytest.mark.parametrize(
    "change",
    [
        {"acceptance": ("same", "same")},
        {"constraints": ("same", "same")},
        {"constraints": ("  ",)},
        {"allowed_paths": ("src/x.py", "src/x.py")},
    ],
)
def test_approval_never_issues_unusable_create_lists(tmp_path, change):
    from tests.support.transfer_authority import prepared

    fixture = prepared(tmp_path, approve=False)
    rig = fixture.rig
    service = rig.service()
    service.apply(rig.draft(service, "scope", "start"))
    service.apply(rig.approve(service, "scope", "ok"))
    brief = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(brief, delivery=replace(brief.delivery, **change))
    with pytest.raises(PlanningError, match="incomplete_approval"):
        service.digest("brief")
    assert not fixture.tracker.rows and service.inspect().version == 2


def test_test_only_predecessor_cannot_supply_a_review_author(tmp_path):
    rig = planning_rig(tmp_path)
    service = rig.service()
    service.apply(rig.draft(service, "scope", "start"))
    service.apply(rig.approve(service, "scope", "ok"))
    graph = (PlanNode("t", "test", ("orders",), ()), PlanNode("r", "review", ("orders",), ("t",)))
    rig.artifacts["brief"] = replace(rig.artifacts["brief"], graph=graph)
    with pytest.raises(PlanningError, match="invalid_graph"):
        service.digest("brief")


def test_brief_graph_must_cover_every_scope_ref(tmp_path):
    rig = planning_rig(tmp_path)
    for name in ("scope", "brief"):
        rig.artifacts[name] = replace(rig.artifacts[name], refs=("orders", "search"))
    service = rig.service()
    service.apply(rig.draft(service, "scope", "submit"))
    service.apply(rig.approve(service, "scope", "approve"))
    brief = rig.artifacts["brief"]
    rig.artifacts["brief"] = replace(brief, graph=brief.graph[:1])
    with pytest.raises(PlanningError, match="invalid_graph"):
        service.digest("brief")
    assert service.inspect().version == 2 and not service.inspect().draft


@pytest.mark.parametrize(
    ("stage", "name", "title"),
    [
        ("brief", "BRIEF", "Problem"),
        ("brief", "BRIEF", "Solution"),
        ("brief", "BRIEF", "Beads"),
        ("brief", "BRIEF", "Acceptance Criteria"),
        ("brief", "BRIEF", "Project links"),
        ("prd", "PRD", "Impact"),
        ("rfc", "RFC", "Risks"),
        ("context_plan", "CONTEXT", "Goal"),
        ("context_plan", "PLAN", "Bead Details"),
    ],
)
def test_missing_template_section_cannot_be_faked_by_an_example(tmp_path, stage, name, title):
    from beadloom.application.work.plan_model import route

    kind = "task" if stage == "brief" else "feature"
    rig = planning_rig(tmp_path, kind)
    service = rig.service()
    for parent in route(kind):
        if parent == stage:
            break
        service.apply(rig.draft(service, parent, "submit-" + parent))
        service.apply(rig.approve(service, parent, "approve-" + parent))
    old = rig.artifacts[stage]
    heading = f"## {title}".encode()
    example = b"```markdown\n" + heading + b"\n```\n\n> " + heading
    assert heading in dict(old.documents)[name]
    docs = tuple(
        (doc, body.replace(heading, example) if doc == name else body)
        for doc, body in old.documents
    )
    rig.artifacts[stage] = replace(old, documents=docs)
    with pytest.raises(PlanningError, match="incomplete_documents"):
        service.digest(stage)
    assert not service.inspect().draft


def test_brief_requires_project_sections_in_the_effective_preview(tmp_path):
    from tests.support.transfer_authority import prepared

    from beadloom.application.work.activation import activate
    from beadloom.application.work.policy import read_policy

    project = prepared(tmp_path, approve=False)
    rig = project.rig
    controls = rig.controls
    folder = controls.root / ".beadloom/flow/templates"
    folder.mkdir(parents=True)
    (controls.root / ".beadloom/flow.yml").write_text("language: ru\n", encoding="utf-8")
    addition = "## Риски\n\nDescribe risks.\n\n```\n## Пример\n```\n"
    (folder / "BRIEF.md").write_text(addition, encoding="utf-8")
    policy = read_policy(controls.root)
    assert addition in policy.documents["BRIEF"]
    controls.binding = replace(controls.binding, policy=policy.digest)
    for attr in ("transitions", "integration", "isolation"):
        provider = getattr(controls, attr)
        observed = replace(provider.observation, subject=controls.binding)
        setattr(controls, attr, replace(provider, observation=observed))
    service = rig.service()
    service.apply(rig.draft(service, "scope", "start"))
    service.apply(rig.approve(service, "scope", "approved"))
    brief = rig.artifacts["brief"]
    with pytest.raises(PlanningError, match="incomplete_documents"):
        service.digest("brief")
    body = brief.documents[0][1] + "\n## Риски\n\nRepeated IDs.\n".encode()
    rig.artifacts["brief"] = replace(brief, documents=(("BRIEF", body),))
    service.apply(rig.draft(service, "brief", "new"))
    approved = service.apply(rig.approve(service, "brief", "ok"))
    view = service.inspect()
    rig.artifacts["brief"] = brief
    with pytest.raises(PlanningError, match="approval_changed"):
        activate(service, view, approved.digest, "allocate", project.ports())
    assert not project.tracker.events and "create" not in service.inspect().actions
