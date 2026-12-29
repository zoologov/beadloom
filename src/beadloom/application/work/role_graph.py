"""Resolve a live approved graph and recognise only exact preimages or postimages."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from beadloom.application.work.records import BindingError
from beadloom.application.work.snapshot import resolve_item
from beadloom.application.work.tracker import TrackerError

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from beadloom.application.work.item import Claim, Item
    from beadloom.application.work.role_model import RoleSource
    from beadloom.application.work.tracker import Tracker


class GraphReader(Protocol):
    """Read-only identity and rows suffice for a graph comparison."""

    @property
    def identity(self) -> str: ...
    def read(self) -> Sequence[Mapping[str, object]]: ...


def _state(claim: Claim) -> tuple[str, str | None, str]:
    status = "closed" if claim.closed else "in_progress" if claim.owner else "open"
    return status, claim.owner, claim.marker


def verified_graph(
    tracker: GraphReader, project: str, item: Item, after: Item | None = None
) -> set[str]:
    """Return tasks already in the requested postimage, including unchanged rows."""
    rows = tracker.read()
    try:
        _, assignments = resolve_item(rows, project, item.created.key, None)
    except BindingError as exc:
        raise TrackerError("binding_mismatch") from exc
    if set(assignments) != set(item.claims) or tracker.identity != item.tracker_id:
        raise TrackerError("assignment_changed")
    confirmed = set()
    by_id = {str(row.get("id")): row for row in rows}
    parent = item.created.tasks.get("parent")
    for spec in item.approval.assignments:
        task = spec.task
        found = assignments[task]
        raw = by_id[task]
        edges = raw.get("dependencies", [])
        if not isinstance(edges, list):
            raise TrackerError("invalid_links")
        parents = [
            e.get("depends_on_id")
            for e in edges
            if isinstance(e, dict) and e.get("type") == "parent-child"
        ]
        if (
            found.logical_id != spec.logical_id
            or found.role != spec.role
            or found.operation != item.operation
            or found.refs != tuple(sorted(spec.refs))
            or found.dependencies != tuple(sorted(spec.dependencies))
            or parents != ([parent] if parent and task != parent else [])
        ):
            raise TrackerError("assignment_changed")
        meta = raw.get("metadata")
        if not isinstance(meta, dict):
            raise TrackerError("binding_mismatch")
        actual = (found.status, found.owner or None, meta.get("beadloom_effect", ""))
        if after and actual == _state(after.claims[task]):
            confirmed.add(task)
        elif actual != _state(item.claims[task]):
            raise TrackerError("stale_claim")
    return confirmed


def schedule(item: Item, source: RoleSource | None) -> tuple[tuple[str, ...], str]:
    """The approved wave remains fixed until its last assignment finishes."""
    if item.wave and any(not item.claims[k].closed for k in item.wave):
        return item.wave, item.gate_owner
    ready = tuple(sorted(k for k in item.claims if item.ready(k)))
    if not ready:
        return (), ""
    if source is None:
        return ready[:1], ready[0]
    plan = source.schedule(ready)
    if not plan or plan.exit_code or not plan.waves:
        raise TrackerError("unverified_wave")
    selected = plan.waves[0]
    population = tuple(k for wave in plan.waves for k in wave.beads)
    if tuple(sorted(population)) != ready or selected.gate_owner not in selected.beads:
        raise TrackerError("invalid_wave")
    return selected.beads, selected.gate_owner


def released(tracker: Tracker, item: Item, source: RoleSource) -> tuple[tuple[str, ...], str]:
    """A direct tracker close never releases a successor. Both sources must agree."""
    ready = tracker.ready()
    wave, owner = schedule(item, source)
    return tuple(sorted(task for task in wave if item.ready(task) and task in ready)), owner
