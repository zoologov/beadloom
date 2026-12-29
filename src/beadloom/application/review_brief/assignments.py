"""Identify contributors from explicit review → [test →] dev tracker links."""

# beadloom:feature=review-brief

from __future__ import annotations

import re
from graphlib import CycleError, TopologicalSorter
from typing import TYPE_CHECKING

from beadloom.application.review_brief.models import ReviewedAssignment, ReviewedWork
from beadloom.application.waves import compose_declaration
from beadloom.application.work import catalog
from beadloom.onboarding.role_composer import ROLE_NAMES

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    _Lookup = Callable[[tuple[str, ...]], Sequence[Mapping[str, object]]]


class _UnresolvedError(ValueError):
    """A tracker response was received but does not identify the reviewed work."""


def _metadata(row: Mapping[str, object]) -> Mapping[str, object]:
    """Only absence means a legacy task. A serialized object can conceal a role."""
    data = row.get("metadata", {})
    if not isinstance(data, dict):
        raise _UnresolvedError("assignment metadata must be an object")
    return data


def _role(row: Mapping[str, object]) -> str:
    """Only the assignment declaration and structured metadata name a role."""
    description = row.get("description", "")
    if not isinstance(description, str):
        raise _UnresolvedError("assignment description must be text")
    # Match whitespace within one declaration. In particular a Unicode space
    # cannot hide a role, and a bare "role" cannot borrow the next line.
    roles = {
        match.group(1).strip().casefold()
        for line in description.splitlines()
        if (match := re.fullmatch(r"\s*role\s*:(.*)", line, re.IGNORECASE))
    }
    metadata = _metadata(row)
    if "beadloom_role" in metadata:
        value = metadata["beadloom_role"]
        if not isinstance(value, str) or value not in (*catalog.DUTIES, "coordinator"):
            raise _UnresolvedError("invalid beadloom_role binding")
        roles.add(value)
    if "" in roles or len(roles) > 1:
        raise _UnresolvedError("conflicting or missing role declarations")
    if not roles.issubset((*ROLE_NAMES, "coordinator")):
        raise _UnresolvedError("unsupported explicit role declaration")
    return next(iter(roles), "")


_IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._-]*")
_ITEM = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]*")


class _Bindings:
    """Check the snapshot's identity rules on the evidence present in legacy records."""

    def __init__(self) -> None:
        self.shared: dict[str, str] = {}
        self.by_task: dict[str, str] = {}
        self.by_assignment: dict[str, str] = {}

    def _agree(self, key: str, value: str) -> None:
        if self.shared.setdefault(key, value) != value:
            raise _UnresolvedError(f"conflicting {key} binding")

    def observe(self, task: str, row: Mapping[str, object]) -> None:
        data = _metadata(row)
        if "beadloom_format" in data and data["beadloom_format"] != str(catalog.VERSION):
            raise _UnresolvedError("unsupported beadloom_format binding")
        text = compose_declaration(row)
        for item in re.findall(r"^(?:epic|feature):[ \t]*(\S+)", text, re.MULTILINE):
            self._agree("beadloom_item", item)
        for key in (
            "beadloom_project",
            "beadloom_item",
            "beadloom_operation",
            "beadloom_assignment",
        ):
            if key not in data:
                continue
            value = data[key]
            pattern = _ITEM if key == "beadloom_item" else _IDENTIFIER
            if not isinstance(value, str) or not pattern.fullmatch(value):
                raise _UnresolvedError(f"invalid {key} binding")
            if key != "beadloom_assignment":
                self._agree(key, value)
            elif (
                self.by_task.setdefault(task, value) != value
                or self.by_assignment.setdefault(value, task) != task
            ):
                raise _UnresolvedError("ambiguous beadloom_assignment binding")


def _blockers(row: Mapping[str, object]) -> dict[str, Mapping[str, object]]:
    """Read both bd show (expanded issue) and bd list (edge) formats."""
    edges = row.get("dependencies", [])
    if not isinstance(edges, list):
        raise _UnresolvedError("missing dependency list")
    result: dict[str, Mapping[str, object]] = {}
    for edge in edges:
        if not isinstance(edge, dict) or edge.get("issue_id", row["id"]) != row["id"]:
            raise _UnresolvedError("invalid dependency source")
        kind = edge.get("dependency_type", edge.get("type"))
        if (
            not isinstance(kind, str)
            or not re.fullmatch(r"[a-z]+(?:-[a-z]+)*", kind)
            or edge.get("type", kind) != kind
        ):
            raise _UnresolvedError("ambiguous dependency type")
        if kind != "blocks":
            continue
        key = edge.get("depends_on_id", edge.get("id"))
        if (
            not isinstance(key, str)
            or not _IDENTIFIER.fullmatch(key)
            or edge.get("id", key) != key
            or key in result
        ):
            raise _UnresolvedError("missing or ambiguous blocking assignment")
        result[key] = edge
    count = row.get("dependency_count", len(result))
    if type(count) is not int or count != len(result):
        raise _UnresolvedError("incomplete set of blocking assignments")
    return result


def _contributor(
    key: str, edge: Mapping[str, object], row: Mapping[str, object]
) -> ReviewedAssignment:
    role = _role(row)
    # bd show expands the assignment. A bd list relation has its own metadata.
    snapshot_role = _role(edge) if "dependency_type" in edge else ""
    if role not in {"dev", "test"} or snapshot_role not in {"", role}:
        raise _UnresolvedError(f"missing or conflicting contributor role on {key}")
    actor = row.get("assignee")
    if not isinstance(actor, str) or not actor.strip():
        raise _UnresolvedError(f"no named assignee on {key}")
    snapshot = edge.get("assignee", actor)
    if not isinstance(snapshot, str) or snapshot.strip().casefold() != actor.strip().casefold():
        raise _UnresolvedError(f"conflicting assignees on {key}")
    return ReviewedAssignment(key, role, actor.strip())


def _read_assignments(
    ids: set[str], records: dict[str, Mapping[str, object]], lookup: _Lookup
) -> None:
    """Fetch one level, never an empty filter. Reject partial or unrelated rows."""
    missing = ids.difference(records)
    if not missing:
        return
    for row in lookup(tuple(sorted(missing))):
        key = row.get("id")
        if not isinstance(key, str) or key not in missing:
            raise _UnresolvedError("unexpected or repeated assignment")
        records[key] = row
        missing.remove(key)
    if missing:
        raise _UnresolvedError(f"missing blocking assignment {min(missing)}")


def _contributors(bead: Mapping[str, object], lookup: _Lookup) -> tuple[ReviewedAssignment, ...]:
    root = bead.get("id")
    if not isinstance(root, str) or not _IDENTIFIER.fullmatch(root):
        raise _UnresolvedError("missing review ID")
    assignments: dict[str, ReviewedAssignment] = {}
    records: dict[str, Mapping[str, object]] = {root: bead}
    bindings = _Bindings()
    bindings.observe(root, bead)
    graph: TopologicalSorter[str] = TopologicalSorter()
    pending = {root}
    while pending:
        level = {key: _blockers(records[key]) for key in sorted(pending)}
        pending.clear()
        _read_assignments({key for edges in level.values() for key in edges}, records, lookup)
        for source, links in level.items():
            if not links:
                raise _UnresolvedError(f"no blocking work on {source}")
            graph.add(source, *links)
            for key, edge in links.items():
                if "dependency_type" in edge:
                    bindings.observe(key, edge)
                bindings.observe(key, records[key])
                item = _contributor(key, edge, records[key])
                assignments[key] = item
                if item.role == "dev":
                    # Check cycles without fetching dev prerequisites.
                    graph.add(key, *_blockers(records[key]))
                elif source == root:
                    pending.add(key)
                else:
                    raise _UnresolvedError(f"expected a developer on {key}")
    graph.prepare()
    return tuple(assignments.values())


def resolve_reviewed_work(
    bead: Mapping[str, object],
    lookup: _Lookup,
) -> ReviewedWork | None:
    """Return None only for ordinary work. Follow every review path and stop at dev."""
    try:
        if _role(bead) != "review":
            return None
        return ReviewedWork(_contributors(bead, lookup))
    except _UnresolvedError as exc:
        return ReviewedWork(finding=f"reviewed work is unresolved — {exc}")
    except CycleError:
        return ReviewedWork(finding="cycle in the reviewed assignments")
