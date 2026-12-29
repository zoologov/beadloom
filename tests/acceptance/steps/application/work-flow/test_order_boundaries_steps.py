"""Resume by ID and complete only with an independent, current body of evidence."""

from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
from contextlib import closing
from copy import deepcopy
from dataclasses import replace

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.order_journey import Orders
from tests.support.role_authority import B, C, Scenario, green, publication
from tests.support.work_protocol import cli, mcp, role_host

from beadloom.application.work.transfer import Transfers
from beadloom.application.work.transfer_model import Offer

scenarios("../../../application/work-flow/order_boundaries.feature")


def _before(s):
    root = s.rig.controls.root
    files = {p: p.read_bytes() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts}
    with s.rig.journal.locked() as tx:
        return deepcopy(s.project.tracker.rows), files, tx.read("ORD-17"), tx.pending("ORD-17")


def _duplicate(tmp_path):
    s = Scenario(tmp_path)
    root = s.rig.controls.root
    host = role_host(s, "dev")
    current = cli(root, {"task": s.ids["dev"]}, host)
    command = dict(current["requests"]["claim"], request_id="earlier")
    shadow = root / ".claude/development/docs/features/ORD-17"
    shutil.copytree(s.project.folder, shadow)
    (shadow / "BRIEF.md").write_text("Conflicting approved intent", encoding="utf-8")
    before = _before(s)
    refusal = cli(root, command, host, write=True)
    assert (refusal["outcome"], refusal["reason"]) == ("conflict", "ambiguous_root")
    assert _before(s) == before
    return s


def _patch(tmp_path):
    s = Scenario(tmp_path)
    patch = tmp_path / "orders.patch"
    patch.write_bytes(
        b"--- a/src/orders.py\n+++ b/src/orders.py\n@@ -1 +1 @@\n-return 3\n+return 2\n"
    )
    revision = "patch:sha256:" + hashlib.sha256(patch.read_bytes()).hexdigest()
    verify = s.rooms.verify

    def read(binding, candidate, approval):
        if candidate == revision and not patch.exists():
            return None
        return verify(binding, candidate, approval)

    s.rooms.verify = read
    s.take("dev", at=revision)
    transfer = Transfers(s.rig.journal, s.controls("dev"), s.ports(), s.rooms)
    transfer.apply(transfer.inspect(), Offer(1, "incoming"), "offer")
    patch.rename(tmp_path / "sender-only.patch")
    return s, role_host(s, "dev", principal="incoming", lease="new")


@given("the next session has only the repository and a task ID", target_fixture="workspace")
def _workspace(tmp_path):
    return tmp_path


@given(
    parsers.re(
        r"(?P<problem>(?:the task belongs|the approved scope|both the legacy|only an exported|"
        r"the sender's|local changes|the client cannot).+)"
    ),
    target_fixture="attempt",
)
def _problem(workspace, problem):
    if problem == "the sender's uncommitted patch is absent in this clone":
        s, host = _patch(workspace)
    elif problem == "local changes overlap the incoming patch":
        shop = Orders(workspace)
        shop.activate()
        sender = shop.host("dev", shop.first)
        shop.apply(sender, "claim")
        shop.commit("A")
        shop.checkpoint(sender, offer=shop.second)
        (shop.root / shop.test).write_bytes(b"independent local change\n")
        s = shop.case
        host = shop.host("dev", shop.second)
    elif problem == "both the legacy and configured roots hold a live record":
        s = _duplicate(workspace)
        host = role_host(s, "dev")
    else:
        s = Scenario(workspace)
        host = role_host(s, "dev")
        root = s.rig.controls.root
        if problem == "the task belongs to another project":
            for row in s.project.tracker.rows:
                row["metadata"]["beadloom_project"] = "foreign"
        elif problem == "the approved scope lists a missing graph node":
            with closing(sqlite3.connect(root / ".beadloom/beadloom.db")) as db:
                db.execute("DELETE FROM nodes WHERE ref_id=?", ("orders",))
                db.commit()
        elif problem == "only an exported copy of the tracker is reachable":
            export = root / ".beads/issues.jsonl"
            export.parent.mkdir()
            export.write_text(
                "".join(json.dumps(r) + "\n" for r in s.project.tracker.read()), encoding="utf-8"
            )
            s.project.tracker.unavailable = True
        else:
            assert problem == "the client cannot read the required contract version"
    selector = {"task": s.ids["dev"]}
    if problem.startswith("the client cannot"):
        selector["contract_version"] = 2
    return s, host, selector, _before(s)


@when("the session requests permission to resume", target_fixture="refusal")
def _request(attempt):
    s, host, selector, _ = attempt
    return mcp(s.rig.controls.root, selector, host)


@then(parsers.parse("the result identifies {missing} and how to recover it"))
def _reason(refusal, missing):
    reason, word = {
        "the correct project": ("binding_mismatch", "project"),
        "the unresolved ref": ("unresolved_refs", "graph"),
        "the authoritative root": ("ambiguous_root", "root"),
        "current ownership": ("tracker_offline", "tracker"),
        "the missing change set": ("candidate_unavailable", "change set"),
        "a safe reconciliation": ("overlapping_local_edits", "reconcile"),
        "a compatible reader": ("invalid_selection", "version 1"),
    }[missing]
    assert refusal["reason"] == reason and word in refusal["message"].lower(), refusal
    if missing == "the unresolved ref":
        assert refusal["unresolved_refs"] == ["orders"]
    assert not refusal["allowed_actions"] and "context_receipt" not in refusal


@then("no claim, working file or tracker status changes")
def _same(attempt):
    s, _, _, before = attempt
    assert _before(s) == before


@given(
    parsers.parse("revision C is ready for a final decision except that {problem}"),
    target_fixture="candidate",
)
def _candidate(tmp_path, problem):
    s = Scenario(tmp_path, "feature")
    s.finish("dev", at=C)
    s.finish("test")
    s.review()
    s.finish("tech-writer")
    proof = s.coordinator().certificate()
    assert proof.candidate == C
    s.channel = publication(proof)
    s.remote = green(proof)
    root = s.rig.controls.root
    host = role_host(s)
    view = cli(root, {"key": "ORD-17"}, host)
    command = dict(view["requests"]["complete"], request_id="finish")
    gate, suite = s.remote.checks
    verify = s.rooms.verify
    if problem == "the reviewer is the Dev actor using a new client":
        reviewer = proof.reviews[0].subject.principal

        def same_actor(binding, revision, approval):
            candidate = verify(binding, revision, approval)
            return replace(candidate, implementers=(*candidate.implementers, reviewer))

        s.rooms.verify = same_actor
    elif problem == "only revision B was approved":
        approved = {"proof-review.verdict": B}
        source = replace(
            s.sources,
            verified=lambda witness: (
                approved.get(witness.reference, witness.subject.candidate)
                == witness.subject.candidate
            ),
        )
        host = replace(host, ports=replace(host.ports, roles=source))
    elif problem == "the branch advanced after the last passing run":
        s.remote = replace(s.remote, candidate="git:" + "d" * 40)
    elif problem == "a required check failed":
        s.remote = replace(s.remote, checks=(gate, replace(suite, outcome="failure")))
    elif problem == "a required test suite was skipped":

        def skipped(binding, revision, approval):
            candidate = verify(binding, revision, approval)
            evidence = tuple(
                replace(e, outcome="skipped", omission_reason="No environment")
                if e.check == "suite"
                else e
                for e in candidate.evidence
            )
            return replace(candidate, evidence=evidence)

        s.rooms.verify = skipped
    elif problem == "a mandatory check has no reachable runner":
        host = replace(host, remote=None)
    elif problem == "the project changed its rules after verification":
        (root / ".beadloom/flow.yml").write_text("language: it\n", encoding="utf-8")
    else:
        pytest.fail(problem)
    return s, host, command, _before(s)


@when("an executor requests completion", target_fixture="final")
def _complete(candidate):
    s, host, command, _ = candidate
    return cli(s.rig.controls.root, command, host, write=True)


@then(parsers.parse("completion is refused with {reason}"))
def _refused(final, reason):
    code = {
        "independent review due": "independent_review_required",
        "review is stale": "unverified:review.verdict",
        "checks are stale": "stale_head",
        "named failure": "protected_check:suite",
        "missing test evidence": "required_check:suite",
        "unavailable capability": "protection_unavailable",
        "policy changed": "policy_changed",
    }[reason]
    assert final["outcome"] == "refused" and final["reason"] == code, final
    assert final["missing"] == [code]


@then("ORD-17 remains open and the outstanding evidence is named")
def _open(candidate, final):
    s, _, _, before = candidate
    assert _before(s) == before and not final["may_close"]
    assert (
        next(row for row in s.project.tracker.read() if row["id"] == s.ids["parent"])["status"]
        == "open"
    )


@given(
    "the same authorised actor, role, checkpoint, project rules and candidate",
    target_fixture="case",
)
def _same_actor(tmp_path):
    s = Scenario(tmp_path)
    s.take("dev", at=B)
    return s


@when(
    "the actor inspects the task through CLI and MCP in separate sessions", target_fixture="views"
)
def _reads(case):
    return [
        read(case.rig.controls.root, {"task": case.ids["dev"]}, role_host(case, "dev"))
        for read in (cli, mcp)
    ]


@then("both show the same required facts, missing evidence and next permitted action")
def _parity(views):
    a, b = views
    assert a == b
    assert a["candidate"] == B and a["checkpoint_number"] == 1 and a["missing"] == []
    assert a["decisions"][0]["id"] == "D1" and "finish_role" in a["allowed_actions"]


@then("a client without hooks or subagents can complete its permitted steps sequentially")
def _finish(case, views):
    root = case.rig.controls.root
    assert not (root / ".git").exists()
    req = dict(views[0]["requests"]["finish_role"], request_id="finish-dev")
    assert mcp(root, req, role_host(case, "dev"), write=True)["outcome"] == "ok"
    case.finish("test")
    assert case.coordinator().inspect().ready == (case.ids["review"],)


@then("neither interface may waive a required independent review")
def _review(case):
    for read in (cli, mcp):
        host = role_host(case, "review", principal="dev")
        denied = read(case.rig.controls.root, {"task": case.ids["review"]}, host)
        assert (
            denied["reason"] == "independent_review_required" and denied["allowed_actions"] == []
        )
    assert not case.coordinator().inspect().reviews
