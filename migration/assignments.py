"""Derive the only admissible tracker delta from the approved, complete assignment graph."""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from beadloom.application.work.role_graph import verified_graph
from beadloom.application.work.role_rules import restart_round
from beadloom.application.work.tracker import TrackerError

from .storage import MigrationError, fingerprint, unique_fields

if TYPE_CHECKING:
    from beadloom.application.work.item import Item

    from .inventory import Recipe


def read_rows(data: bytes) -> list[dict[str, Any]]:
    """Use the same ID and ordering checks for preview, binding and recovery."""
    try:
        rows = [
            json.loads(line, object_pairs_hook=unique_fields)
            for line in data.splitlines()
            if line.strip()
        ]
        if any(
            not isinstance(r, dict) or not isinstance(r.get("id"), str) or not r["id"]
            for r in rows
        ):
            raise MigrationError("invalid_tracker")
        if len({r["id"] for r in rows}) != len(rows):
            raise MigrationError("duplicate_task")
        return sorted(rows, key=lambda r: r["id"])
    except (ValueError, TypeError) as exc:
        raise MigrationError("invalid_tracker") from exc


@dataclass(frozen=True)
class Hold:
    """A reviewed record to preserve without importing work or issuing a lease."""

    task: str
    digest: str
    kind: str
    decision: str


def _permitted_hold(row: dict[str, Any], kind: str, recipe: Recipe) -> bool:
    metadata = row.get("metadata", {})
    if not isinstance(metadata, dict):
        return False
    owner = row.get("assignee", "")
    status = row.get("status")
    if kind == "epic":
        if (
            row["id"].endswith("-merge-slot")
            or row.get("issue_type") != "epic"
            or status not in ("open", "in_progress")
        ):
            return False
        if not isinstance(owner, str) or (status == "in_progress" and not owner.strip()):
            return False
        if not metadata:
            return True
        key = metadata.get("beadloom_item")
        return (
            metadata.get("beadloom_assignment") == "parent"
            and metadata.get("beadloom_role") == "coordinator"
            and metadata.get("beadloom_project") == recipe.project
            and metadata.get("beadloom_format") == "1"
            and isinstance(key, str)
            and bool(key.strip())
            and not any(item.created.key == key for item in recipe.items)
            and not ({"holder", "waiters", "beadloom_effect"} & metadata.keys())
        )
    if row.get("issue_type") != "task" or status != "open" or owner != "":
        return False
    slot = row["id"].endswith("-merge-slot")
    if kind == "returned":
        started = row.get("started_at")
        return not slot and not metadata and isinstance(started, str) and bool(started.strip())
    waiters = metadata.get("waiters")
    return (
        kind == "queue"
        and slot
        and set(metadata) == {"waiters"}
        and isinstance(waiters, list)
        and all(isinstance(who, str) and who.strip() for who in waiters)
    )


def _inactive(rows: dict[str, dict[str, Any]], recipe: Recipe) -> set[str]:
    """Verify individually reviewed rows that receive no journal or authority."""
    held: set[str] = set()
    for task, digest in recipe.backlog:
        row = rows.get(task)
        if not row or task in held or fingerprint(row) != digest:
            raise MigrationError("invalid_backlog")
        metadata = row.get("metadata", {})
        if (
            row.get("status") not in ("open", "deferred")
            or task.endswith("-merge-slot")
            or row.get("assignee", "") != ""
            or "started_at" in row
            or not isinstance(metadata, dict)
            or any(key.startswith("beadloom_") for key in metadata)
            or "holder" in metadata
            or "waiters" in metadata
        ):
            raise MigrationError("invalid_backlog")
        held.add(task)
    for hold in recipe.holds:
        if not all(
            isinstance(value, str) and value.strip()
            for value in (hold.task, hold.digest, hold.kind, hold.decision)
        ):
            raise MigrationError("invalid_hold")
        row = rows.get(hold.task)
        if (
            not row
            or hold.task in held
            or fingerprint(row) != hold.digest
            or not _permitted_hold(row, hold.kind, recipe)
        ):
            raise MigrationError("invalid_hold")
        held.add(hold.task)
    return held


@dataclass
class _Snapshot:
    identity: str
    rows: list[dict[str, Any]]

    def read(self) -> list[dict[str, Any]]:
        return self.rows


def revalidate(item: Item) -> Item:
    """Keep live assignments, but require new decisions for the next authority."""
    if item.completion:
        return item
    decided = {
        event.subject.task
        for action in ("approve", "request_changes")
        for event in item.current(action)
    }
    if not decided and not any(claim.closed for claim in item.claims.values()):
        # A previously reopened graph still owes its assigned findings. Moving
        # it forward again would hide them from the active repair roles.
        return replace(item, measurements=())
    marker = fingerprint(("conversion", item.operation, item.created.key, item.round))
    restarted = restart_round(item, marker)
    # A reviewer may have recorded the verdict just before finishing. A fresh
    # verdict must be independently assigned even in that narrow interval.
    claims = {
        task: restarted.claims[task] if claim.closed or task in decided else claim
        for task, claim in item.claims.items()
    }
    return replace(restarted, claims=claims)


def bind(
    rows: list[dict[str, Any]], recipe: Recipe, *, converted: bool = False
) -> list[dict[str, Any]]:
    """Preserve titles and original prose. Never infer a key, role or claim from a title."""
    by_id = {row["id"]: dict(row) for row in rows}
    if len(by_id) != len(rows):
        raise MigrationError("duplicate_task")
    inactive = _inactive(by_id, recipe)
    bound: set[str] = set()
    if len({item.tracker_id for item in recipe.items}) > 1:
        raise MigrationError("ambiguous_tracker")
    for original in recipe.items:
        approved = original.approval.assignments
        expected_ids = {spec.logical_id: spec.task for spec in approved}
        if (
            not approved
            or len(approved) != len(expected_ids)
            or len(approved) != len(original.claims)
            or expected_ids != original.created.tasks
            or set(expected_ids.values()) != set(original.claims)
            or bound.intersection(original.claims)
            or inactive.intersection(original.claims)
        ):
            raise MigrationError("ambiguous_assignment")
        target = revalidate(original)
        item = target if converted else original
        bound.update(item.claims)
        for spec in item.approval.assignments:
            row = by_id.get(spec.task)
            if row is None or item.created.tasks.get(spec.logical_id) != spec.task:
                raise MigrationError("assignment_missing")
            meta = row.get("metadata")
            if spec.task.endswith("-merge-slot") or (
                isinstance(meta, dict) and ("waiters" in meta or "holder" in meta)
            ):
                raise MigrationError("reserved_tracker_record")
            expected = {
                "beadloom_format": "1",
                "beadloom_project": recipe.project,
                "beadloom_item": item.created.key,
                "beadloom_assignment": spec.logical_id,
                "beadloom_role": spec.role,
                "beadloom_operation": item.operation,
            }
            marker = item.claims[spec.task].marker
            if marker:
                expected["beadloom_effect"] = marker
            existing = row.get("metadata", {})
            if not isinstance(existing, dict) or any(
                existing.get(k, v) != v for k, v in expected.items()
            ):
                raise MigrationError("assignment_conflict")
            row["metadata"] = {**existing, **expected}
            description = row.get("description", "")
            if not isinstance(description, str):
                raise MigrationError("invalid_description")
            if not any(line.startswith("refs:") for line in description.splitlines()):
                row["description"] = description + "\nrefs: " + ", ".join(spec.refs)
        try:
            tracker = _Snapshot(item.tracker_id, list(by_id.values()))
            verified_graph(tracker, recipe.project, item)
            for task, claim in target.claims.items():
                if claim != item.claims[task]:
                    row = by_id[task]
                    row["status"] = "open"
                    row.pop("assignee", None)
                    row["metadata"]["beadloom_effect"] = claim.marker
            verified_graph(tracker, recipe.project, target)
        except TrackerError as exc:
            raise MigrationError("assignment_mismatch") from exc
    if {r["id"] for r in rows if r.get("status") != "closed"} - bound - inactive:
        raise MigrationError("unbound_open_task")
    return list(by_id.values())
