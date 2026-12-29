"""Resolve tracker bindings into a public, read-only view with explicit gaps."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.application.active_table.statuses import tracking_parent
from beadloom.application.waves.scope import compose_declaration, parse_declaration
from beadloom.application.work.catalog import DUTIES, VERSION
from beadloom.application.work.policy import InvalidPolicyError, project_file
from beadloom.application.work.records import BindingError, check_records

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path

    from beadloom.application.work.policy import Policy


@dataclass(frozen=True)
class Assignment:
    task: str
    logical_id: str
    key: str
    operation: str
    role: str
    status: str
    refs: tuple[str, ...]
    dependencies: tuple[str, ...]
    owner: str | None
    tracking: bool = False
    parents: tuple[str, ...] = ()


def _identifier(value: object, *, item: bool = False) -> str:
    pattern = r"[a-zA-Z0-9][a-zA-Z0-9_-]*" if item else r"[a-zA-Z0-9][a-zA-Z0-9._-]*"
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise BindingError("invalid_binding")
    return value


def _metadata(record: Mapping[str, object]) -> dict[str, object]:
    data = record.get("metadata")
    return dict(data) if isinstance(data, dict) else {}


def _dependencies(record: Mapping[str, object]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    edges = record.get("dependencies", [])
    if not isinstance(edges, list):
        raise BindingError("unresolved_dependency")
    result = []
    parents = []
    for edge in edges:
        if not isinstance(edge, dict) or not isinstance(edge.get("type"), str):
            raise BindingError("unresolved_dependency")
        if edge["type"] == "blocks":
            result.append(_identifier(edge.get("depends_on_id")))
        elif edge["type"] == "parent-child":
            parents.append(_identifier(edge.get("depends_on_id")))
    # Beads counts blocking edges separately from the parent relation.
    declared = record.get("dependency_count", len(result))
    if type(declared) is not int or declared != len(result) or len(result) != len(set(result)):
        raise BindingError("unresolved_dependency")
    return tuple(sorted(result)), tuple(parents)


def _assignment(record: Mapping[str, object], project: str) -> Assignment:
    data = _metadata(record)
    if not data:
        raise BindingError("missing_binding")
    if data.get("beadloom_project") != project:
        raise BindingError("project_mismatch")
    if data.get("beadloom_format") != str(VERSION):
        raise BindingError("invalid_binding")
    key = _identifier(data.get("beadloom_item"), item=True)
    role = _identifier(data.get("beadloom_role"))
    if role not in DUTIES and role != "coordinator":
        raise BindingError("invalid_binding")
    text = compose_declaration(record)
    keys = re.findall(r"^(?:epic|feature):[ \t]*(\S+)", text, re.MULTILINE)
    if any(other != key for other in keys):
        raise BindingError("conflicting_key")
    scope = parse_declaration(text)
    if not scope.refs or scope.dropped:
        raise BindingError("missing_scope")
    owner = record.get("assignee")
    dependencies, parents = _dependencies(record)
    return Assignment(
        task=_identifier(record.get("id")),
        logical_id=_identifier(data.get("beadloom_assignment")),
        key=key,
        operation=_identifier(data.get("beadloom_operation")),
        role=role,
        status=_identifier(record.get("status")),
        refs=scope.refs,
        dependencies=dependencies,
        parents=parents,
        owner=owner if isinstance(owner, str) else None,
        tracking=tracking_parent(record.get("issue_type"), data),
    )


def resolve_item(
    rows: Sequence[Mapping[str, object]], project: str, key: str | None, task: str | None
) -> tuple[str, dict[str, Assignment]]:
    if task:
        matches = [r for r in rows if r.get("id") == task]
        if not matches:
            raise BindingError("task_not_found")
        if len(matches) != 1:
            raise BindingError("ambiguous_assignment")
        key = _assignment(matches[0], project).key
    if not key:
        raise BindingError("missing_binding")
    assignments: dict[str, Assignment] = {}
    seen: set[str] = set()
    operations: set[str] = set()
    for row in rows:
        meta = _metadata(row)
        if meta.get("beadloom_item") != key:
            continue
        item = _assignment(row, project)
        operations.add(item.operation)
        if item.task in assignments or item.logical_id in seen or len(operations) > 1:
            raise BindingError("ambiguous_assignment")
        seen.add(item.logical_id)
        assignments[item.task] = item
    if not assignments:
        raise BindingError("item_not_found")
    return key, assignments


def read_export(root: Path) -> list[dict[str, object]] | None:
    """An incomplete export cannot certify even a coherent local snapshot."""
    try:
        path = project_file(root, ".beads/issues.jsonl")
        if not path.is_file():
            return None
        rows: list[dict[str, object]] = []
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if not line.strip():
                    continue
                row = json.loads(line)
                if not isinstance(row, dict):
                    return None
                rows.append(row)
        return rows or None
    except (OSError, InvalidPolicyError, UnicodeError, json.JSONDecodeError):
        return None


def public_snapshot(
    root: Path,
    policy: Policy,
    rows: Sequence[Mapping[str, object]],
    *,
    key: str | None,
    task: str | None,
) -> dict[str, object]:
    """Report observable facts, never infer an approved scope or a transferable claim."""
    if not policy.project:
        raise BindingError("project_unbound")
    key, assignments = resolve_item(rows, policy.project, key, task)
    return item_view(root, policy, key, assignments, task)


def item_view(
    root: Path,
    policy: Policy,
    key: str,
    assignments: Mapping[str, Assignment],
    task: str | None,
) -> dict[str, object]:
    """Corroborate an already resolved, unambiguous work item once."""
    selected = [assignments[task]] if task else list(assignments.values())
    dependencies = {d for a in selected for d in a.dependencies}
    if not dependencies.issubset(assignments):
        raise BindingError("unresolved_dependency")
    blockers = sorted(d for d in dependencies if assignments[d].status != "closed")
    refs = sorted({ref for a in selected for ref in a.refs})
    records = check_records(
        root, policy, key, refs, assignments.get(task) if task else None, blocked=bool(blockers)
    )
    return {
        "key": key,
        "task": task,
        "tasks": sorted(assignments),
        "role": assignments[task].role if task else None,
        "status": assignments[task].status if task else None,
        "refs": refs,
        **records,
        "blockers": blockers,
        "ownership_verified": False,
        "next": ["Verify the work authority and recover the last confirmed checkpoint."],
    }
