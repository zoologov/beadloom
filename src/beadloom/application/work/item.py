"""Authoritative hand-off state persisted alongside the approval chain."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from typing import TYPE_CHECKING, Any

from beadloom.application.work.authority import Approval, AssignmentSpec, Decision, Evidence
from beadloom.application.work.plan_model import canonical
from beadloom.application.work.role_model import Decision as RoleDecision
from beadloom.application.work.role_model import Subject, Witness
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.transfer_model import Freeze

if TYPE_CHECKING:
    from collections.abc import Mapping


@dataclass(frozen=True)
class Creation:
    key: str
    version: int
    digest: str
    tasks: dict[str, str]
    documents: tuple[str, ...]


@dataclass(frozen=True)
class Claim:
    owner: str | None = None
    generation: int = 0
    lease: str = ""
    checkpoint: int = 0
    offered_to: str | None = None
    freeze: str = ""
    seal: str = ""
    marker: str = ""
    revision: str = ""
    done: tuple[str, ...] = ()
    questions: tuple[str, ...] = ()
    blockers: tuple[str, ...] = ()
    next_action: str = ""
    measured_at: float = 0
    closed: bool = False
    retirement: Freeze | None = None
    checkpoint_author: str | None = None


@dataclass(frozen=True)
class Item:
    created: Creation
    operation: str
    tracker_id: str
    creator: str
    policy: str
    base: str
    candidate: str
    approval: Approval
    claims: dict[str, Claim]
    notes: tuple[str, ...] = ()
    round: int = 1
    history: tuple[RoleDecision, ...] = ()
    authors: tuple[str, ...] = ()
    completion: str = ""
    measurements: tuple[Evidence, ...] = ()
    wave: tuple[str, ...] = ()
    gate_owner: str = ""
    creation_request: str = ""

    def dependencies(self) -> dict[str, tuple[str, ...]]:
        return {s.task: s.dependencies for s in self.approval.assignments}

    def allocation_receipt(self) -> str:
        """Only immutable creation facts belong in the historical response."""
        return canonical(asdict(self.created) | {"dependencies": self.dependencies()})

    def current(self, action: str) -> tuple[RoleDecision, ...]:
        """A renewed review checkpoint supersedes its verdict, keeping it in history."""
        return tuple(
            e
            for e in self.history
            if e.action == action
            and e.subject.round == self.round
            and (
                action != "approve"
                or e.subject.checkpoint == self.claims[e.subject.task].checkpoint
            )
        )

    def required_resolutions(self, review_task: str | None = None) -> tuple[str, ...]:
        """Earlier findings need proof on this head, even after a round with no verdict."""
        approved = {event.subject.task for event in self.current("approve")}
        return tuple(
            dict.fromkeys(
                finding
                for event in self.history
                if event.action == "request_changes"
                and event.subject.round < self.round
                and (
                    event.subject.task == review_task
                    if review_task is not None
                    else event.subject.task not in approved
                )
                for finding in event.findings
            )
        )

    def rework_findings(self, role: str) -> tuple[str, ...]:
        """Only repair roles receive the outstanding IDs from all review assignments."""
        return self.required_resolutions() if role in {"dev", "test"} else ()

    def blockers(self, task: str) -> tuple[str, ...]:
        spec = next(s for s in self.approval.assignments if s.task == task)
        return tuple(dep for dep in spec.dependencies if not self.claims[dep].closed)

    def ready(self, task: str) -> bool:
        spec = next(s for s in self.approval.assignments if s.task == task)
        return (
            not self.completion
            and not self.current("request_changes")
            and not self.claims[task].closed
            and not self.claims[task].owner
            and spec.role != "coordinator"
            and not self.blockers(task)
        )

    def pack(self, previous: str) -> str:
        payload = json.loads(previous)
        payload["work"] = asdict(self)
        return canonical(payload)

    @classmethod
    def unpack(cls, payload: str) -> Item | None:
        raw = json.loads(payload).get("work")
        if raw is None:
            return None
        try:
            raw["created"]["documents"] = tuple(raw["created"]["documents"])
            raw["created"] = Creation(**raw["created"])
            approved = raw["approval"]
            for field in (
                "acceptance",
                "constraints",
                "allowed_paths",
                "required_checks",
                "issues",
            ):
                approved[field] = tuple(approved[field])
            approved["documents"] = tuple(tuple(row) for row in approved["documents"])
            approved["decisions"] = tuple(Decision(**row) for row in approved["decisions"])
            approved["assignments"] = tuple(_spec(row) for row in approved["assignments"])
            raw["approval"] = Approval(**approved)
            for task, state in raw["claims"].items():
                if state.get("retirement"):
                    state["retirement"] = Freeze(**state["retirement"])
                for key in ("done", "questions", "blockers"):
                    state[key] = tuple(state[key])
                raw["claims"][task] = Claim(**state)
            raw["notes"] = tuple(raw["notes"])
            raw["authors"] = tuple(raw.get("authors", ()))
            raw["wave"] = tuple(raw.get("wave", ()))
            raw["measurements"] = tuple(Evidence(**v) for v in raw.get("measurements", ()))
            raw["history"] = tuple(unpack_decision(event) for event in raw.get("history", ()))
            return cls(**raw)
        except (KeyError, TypeError, AttributeError) as exc:
            raise TrackerError("invalid_item_state") from exc


def unpack_decision(event: dict[str, Any]) -> RoleDecision:
    """Decode a decision from the private history or a pending retirement proof."""
    try:
        event["subject"] = Subject(**event["subject"])
        event["findings"] = tuple(event["findings"])
        event["refs"] = tuple(event["refs"])
        for proof in event["evidence"]:
            proof["subject"] = Subject(**proof["subject"])
            proof["findings"] = tuple(proof.get("findings", ()))
        event["evidence"] = tuple(Witness(**v) for v in event["evidence"])
        return RoleDecision(**event)
    except (KeyError, TypeError, AttributeError) as exc:
        raise TrackerError("invalid_item_state") from exc


def _spec(row: Mapping[str, object]) -> AssignmentSpec:
    return AssignmentSpec(
        task=str(row["task"]),
        logical_id=str(row["logical_id"]),
        role=str(row["role"]),
        refs=tuple(str(x) for x in _strings(row["refs"])),
        dependencies=tuple(str(x) for x in _strings(row["dependencies"])),
    )


def _strings(value: object) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise TrackerError("invalid_item_state")
    return tuple(value)
