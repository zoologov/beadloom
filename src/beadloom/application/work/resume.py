"""Assemble a role-specific, read-only answer from one authority revision."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import re
from dataclasses import asdict
from pathlib import PureWindowsPath
from typing import TYPE_CHECKING, TypeVar

from beadloom.application.work.catalog import DUTIES
from beadloom.application.work.plan_model import complete_criteria
from beadloom.application.work.policy import read_policy
from beadloom.application.work.records import BindingError
from beadloom.application.work.snapshot import item_view, resolve_item

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
    from pathlib import Path

    from beadloom.application.work.authority import Access, Evidence, Handoff, ReadChannel
    from beadloom.application.work.policy import Policy
    from beadloom.application.work.snapshot import Assignment


class ReadUnavailableError(RuntimeError):
    """A required source cannot establish a current answer."""


def _check_access(
    root: Path, policy: Policy, access: Access, key: str | None, task: str | None
) -> None:
    stamp = access.revision
    if (
        root.resolve(strict=True) != access.root
        or not access.principal.strip()
        or stamp.project != policy.project
        or (key is not None and key != stamp.key)
        or (task is not None and task != stamp.task)
        or not stamp.epoch
        or stamp.role not in DUTIES
    ):
        raise BindingError("binding_mismatch")
    if stamp.policy != policy.digest:
        raise BindingError("policy_changed")
    if any(type(n) is not int or n < 1 for n in (stamp.version, stamp.claim, stamp.checkpoint)):
        raise BindingError("stale_read")
    git_id = r"git:(?:[0-9a-f]{40}|[0-9a-f]{64})"
    if not re.fullmatch(git_id, stamp.base) or not re.fullmatch(
        git_id + r"|patch:sha256:[0-9a-f]{64}", stamp.candidate
    ):
        raise BindingError("candidate_changed")


_T = TypeVar("_T")


def _read(provider: Callable[[], _T], reason: str = "read_unavailable") -> _T:
    """A provider exception can contain private text, even in a known error type."""
    try:
        return provider()
    except Exception as exc:
        raise ReadUnavailableError(reason) from exc


def _require_current(channel: ReadChannel) -> None:
    if _read(channel.current) != channel.access:
        raise BindingError("stale_read")


def _check_graph(assignments: Mapping[str, Assignment], data: Handoff) -> None:
    approved = data.approval.assignments
    if len(approved) != len(assignments) or {a.task for a in approved} != set(assignments):
        raise BindingError("assignment_changed")
    parent = next((a.task for a in approved if a.logical_id == "parent"), None)
    for spec in approved:
        item = assignments[spec.task]
        if (
            item.operation != data.revision.operation
            or item.logical_id != spec.logical_id
            or item.role != spec.role
            or item.refs != tuple(sorted(spec.refs))
            or item.dependencies != tuple(sorted(spec.dependencies))
            or item.parents != ((parent,) if parent and spec.task != parent else ())
            or not set(spec.dependencies).issubset(assignments)
        ):
            raise BindingError("assignment_changed")


def _check_scope(view: Mapping[str, object], data: Handoff) -> None:
    plan = data.approval
    if (
        not plan.reference.strip()
        or not plan.goal.strip()
        or not complete_criteria(plan.acceptance, plan.decisions)
        or not plan.outcome.strip()
        or not plan.required_checks
        or len(set(plan.required_checks)) != len(plan.required_checks)
        or any(not check.strip() for check in plan.required_checks)
        or plan.work_type not in {"epic", "feature", "task", "bug", "chore"}
    ):
        raise BindingError("incomplete_approval")
    documents = view["documents"]
    if not isinstance(documents, list) or not documents:
        raise ReadUnavailableError("missing_documents")
    actual = {d["kind"]: d["digest"] for d in documents}
    if len(plan.documents) != len(actual) or dict(plan.documents) != actual:
        raise BindingError("approval_changed")
    if view["scope"] != "declared":
        raise ReadUnavailableError("missing_scope")
    if view["active_row"] != "matches":
        raise BindingError("checkpoint_changed")
    missing = view["missing"]
    if isinstance(missing, list) and "graph_refs" in missing:
        raise ReadUnavailableError("graph_unavailable")
    required = (
        {"PRD", "RFC", "CONTEXT", "PLAN"} if plan.work_type in {"epic", "feature"} else {"BRIEF"}
    )
    if set(actual) != required:
        raise ReadUnavailableError("missing_documents")

    allowed = set(plan.allowed_paths)
    touched = set(data.changed_paths) | set(data.uncommitted_paths)
    paths = allowed | set(data.unrelated_paths)
    if (
        not allowed
        or not touched <= allowed
        or touched.intersection(data.unrelated_paths)
        or any(
            "\x00" in path
            or "\\" in path
            or PureWindowsPath(path).drive
            or any(part in ("", ".", "..") for part in path.split("/"))
            for path in paths
        )
    ):
        raise BindingError("scope_conflict")


def check_evidence(
    candidate: str,
    policy: str,
    required: tuple[str, ...],
    evidence: tuple[Evidence, ...],
    omissions: tuple[tuple[str, str], ...],
) -> None:
    """Every hand-off writer and reader must account for the same candidate and checks."""
    measured: set[str] = set()
    for result in evidence:
        if result.candidate != candidate or result.policy != policy:
            raise BindingError("stale_evidence")
        if (
            result.check in measured
            or not all(
                (
                    result.check,
                    result.reference,
                    result.scope,
                    result.command,
                    result.environment,
                    result.outcome,
                )
            )
            or result.outcome not in {"passed", "failed", "error", "skipped"}
            or (result.outcome == "skipped" and not (result.omission_reason or "").strip())
        ):
            raise BindingError("incomplete_evidence")
        measured.add(result.check)
    pending = dict(omissions)
    if (
        len(pending) != len(omissions)
        or any(not name.strip() or not reason.strip() for name, reason in omissions)
        or measured.intersection(pending)
        or not set(required) <= measured.union(pending)
    ):
        raise BindingError("incomplete_evidence")


def _check_recipient(access: Access, task: Assignment, data: Handoff) -> None:
    point = data.checkpoint
    if (
        point.number != data.revision.checkpoint
        or not point.next_action.strip()
        or point.offered_to == point.owner
    ):
        raise BindingError("checkpoint_changed")
    if task.status != "in_progress" or not task.owner or task.owner != point.owner:
        raise BindingError("stale_claim")
    if access.principal not in (point.owner, point.offered_to):
        raise BindingError("not_recipient")
    if task.role == "review" and (
        data.revision.review_round < 1
        or not data.implementers
        or access.principal in data.implementers
        or point.owner in data.implementers
    ):
        raise BindingError("independent_review_required")


def _live_assignments(channel: ReadChannel) -> dict[str, Assignment]:
    stamp = channel.access.revision
    rows = _read(channel.tracker, "tracker_offline")
    if rows is None:
        raise ReadUnavailableError("tracker_offline")
    key, items = resolve_item(rows, stamp.project, stamp.key, stamp.task)
    selected = items[stamp.task]
    if key != stamp.key or selected.role != stamp.role or selected.operation != stamp.operation:
        raise BindingError("binding_mismatch")
    if not selected.owner or selected.status != "in_progress":
        raise BindingError("stale_claim")
    return items


def confirmed_snapshot(
    root: Path, policy: Policy, channel: ReadChannel, *, key: str | None, task: str | None
) -> dict[str, object]:
    """Reject a mismatched grant before reading private state. Never downgrade on failure."""
    access = channel.access
    stamp = access.revision
    _check_access(root, policy, access, key, task)
    _require_current(channel)
    assignments = _live_assignments(channel)
    selected = assignments[stamp.task]
    data = _read(channel.load)
    if data is None:
        raise ReadUnavailableError("checkpoint_unavailable")
    if data.revision != stamp:
        raise BindingError("stale_read")
    _check_recipient(access, selected, data)
    _check_graph(assignments, data)
    view = item_view(root, policy, stamp.key, assignments, stamp.task)
    _check_scope(view, data)
    check_evidence(
        stamp.candidate, stamp.policy, data.approval.required_checks, data.evidence, data.pending
    )
    result = _project(view, data, access.principal)
    # The tracker is an independent store. Re-read it even when the authority
    # epoch is unchanged. A mixed answer must not reach either transport.
    if _live_assignments(channel) != assignments:
        raise BindingError("stale_claim")
    if read_policy(root).digest != stamp.policy:
        raise BindingError("policy_changed")
    _require_current(channel)
    return result


def _project(view: dict[str, object], data: Handoff, principal: str) -> dict[str, object]:
    """Whitelist fields before rendering. Author progress is never a review input."""
    point = data.checkpoint
    stamp = data.revision
    plan = data.approval
    progress: dict[str, object] = {"number": point.number, "offered_to": point.offered_to}
    if stamp.role == "review":
        next_action = "Inspect the candidate and record an independent verdict."
    else:
        if point.author:
            progress["author"] = point.author
        progress.update(
            done=list(point.done), questions=list(point.questions), blockers=list(point.blockers)
        )
        next_action = point.next_action
    if point.offered_to and principal == point.owner:
        next_action = "Wait for the recipient or withdraw the outstanding offer."
    if view["blockers"] or point.blockers:
        next_action = "Resolve the recorded blockers before continuing."
    return view | {
        "trust": "confirmed_read",
        "source": "authority",
        "authority_epoch": stamp.epoch,
        "version": stamp.version,
        "claim_version": stamp.claim,
        "owner": point.owner,
        "ownership_verified": True,
        "type": plan.work_type,
        "goal": plan.goal,
        "acceptance": list(plan.acceptance),
        "approval": plan.reference,
        "decisions": [asdict(decision) for decision in plan.decisions],
        "roadmap_outcome": plan.outcome,
        "issues": list(plan.issues),
        **(
            {"rework_findings": list(data.rework_findings)}
            if stamp.role in {"dev", "test"} and data.rework_findings
            else {}
        ),
        **(
            {
                "record_digest": data.record_digest,
                "unresolved_issues": list(data.unresolved_issues),
            }
            if data.record_digest
            else {}
        ),
        "scope": "approved",
        "allowed_paths": list(plan.allowed_paths),
        "constraints": list(plan.constraints),
        "assignments": [
            {
                "task": spec.task,
                "logical_id": spec.logical_id,
                "role": spec.role,
                "refs": list(spec.refs),
                "depends_on": list(spec.dependencies),
            }
            for spec in plan.assignments
        ],
        "checkpoint": progress,
        "base": stamp.base,
        "candidate": stamp.candidate,
        "changed_paths": list(data.changed_paths),
        "uncommitted_paths": list(data.uncommitted_paths),
        "unrelated_paths": list(data.unrelated_paths),
        "review_round": stamp.review_round,
        "evidence": [asdict(result) for result in data.evidence],
        "pending": dict(data.pending),
        "missing": [],
        "next": [next_action],
    }
