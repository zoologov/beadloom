"""Read-back and recovery of closures, reopens and the one tracker completion marker."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.work.projection import active
from beadloom.application.work.role_graph import verified_graph
from beadloom.application.work.role_rules import advance_role
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.journal import ABSENT

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.destinations import Destinations
    from beadloom.application.work.item import Item
    from beadloom.application.work.role_model import Decision
    from beadloom.application.work.tracker import Tracker
    from beadloom.infrastructure.work_host.journal import Absent, Operation, Request


def completion_anchor(item: Item) -> str:
    return item.created.tasks.get("parent") or sorted(item.claims)[-1]


def _message(item: Item, token: str) -> str:
    return f"WORK COMPLETE [flow:{token}] {item.created.key} {item.candidate}"


def completion_marker(tracker: Tracker, item: Item, token: str | None) -> str | Absent:
    comments = tracker.comments(completion_anchor(item))
    found = [c for c in comments if c.startswith("WORK COMPLETE ") or f"[flow:{token}]" in c]
    if not found:
        return ABSENT
    if not token or found != [_message(item, token)]:
        raise TrackerError("completion_conflict")
    return token


def verify_completion(tracker: Tracker, before: Item, after: Item, op: Operation) -> None:
    """Only a pending operation may have effects left to observe."""
    project = after.history[-1].subject.project
    confirmed = verified_graph(tracker, project, before, after)
    parent = before.created.tasks.get("parent")
    steps = (("task/" + parent,) if parent else ()) + ("completion",)
    if tuple(name for name, _ in op.effects) != steps or not op.token:
        raise TrackerError("completion_conflict")
    marker = completion_marker(tracker, before, op.token)
    for name, evidence in op.effects:
        if evidence is None and op.receipt is None:
            continue
        observed = marker == op.token if name == "completion" else parent in confirmed
        if evidence != op.token or not observed:
            raise TrackerError("completion_conflict")


def reconcile(
    d: Destinations,
    event: Decision,
    req: Request,
    check: Callable[[], bool],
    *,
    observe_only: bool = False,
    direct_completion: bool = False,
    before_write: Callable[
        [Callable[[], bool], Callable[[], bool] | None, Callable[[], None]], None
    ]
    | None = None,
) -> Item:
    before = d.item
    tracker = d.ports.tracker
    preview = advance_role(before, event, "marker")
    tasks = tuple(t for t, c in preview.claims.items() if c != before.claims[t])
    steps = tuple("task/" + t for t in tasks)
    if event.action == "complete":
        steps += ("completion",)
    if active(before) != active(preview):
        steps += ("active",)

    def observe(token: str, name: str) -> str | Absent:
        after = advance_role(before, event, token)
        confirmed = verified_graph(tracker, d.binding.project, before, after)
        if name == "active":
            return d.files.observe("ACTIVE", active(after), active(before))
        if name == "completion":
            return completion_marker(tracker, before, token)
        return token if name.removeprefix("task/") in confirmed else ABSENT

    def settle(token: str) -> None:
        if d.ports.settled(token) is not True:
            raise TrackerError("earlier_writer_unknown")

    def observe_pending(token: str, name: str) -> str | Absent:
        seen = observe(token, name)
        # Direct completion checks the remote head and required results in
        # recover's write authorisation. Wait before that check, then look
        # again for a late effect in write(). Squash has its own final probe.
        if seen is ABSENT and direct_completion:
            settle(token)
        return seen

    def write(token: str, name: str) -> None:
        if observe_only:
            raise TrackerError("completion_unconfirmed")

        def absent() -> bool:
            if not direct_completion:
                settle(token)
            return observe(token, name) is ABSENT

        def missing_marker() -> bool:
            return completion_marker(tracker, before, token) is ABSENT

        def publish() -> None:
            if name == "active":
                d.files.publish(
                    "ACTIVE", active(advance_role(before, event, token)), active(before)
                )
            elif name == "completion":
                tracker.comment(completion_anchor(before), _message(before, token))
            else:
                task = name.removeprefix("task/")
                tracker.transition(task, token, closed=preview.claims[task].closed)

        if not absent():
            return
        if before_write is not None:
            before_write(absent, missing_marker if name == "completion" else None, publish)
        elif name == "completion" or check() is not True:
            raise TrackerError("authority_lost")
        else:
            publish()

    operation = d.tx.recover(req, steps, authorise=check, observe=observe_pending, write=write)
    after = advance_role(before, event, operation.token)
    for name, proof in operation.effects:
        if observe(operation.token, name) != proof:
            raise TrackerError("effect_conflict")
    verified_graph(tracker, d.binding.project, after)
    if d.files.observe("ACTIVE", active(after)) is ABSENT:
        raise TrackerError("missing_active")
    if event.action in {"finish_role", "rework"}:
        ready = tracker.ready()
        if any(after.ready(t) and t not in ready for t in after.claims):
            raise TrackerError("readiness_unconfirmed")
    return after
