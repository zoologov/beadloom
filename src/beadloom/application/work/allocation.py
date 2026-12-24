"""Reconcile logical plan keys to allocated tracker IDs without replaying a DAG."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from beadloom.application.work.plan_model import PlanNode, canonical
from beadloom.application.work.snapshot import resolve_item
from beadloom.application.work.tracker import NewTask, TrackerError
from beadloom.infrastructure.work_host.journal import ABSENT

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence

    from beadloom.application.work.plan_model import Artifact
    from beadloom.application.work.tracker import Tracker
    from beadloom.infrastructure.work_host.journal import Absent


def related(rows: Sequence[Mapping[str, object]], key: str) -> list[Mapping[str, object]]:
    """An unbound historical item may require migration. Never adopt by title."""
    found = []
    for row in rows:
        metadata = row.get("metadata")
        if isinstance(metadata, dict) and metadata.get("beadloom_item") == key:
            found.append(row)
        elif str(row.get("title", "")).startswith(f"[{key}]") or re.search(
            rf"^(?:epic|feature):[ \t]*{re.escape(key)}(?:\s|$)",
            str(row.get("description", "")),
            re.MULTILINE,
        ):
            raise TrackerError("unbound_work_item")
    return found


class Allocation:
    def __init__(self, tracker: Tracker, project: str, plan: Artifact) -> None:
        self.tracker = tracker
        self.project = project
        self.plan = plan
        self.nodes = {n.key: n for n in plan.graph}
        self.full = plan.kind in ("epic", "feature")
        if self.full:
            self.nodes["parent"] = PlanNode("parent", "coordinator", plan.refs, ())

    def _task(self, node: PlanNode, token: str, creating: set[str], parent: str) -> NewTask:
        kind = self.plan.kind if node.key == "parent" else "task"
        metadata = {
            "beadloom_format": "1",
            "beadloom_project": self.project,
            "beadloom_item": self.plan.key,
            "beadloom_assignment": node.key,
            "beadloom_role": node.role,
            "beadloom_operation": token,
        }
        description = f"epic: {self.plan.key}\nrefs: {', '.join(node.refs)}\nrole: {node.role}"
        return NewTask(
            node.key,
            kind,
            f"[{self.plan.key}] {node.role} — {node.key}",
            description,
            tuple(metadata.items()),
            tuple(d for d in node.depends_on if d in creating),
            parent,
        )

    def read(self, token: str) -> tuple[dict[str, str], set[tuple[str, str]]]:
        rows = related(self.tracker.read(), self.plan.key)
        if not rows:
            return {}, set()
        _, items = resolve_item(rows, self.project, self.plan.key, None)
        ids = {a.logical_id: a.task for a in items.values()}
        if self.full and "parent" not in ids:
            raise TrackerError("missing_parent")
        edges = set()
        for row in rows:
            item = items[str(row["id"])]
            spec = self.nodes.get(item.logical_id)
            if (
                not spec
                or item.operation != token
                or item.role != spec.role
                or item.refs != tuple(sorted(spec.refs))
                or item.status != "open"
                or item.owner
                or row.get("issue_type") != (self.plan.kind if spec.key == "parent" else "task")
            ):
                raise TrackerError("graph_conflict")
            links = row.get("dependencies", [])
            if not isinstance(links, list):
                raise TrackerError("invalid_links")
            parents = [e.get("depends_on_id") for e in links if e.get("type") == "parent-child"]
            if parents != ([ids["parent"]] if self.full and spec.key != "parent" else []):
                raise TrackerError("parent_conflict")
            for dep in item.dependencies:
                if dep not in items or items[dep].logical_id not in spec.depends_on:
                    raise TrackerError("dependency_conflict")
                edges.add((item.task, dep))
        return ids, edges

    def _missing_edges(
        self, ids: dict[str, str], edges: set[tuple[str, str]]
    ) -> set[tuple[str, str]]:
        return {
            (ids[node.key], ids[d]) for node in self.nodes.values() for d in node.depends_on
        } - edges

    def observe(self, token: str, step: str) -> str | Absent:
        ids, edges = self.read(token)
        if step == "parent":
            return ids.get("parent") or ABSENT
        if len(ids) != len(self.nodes) or self._missing_edges(ids, edges):
            return ABSENT
        return canonical(ids)

    def write(self, token: str, step: str, check: Callable[[], bool]) -> None:
        ids, _ = self.read(token)
        keys = {"parent"} if step == "parent" else set(self.nodes) - {"parent"}
        missing = keys - ids.keys()
        if missing:
            nodes = tuple(
                self._task(n, token, missing, ids.get("parent", ""))
                for n in self.nodes.values()
                if n.key in missing
            )
            if check() is not True:
                raise TrackerError("authority_lost")
            allocated = self.tracker.allocate(nodes)
            ids, edges = self.read(token)
            if set(allocated) != missing or any(ids.get(k) != v for k, v in allocated.items()):
                raise TrackerError("allocation_mismatch")
        if step == "parent":
            return
        ids, edges = self.read(token)
        if set(ids) != set(self.nodes):
            raise TrackerError("incomplete_graph")
        for task, dep in sorted(self._missing_edges(ids, edges)):
            if check() is not True:
                raise TrackerError("authority_lost")
            self.tracker.link(task, dep)
            after, verified = self.read(token)
            if after != ids or (task, dep) not in verified:
                raise TrackerError("dependency_conflict")
