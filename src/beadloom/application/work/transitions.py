"""Pure ownership, checkpoint and transfer rules. No destination writes."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import asdict, replace
from typing import TYPE_CHECKING

from beadloom.application.work.plan_model import canonical
from beadloom.application.work.project_model import validate_issue
from beadloom.application.work.projection import digest
from beadloom.application.work.role_rules import restart_round
from beadloom.application.work.tracker import MAX_COMMENT_BYTES, TrackerError
from beadloom.application.work.transfer_model import (
    Accept,
    Freeze,
    Offer,
    RecordCheck,
    Save,
    Take,
    Withdraw,
)

if TYPE_CHECKING:
    from beadloom.application.work.item import Claim, Item
    from beadloom.application.work.protection import HostBinding
    from beadloom.application.work.transfer_model import Change


def actions(
    actor: HostBinding, item: Item, task: str, *, maintainer: bool = False
) -> tuple[str, ...]:
    state = item.claims[task]
    if state.closed or item.completion or item.current("request_changes"):
        raise TrackerError("role_unavailable")
    if actor.claim != max(1, state.generation):
        raise TrackerError("stale_claim")
    if actor.candidate != item.candidate:
        raise TrackerError("candidate_changed")
    if not state.owner:
        if any(
            e.subject.task == task and e.subject.generation == actor.generation
            for e in item.history
        ):
            raise TrackerError("stale_claim")
        return ("claim",)
    if state.retirement and actor.generation == state.retirement.lease:
        raise TrackerError("stale_claim")
    if state.offered_to:
        if actor.principal == state.offered_to and actor.generation != state.lease:
            return ("accept",)
        if actor.principal == state.owner or maintainer:
            return ("withdraw",) if actor.generation != state.lease else ()
        raise TrackerError("not_recipient")
    if state.retirement:
        if maintainer and actor.principal != state.owner:
            return ("offer",)
        raise TrackerError("stale_claim")
    if actor.principal != state.owner or actor.generation != state.lease:
        raise TrackerError("stale_claim")
    if any(v.subject.task == task for v in item.current("approve")):
        return ("checkpoint",)
    if state.checkpoint and state.revision == item.candidate and not state.blockers:
        return ("checkpoint", "offer", "record_check")
    return ("checkpoint", "record_check")


def frozen(item: Item, task: str) -> Freeze:
    state = item.claims[task]
    if state.retirement:
        original = state.retirement
        if (
            original.key != item.created.key
            or original.task != task
            or original.owner != state.owner
            or original.candidate != item.candidate
            or original.checkpoint != state.checkpoint
            or state.lease
            or original.generation >= state.generation
        ):
            raise TrackerError("sender_not_frozen")
        return original
    if not state.owner or not state.offered_to or not state.freeze:
        raise TrackerError("missing_offer")
    return Freeze(
        item.created.key,
        task,
        state.owner,
        state.generation,
        state.lease,
        state.checkpoint,
        state.revision,
        state.offered_to,
    )


def _recipient(value: str, principal: str) -> None:
    if not value.strip() or value == principal or not value.isprintable() or value.startswith("-"):
        raise TrackerError("invalid_recipient")


def _saved(item: Item, state: Claim, change: Save, token: str) -> Claim:
    if change.candidate != item.candidate and any(
        c.offered_to or c.retirement for c in item.claims.values()
    ):
        raise TrackerError("transfer_in_progress")
    for observation in change.issues:
        validate_issue(observation)
    if len(set(change.issues)) != len(change.issues):
        raise TrackerError("invalid_observation")
    if type(change.previous) is not int or change.previous != state.checkpoint:
        raise TrackerError("stale_checkpoint")
    if change.offer_to is not None:
        _recipient(change.offer_to, state.owner or "")
        if change.blockers:
            raise TrackerError("checkpoint_blocked")
    if not change.next_action.strip() or not set(change.decisions) <= {
        d.id for d in item.approval.decisions
    }:
        raise TrackerError("invalid_checkpoint")
    return replace(
        state,
        checkpoint=state.checkpoint + 1,
        checkpoint_author=state.owner,
        done=change.done,
        questions=change.questions,
        blockers=change.blockers,
        next_action=change.next_action,
        offered_to=change.offer_to,
        revision=change.candidate,
        freeze=token if change.offer_to else "",
        seal="",
    )


def advance(item: Item, actor: HostBinding, task: str, change: Change, token: str) -> Item:
    """Apply one previously authorised action without changing the original snapshot."""
    state = item.claims[task]
    notes = item.notes
    if isinstance(change, (Accept, Take, RecordCheck)) and change.candidate != item.candidate:
        raise TrackerError("candidate_changed")
    if isinstance(change, (Accept, Offer, Withdraw)) and (
        type(change.checkpoint) is not int
        or not state.checkpoint
        or change.checkpoint != state.checkpoint
        or state.revision != item.candidate
    ):
        raise TrackerError("stale_checkpoint")
    if isinstance(change, (Take, Accept)):
        new = replace(
            state,
            owner=actor.principal,
            generation=max(1, state.generation)
            if isinstance(change, Take)
            else state.generation + 1,
            lease=actor.generation,
            offered_to=None,
            freeze="",
            retirement=None,
            seal="",
            marker=token,
        )
    elif isinstance(change, RecordCheck):
        new = state
    elif isinstance(change, Withdraw):
        if not change.reason.strip():
            raise TrackerError("reason_required")
        resume = actor.principal == state.owner
        new = replace(
            state,
            generation=state.generation + 1,
            lease=actor.generation if resume else "",
            offered_to=None,
            freeze="" if resume else state.freeze,
            seal="" if resume else state.seal,
            retirement=None if resume else frozen(item, task),
        )
    elif isinstance(change, Offer):
        _recipient(change.recipient, actor.principal)
        _recipient(change.recipient, state.owner or "")
        new = replace(
            state, offered_to=change.recipient, freeze=state.freeze if state.retirement else token
        )
    else:
        if change.offer_to is not None and any(
            v.subject.task == task for v in item.current("approve")
        ):
            raise TrackerError("action_not_allowed")
        new = _saved(item, state, change, token)
        # The indented JSON is one literal note. Markdown in the payload cannot
        # create another status table, heading or marker.
        text = canonical(
            {
                "task": task,
                "checkpoint": new.checkpoint,
                "done": change.done,
                "decisions": change.decisions,
                "questions": change.questions,
                "blockers": change.blockers,
                "next": change.next_action,
            }
        )
        notes = (*notes, f"<!-- checkpoint:{token} -->", f"    {text}", "")
    candidate = change.candidate if isinstance(change, Save) else item.candidate
    authors = item.authors
    if actor.role == "review" and candidate != item.candidate:
        raise TrackerError("review_read_only")
    if (actor.role == "dev" and isinstance(change, (Take, Accept))) or candidate != item.candidate:
        authors = tuple(sorted({*authors, actor.principal}))
    result = replace(
        item, candidate=candidate, claims={**item.claims, task: new}, notes=notes, authors=authors
    )
    if candidate != item.candidate:
        approved = item.current("approve")
        # A finished Test or Tech Writer already binds the certificate to
        # this head, even before a review or in a BRIEF without one.
        verified = any(e.subject.role != "dev" for e in item.current("finish_role"))
        if approved or verified:
            if new.offered_to or (approved and actor.role != "tech-writer"):
                raise TrackerError("new_review_required")
            return restart_round(result, token)
    return result


def effects(change: Change, before: Item, after: Item, *, reoffer: bool) -> tuple[str, ...]:
    steps = []
    if after.round != before.round:
        steps.append("retire")
    if isinstance(change, Save):
        steps.append("comment")
    if (isinstance(change, Offer) and not reoffer) or (
        isinstance(change, Save) and change.offer_to
    ):
        steps.append("freeze")
    if isinstance(change, (Take, Accept)):
        steps.append("owner")
    if after.round != before.round:
        steps.extend(
            "task/" + task for task, c in after.claims.items() if c != before.claims[task]
        )
    return (*steps, "records", "active")


def comment(change: Save, token: str) -> str:
    header = f"CHECKPOINT {change.previous + 1} [flow:{token}] "
    payload = canonical(asdict(change))
    # Keep one exact marker even when the journaled payload cannot fit in
    # a tracker comment. A retry recomputes the digest from the full intent.
    if len((header + payload).encode()) > MAX_COMMENT_BYTES:
        return header + digest(payload.encode())
    return header + payload
