"""Verify each tracker, document and fencing effect before publishing a checkpoint."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from typing import TYPE_CHECKING

from beadloom.application.work.plan_model import canonical
from beadloom.application.work.projection import active, digest
from beadloom.application.work.records import check_graph, specifications
from beadloom.application.work.role_graph import schedule, verified_graph
from beadloom.application.work.role_rules import active_seals
from beadloom.application.work.tracker import ProjectChange, TrackerError, UnresolvedRefsError
from beadloom.application.work.transfer_model import ACTIONS, Accept, Save, Take, Withdraw
from beadloom.application.work.transitions import advance, comment, frozen
from beadloom.infrastructure.work_host.journal import ABSENT

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.item import Item
    from beadloom.application.work.projection import WorkingFiles
    from beadloom.application.work.protection import HostBinding
    from beadloom.application.work.role_model import Decision
    from beadloom.application.work.tracker import WorkflowPorts
    from beadloom.application.work.transfer_model import Candidate, Change, Workspaces
    from beadloom.infrastructure.work_host.journal import Absent, Operation, Operations


@dataclass(frozen=True)
class Destinations:
    binding: HostBinding
    task: str
    item: Item
    files: WorkingFiles
    ports: WorkflowPorts
    rooms: Workspaces
    tx: Operations
    review_candidate: Candidate | None = None
    retirement: Decision | None = None

    def check_scope(self, planning: str, *, explain: bool = False) -> None:
        refs = sorted({r for spec in self.item.approval.assignments for r in spec.refs})
        docs, declared = specifications(self.binding.root, planning, self.binding.key, refs)
        if not declared or {r["kind"]: r["digest"] for r in docs} != dict(
            self.item.approval.documents
        ):
            raise TrackerError("approval_changed")
        graph = check_graph(self.binding.root, refs)
        if graph["status"] != "indexed":
            unresolved = graph.get("unresolved")
            if explain and isinstance(unresolved, list):
                raise UnresolvedRefsError(tuple(ref for ref in refs if ref in unresolved))
            raise TrackerError("unresolved_refs")

    def verify_tracker(self, after: Item | None = None) -> bool:
        """Accept one exact preimage or one exact postimage, never an arbitrary assignee."""
        confirmed = verified_graph(self.ports.tracker, self.binding.project, self.item, after)
        if self.task in confirmed:
            return True
        if not self.item.claims[self.task].owner and (
            not self.item.ready(self.task)
            or self.task not in schedule(self.item, self.ports.roles)[0]
            or self.task not in self.ports.tracker.ready()
        ):
            raise TrackerError("not_ready")
        return False

    def check_seal(self) -> None:
        claim = self.item.claims[self.task]
        if (
            not claim.seal
            or self.rooms.observe(claim.freeze, frozen(self.item, self.task)) != claim.seal
        ):
            raise TrackerError("sender_not_frozen")

    def check_active(self) -> None:
        if self.files.observe("ACTIVE", active(self.item)) is ABSENT:
            raise TrackerError("missing_active")

    def projection(self, change: Change) -> ProjectChange:
        after = advance(self.item, self.binding, self.task, change, "projection")
        return ProjectChange(
            self.binding.project,
            self.binding.key,
            self.item.approval.outcome,
            self.item.approval.issues,
            ACTIONS[type(change)],
            self.task,
            change.issues if isinstance(change, Save) else (),
            tasks=tuple(sorted(after.claims)),
            candidate=after.candidate,
            blocked=any(c.blockers for c in after.claims.values()),
        )

    def observe(self, change: Change, token: str, name: str) -> str | Absent | None:
        if name == "retire":
            if not self.retirement:
                return ABSENT
            if not self.ports.roles:
                raise TrackerError("role_source_required")
            active_seals(
                self.ports.roles, self.retirement.subject, self.item, self.retirement.evidence
            )
            return canonical(asdict(self.retirement))
        after = advance(self.item, self.binding, self.task, change, token)
        if name.startswith("task/"):
            confirmed = verified_graph(self.ports.tracker, self.binding.project, self.item, after)
            return token if name.removeprefix("task/") in confirmed else ABSENT
        if name == "owner":
            return token if self.verify_tracker(after) else ABSENT
        if name == "comment" and isinstance(change, Save):
            expected = comment(change, token)
            matches = [c for c in self.ports.tracker.comments(self.task) if f"[flow:{token}]" in c]
            if not matches:
                return ABSENT
            if matches != [expected]:
                raise TrackerError("comment_conflict")
            return digest(expected.encode())
        if name == "freeze":
            return self.rooms.observe(token, frozen(after, self.task))
        if name == "records":
            return self.ports.records.observe(self.tx, token, self.projection(change))
        if name == "active":
            return self.files.observe("ACTIVE", active(after), active(self.item))
        raise TrackerError("unknown_destination")

    def write(self, change: Change, token: str, name: str, authorise: Callable[[], bool]) -> None:
        def require_live() -> None:
            if authorise() is not True:
                raise TrackerError("authority_lost")

        if self.ports.settled(token) is not True:
            raise TrackerError("earlier_writer_unknown")
        after = advance(self.item, self.binding, self.task, change, token)
        # An earlier claim is no proof of ownership at this effect.
        if after.round != self.item.round:
            confirmed = verified_graph(self.ports.tracker, self.binding.project, self.item, after)
            if name.startswith("task/"):
                task = name.removeprefix("task/")
                if task not in confirmed:
                    require_live()
                    self.ports.tracker.transition(task, token, closed=False)
                return
            if name != "comment" and confirmed != set(after.claims):
                raise TrackerError("stale_claim")
        elif name != "owner" and not self.verify_tracker(after):
            raise TrackerError("stale_claim")
        if name == "owner":
            if self.verify_tracker(after):
                return
            if isinstance(change, Accept):
                self.check_seal()
            require_live()
            self.ports.tracker.assign(
                self.task, self.binding.principal, token, claim=isinstance(change, Take)
            )
        elif name == "comment" and isinstance(change, Save):
            # The outgoing writer may have appended while settled() waited.
            if self.observe(change, token, name) is ABSENT:
                text = comment(change, token)
                require_live()
                self.ports.tracker.comment(self.task, text)
        elif name == "freeze":
            require_live()
            self.rooms.freeze(token, frozen(after, self.task))
        elif name == "records":
            require_live()
            self.ports.records.publish(self.tx, token, self.projection(change), authorise)
        elif name == "active":
            require_live()
            self.files.publish("ACTIVE", active(after), active(self.item))
        else:
            raise TrackerError("unknown_destination")

    def verify(self, change: Change, operation: Operation) -> Item:
        after = advance(self.item, self.binding, self.task, change, operation.token)
        for name, proof in operation.effects:
            if self.observe(change, operation.token, name) != proof:
                raise TrackerError("effect_conflict")
            if name == "freeze" and proof is not None:
                updated = replace(after.claims[self.task], seal=proof)
                after = replace(after, claims={**after.claims, self.task: updated})
        if isinstance(change, (Accept, Withdraw)):
            self.check_seal()
        if after.round != self.item.round:
            verified_graph(self.ports.tracker, self.binding.project, after)
            ready = self.ports.tracker.ready()
            if any(after.ready(t) and t not in ready for t in after.claims):
                raise TrackerError("readiness_unconfirmed")
        elif not self.verify_tracker(after):
            raise TrackerError("stale_claim")
        return after
