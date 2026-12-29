"""Exercise ORD-17 over alternating CLI and MCP calls and fresh Git clones.

The client names are session aliases. No vendor application or account is used.
"""

from copy import copy
from dataclasses import replace

import pytest
from pytest_bdd import given, scenarios, then, when
from tests.support.committed_project import git
from tests.support.order_journey import EXPECTED, ORDER_CASES, Orders
from tests.support.role_authority import green
from tests.support.work_protocol import cli, mcp

from beadloom.application.work.tracker import TrackerError

scenarios("../../../application/work-flow/order_journey.feature")


@given("a shop with a failing count of 3 instead of 2 at checkpoint 12", target_fixture="shop")
def _shop(tmp_path, datatable):
    assert [[int(key), state] for key, state in datatable[1:]] == ORDER_CASES[0]
    case = Orders(tmp_path, first="Claude Code", second="Codex")
    view = case.handoff()
    assert case.sample() == [3] and view["checkpoint_number"] == 12
    assert view["checkpoint"]["author"] == view["owner"] == case.first
    assert view["goal"] == "Count rows except cancelled orders."
    assert view["allowed_paths"] == [case.src, case.test]
    assert view["constraints"] == ["Keep the public signature and stored data unchanged."]
    assert view["evidence"][0]["expected"] == "2"
    assert view["evidence"][0]["outcome"] == "failed"
    return case


@given("the task IDs resolve to these original assignments", target_fixture="original_ids")
def _identities(shop, datatable):
    ids = shop.case.ids.copy()
    aliases = {alias: ids[role.lower().replace(" ", "-")] for role, alias, _ in datatable[1:]}
    rows = {r["id"]: r for r in shop.case.project.tracker.read()}
    assert len(rows) == len(ids) == len(aliases) == 4
    for role, alias, blocker in datatable[1:]:
        row = rows[aliases[alias]]
        assert row["metadata"]["beadloom_role"] == role.lower().replace(" ", "-")
        assert row["dependencies"] == (
            [{"type": "blocks", "depends_on_id": aliases[blocker]}] if blocker else []
        )
    return ids


@when("the incoming developer resumes from the assignment ID")
def _resume(shop):
    shop.resume(shop.inspect(shop.host("dev", shop.second)))


@then("the former writer cannot save another checkpoint")
def _fenced(shop):
    assert shop.trace[-1]["reason"] == "stale_claim"
    assert shop.trace[-1]["actor"] == shop.first
    assert shop.trace[-1]["action"] == "checkpoint"
    assert shop.case.coordinator().inspect().active == ((shop.case.ids["dev"], shop.second),)
    accepted = shop.inspect(shop.host("dev", shop.second, 2))
    assert accepted["owner"] == shop.second
    assert accepted["checkpoint"]["number"] == 12
    assert accepted["checkpoint"]["author"] == shop.first


@when("a paid-or-pending fix passes the original regression")
def _narrow(shop):
    shop.implement("B")
    assert shop.sample() == [2]
    assert shop.case.coordinator().inspect().ready == (shop.case.ids["review"],)


def _fresh_review(shop, tmp_path, revision):
    clone = tmp_path / f"review-{revision}"
    git(tmp_path, "clone", "--quiet", "--no-hardlinks", str(shop.root), str(clone))
    assert "git:" + git(clone, "rev-parse", "HEAD") == shop.versions[revision]
    assert not git(clone, "status", "--porcelain")
    # Execute only the known fixture files in the clean checkout.
    reader = copy(shop)
    reader.root = clone
    return reader


@then("an independent refunded order returns 0 and the reviewer asks for R1")
def _reject(shop, tmp_path, original_ids):
    reader = _fresh_review(shop, tmp_path, "B")
    assert reader.refunded() == 0
    shop.review("B")
    coordinator = shop.case.coordinator()
    wave = coordinator.inspect()
    review = wave.reviews[-1]
    assert review.findings == ("R1",)
    assert review.subject.candidate == shop.versions["B"]
    assert review.subject.principal not in (shop.first, shop.second)
    current = mcp(shop.root, {"key": "ORD-17"}, shop.host("lead", "lead"))
    assert current["item_status"] == "open" and "complete" not in current["allowed_actions"]
    assert current["reviews"][-1]["findings"] == ["R1"]
    assert not git(shop.root, "diff", "HEAD", "--", shop.src, shop.test)
    assert wave.ready == (original_ids["dev"],) and original_ids["test"] in wave.blocked
    with pytest.raises(TrackerError, match="roles_incomplete"):
        coordinator.certificate()


@when("the same assignments return with only cancelled rows excluded")
def _repair(shop):
    shop.implement("C")
    assert shop.sample() == EXPECTED


@then("the reviewer verifies the four counts and approves the new revision")
def _approve(shop, tmp_path, datatable):
    reader = _fresh_review(shop, tmp_path, "C")
    labels = [
        ", ".join(f"{status} {key}" for key, status in rows) or "empty list"
        for rows in ORDER_CASES
    ]
    assert [row[0] for row in datatable[1:]] == labels
    assert [int(row[1]) for row in datatable[1:]] == reader.sample()
    review = shop.inspect(shop.host("review", "reader", 2))
    assert review["candidate"] == shop.versions["C"] and review["required_resolutions"] == ["R1"]
    assert "ACTIVE" not in review["document_paths"] and "issue_records" not in review
    assert "private-author-note" not in str(review)
    shop.review("C")
    history = shop.case.coordinator().inspect().reviews
    assert [(r.action, r.subject.candidate) for r in history] == [
        ("request_changes", shop.versions["B"]),
        ("approve", shop.versions["C"]),
    ]
    assert history[-1].refs == ("R1",)
    current = cli(shop.root, {"key": "ORD-17"}, shop.host("lead", "lead"))
    rejected, approved = current["reviews"]
    assert rejected["candidate"] == shop.versions["B"] and rejected["findings"] == ["R1"]
    assert approved["candidate"] == shop.versions["C"] and approved["decision"] == "approve"
    assert rejected["reviewer"] == approved["reviewer"] == "reader"
    assert approved["refs"] == ["R1"] and "proof-review.resolved" in approved["evidence_ids"]
    assert len(current["document_checks"]) == 2
    assert {
        (d["candidate"], d["rule"], d["result"], d["reference"])
        for d in current["document_checks"]
    } == {
        (shop.versions["C"], rule, "passed", "proof-" + rule)
        for rule in ("documents.refs", "documents.check")
    }
    assert len({shop.versions[v] for v in ("A", "B", "C")}) == 3
    assert not git(shop.root, "diff", "HEAD", "--", shop.src, shop.test)
    assert "git:" + git(shop.root, "rev-parse", "HEAD") == shop.versions["C"]


@then("completion waits for protected checks and records one result on replay")
def _complete(shop, original_ids):
    refs = git(shop.root, "for-each-ref")
    # A closed final assignment cannot certify the item while a check is pending.
    target = green(shop.case.coordinator().certificate())
    gate, suite = target.checks
    shop.case.remote = replace(target, checks=(gate, replace(suite, outcome="pending")))
    pending = mcp(shop.root, {"key": "ORD-17"}, shop.host("lead", "lead"))
    assert pending["status"] == "closed" and pending["item_status"] == "open"
    assert {
        (c["name"], c["issuer"], c["candidate"], c["outcome"]) for c in pending["protected_checks"]
    } == {
        ("workflow", "trusted-ci", shop.versions["C"], "success"),
        ("suite", "runner", shop.versions["C"], "pending"),
    }
    shop.case.remote = None
    receipt = shop.complete()
    assert receipt["item"] == "ORD-17" and receipt["candidate"] == shop.versions["C"]
    assert shop.trace[-3]["reason"] == "protected_check:suite"
    closed = cli(shop.root, {"key": "ORD-17"}, shop.host("lead", "lead"))
    assert closed["item_status"] == "completed" and not closed["allowed_actions"]
    assert {c["name"]: c["outcome"] for c in closed["protected_checks"]} == {
        "workflow": "success",
        "suite": "success",
    }
    assert {row["id"] for row in shop.case.project.tracker.rows} == set(original_ids.values())
    assert git(shop.root, "for-each-ref") == refs
    roadmap = (shop.root / "development/ROADMAP.md").read_text(encoding="utf-8")
    assert "merged" not in roadmap and "released" not in roadmap
