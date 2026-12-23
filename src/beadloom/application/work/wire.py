"""Wire-only translations for the version 1 contract. No transport-specific verbs."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from beadloom.application.work.plan_model import PlanRequest, Ruling, Submission, canonical
from beadloom.application.work.protocol import effects
from beadloom.application.work.role_model import Complete, Finish, Review, Rework
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.transfer_model import recovered_change

if TYPE_CHECKING:
    from beadloom.application.work.plan_model import Artifact
    from beadloom.application.work.role_model import Command
    from beadloom.application.work.transfer_model import Change
    from beadloom.infrastructure.work_host.journal import Operation

PLANNING = {"submit_plan", "decide_plan", "create"}
ROLE_ACTIONS = {"finish_role", "review", "return_for_changes", "complete"}


def public_action(action: str) -> str:
    return "return_for_changes" if action == "rework" else action


def plan_request(request: dict[str, Any], ticket: str) -> PlanRequest:
    fields = dict(request["input"])
    key = fields.pop("key")
    body = Submission(**fields) if request["action"] == "submit_plan" else Ruling(**fields)
    return PlanRequest(
        project=request["project"],
        authority_epoch=request["authority_epoch"],
        key=key,
        request_id=request["request_id"],
        expected_version=request["expected_version"],
        context_receipt=ticket,
        body=body,
    )


def creation_body(artifact: Artifact, base: str, approved: str) -> dict[str, object]:
    delivery = artifact.delivery
    if not delivery:
        raise TrackerError("delivery_missing")
    return {
        "key": artifact.key,
        "type": artifact.kind,
        "base": base,
        "approved_plan_digest": approved,
        "goal": delivery.goal,
        "acceptance": list(delivery.acceptance),
        "refs": list(artifact.refs),
        "allowed_paths": list(delivery.allowed_paths),
        "constraints": list(delivery.constraints),
    }


def role_command(action: str, fields: dict[str, Any]) -> Command:
    if action == "review":
        return Review(
            fields["candidate"],
            fields["decision"],
            tuple(fields["findings"]),
            tuple(fields["evidence_ids"]),
        )
    if action == "return_for_changes":
        return Rework(**fields)
    if action == "finish_role":
        return Finish(**fields)
    if action == "complete":
        return Complete(**fields)
    raise TrackerError("action_not_allowed")


def assignment_command(action: str, fields: dict[str, Any]) -> Change:
    return recovered_change(canonical({"action": action, "input": fields}))


def envelope(body: dict[str, Any], role: str) -> str:
    # Persist the original request in the same reservation as the domain
    # effects. The short-lived context receipt is neither evidence nor payload.
    return canonical(
        {"role": role, "request": {k: v for k, v in body.items() if k != "context_receipt"}}
    )


def original(op: Operation, role: str) -> dict[str, Any]:
    intent = json.loads(op.request.intent)
    if not isinstance(intent, dict) or not intent.get("wire"):
        raise TrackerError("intent_mismatch")
    saved = json.loads(intent["wire"])
    if saved["role"] != role:
        raise TrackerError("intent_mismatch")
    return dict(saved["request"])


def recovery_wire(op: Operation, role: str) -> str:
    """Rebuild the transport portion only for requests reserved through the host."""
    intent = json.loads(op.request.intent)
    if not isinstance(intent, dict) or "wire" not in intent:
        return ""
    request = original(op, role)
    if request.get("request_id") != op.request.id:
        raise TrackerError("intent_mismatch")
    return envelope(request, role)


def receipt(op: Operation, request: dict[str, Any]) -> dict[str, object]:
    if not op.receipt:
        raise TrackerError("unconfirmed_effects")
    raw = json.loads(op.receipt)
    fields = {
        k: v
        for k, v in raw.items()
        if k
        in {
            "version",
            "stage",
            "digest",
            "round",
            "owner",
            "checkpoint",
            "claim_version",
            "offered_to",
            "candidate",
            "tasks",
            "documents",
            "dependencies",
        }
    }
    if "task" in request:
        fields.setdefault("claim_version", request["expected_claim_version"])
        fields.update(task=request["task"])
    if request["action"] in {"submit_plan", "decide_plan"}:
        fields["decision"] = raw["outcome"]
    if request["action"] == "checkpoint" and raw.get("record_digests"):
        fields["record_digests"] = raw["record_digests"]
    if request["action"] == "record_check":
        fields.update(evidence_id=request["input"]["evidence_id"], measurement=raw["measurement"])
    return {
        "contract_version": 1,
        "project": request["project"],
        "authority_epoch": request["authority_epoch"],
        "item": op.request.key,
        "request_id": op.request.id,
        "action": request["action"],
        "outcome": "ok",
        "effects": effects(op.effects) or [{"destination": "journal", "state": "verified"}],
        "missing": [],
        "next": ["inspect"] if request["action"] != "complete" else [],
        "may_close": False,
        "allowed_actions": [],
        **fields,
    }


def input_hint(action: str, data: dict[str, Any]) -> dict[str, Any]:
    if action == "create":
        return dict(data["approved_input"])
    if action == "submit_plan":
        return {
            "key": data["key"],
            **({"stage": data["next_stage"]} if data["next_stage"] else {}),
        }
    if action == "decide_plan":
        return {
            "key": data["key"],
            "stage": data["draft"]["stage"],
            "digest": data["draft"]["digest"],
        }
    fields: dict[str, Any] = {}
    if action not in {"offer", "withdraw"}:
        fields["candidate"] = data["candidate"]
    if action in {"offer", "accept", "withdraw"}:
        fields["checkpoint"] = data["checkpoint_number"]
    if action == "checkpoint":
        fields["previous"] = data["checkpoint_number"]
    if action == "return_for_changes":
        fields["review_id"] = data["reviews"][-1]["request"]
    return fields
