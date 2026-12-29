"""Shell-independent workflow discovery. Inspection never reserves work."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.application.work.catalog import ENTRIES, VERSION
from beadloom.application.work.policy import InvalidPolicyError, instructions, read_policy
from beadloom.application.work.protection import assess
from beadloom.application.work.records import BindingError
from beadloom.application.work.resume import ReadUnavailableError, confirmed_snapshot
from beadloom.application.work.snapshot import public_snapshot, read_export

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path

    from beadloom.application.work.authority import ReadChannel
    from beadloom.application.work.protection import ControlChannel


@dataclass(frozen=True)
class Selection:
    entry: str = "start"
    key: str | None = None
    task: str | None = None
    target: str | None = None
    document: str | None = None
    request: bool = False

    def valid(self) -> bool:
        if self.entry != "start" and self.entry not in ENTRIES:
            return False
        if self.request:
            return (
                self.entry in ENTRIES
                and bool(ENTRIES[self.entry].actions)
                and not any(
                    value is not None
                    for value in (self.key, self.task, self.target, self.document)
                )
            )
        if self.key is not None and (
            self.entry not in ("start", "task-init", "coordinator")
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", self.key)
        ):
            return False
        if self.task is not None and (
            self.entry not in ("start", "checkpoint")
            or self.key is not None
            or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*", self.task)
        ):
            return False
        if self.target is not None and (
            self.entry != "task-init" or not self.key or not self.target.strip()
        ):
            return False
        return self.document is None or self.entry == "templates"


def refusal(reason: str, message: str, *, outcome: str = "invalid") -> dict[str, object]:
    """A refused read or unavailable capability grants no write permission."""
    return {
        "contract_version": VERSION,
        "outcome": outcome,
        "reason": reason,
        "message": message,
        "effects": [],
        "missing": [reason],
        "next": [message],
        "may_close": False,
        "allowed_actions": [],
    }


def inspect_work(
    root: Path,
    selection: Selection,
    *,
    tracker: Callable[[Path], Sequence[Mapping[str, object]] | None] | None = None,
    reader: ReadChannel | None = None,
    controls: ControlChannel | None = None,
) -> dict[str, object]:
    if not selection.valid():
        return refusal("invalid_selection", "Check the command and its selectors.")
    try:
        policy = read_policy(root)
    except (OSError, InvalidPolicyError, UnicodeError) as exc:
        message = str(exc) if isinstance(exc, InvalidPolicyError) else "Cannot read workflow."
        return refusal("invalid_configuration", message)

    entry = selection.entry
    result: dict[str, object] = {
        "contract_version": VERSION,
        "outcome": "ok",
        "entry": entry,
        "project": policy.project,
        "enrolment": "unverified" if policy.project else "unbound",
        "trust": "local_preview",
        "remediation": {
            "transitions": "Connect a trusted authority for this project.",
            "integration": "Verify protected acceptance of the final candidate.",
            "isolation": "Verify a private workspace with separate writer privileges.",
        },
        "root": policy.root,
        "policy_digest": policy.digest,
        "language": policy.language,
        "commands": list(ENTRIES),
        "roles": policy.roles,
        "guidance": policy.guidance,
        "controls": {
            "transitions": "unverified",
            "integration": "unverified",
            "isolation": "unverified",
        },
        "allowed_actions": [],
        "may_close": False,
        "missing": [],
        "next": [],
    }
    if controls is not None:
        binding = controls.binding
        if (
            root.resolve() != binding.root
            or policy.project != binding.project
            or policy.digest != binding.policy
            or (selection.key is not None and selection.key != binding.key)
            or (selection.task is not None and selection.task != binding.task)
            or (reader is not None and not binding.covers(reader.access))
        ):
            return refusal(
                "binding_mismatch", "Use the assigned project and task.", outcome="conflict"
            )
        decision = assess(controls)
        if reader is not None and not decision.eligible:
            reason = next(iter(decision.reasons.values()))
            return refusal(reason, "Revalidate the reader workspace.", outcome="conflict")
        result["controls"] = decision.controls
        result["control_gaps"] = decision.reasons
        result["preflight"] = "eligible" if decision.eligible else "blocked"
        if selection.request:
            if decision.eligible:
                return result | refusal(
                    "transition_unavailable",
                    "Preflight passed. The transition service is not connected.",
                    outcome="unavailable",
                )
            failed = next((k for k, v in decision.controls.items() if v == "fail"), None)
            reason = decision.reasons[failed] if failed else next(iter(decision.reasons.values()))
            return result | refusal(
                reason,
                "Restore all three controls before requesting a transition.",
                outcome="refused" if failed else "unavailable",
            )
    if selection.request:
        if not policy.project:
            return result | refusal(
                "migration_required",
                "A verified project-wide conversion or fresh binding is required.",
                outcome="unavailable",
            )
        return result | refusal(
            "authority_unbound",
            "Managed writes require a verified authority, protected integration and isolation.",
            outcome="unavailable",
        )
    if entry == "templates":
        result["documents"] = sorted(policy.documents)
        if selection.document is not None:
            name = selection.document
            if name not in policy.documents:
                return refusal("unknown_document", "List templates to select a document.")
            result.update(
                document=name,
                content=policy.documents[name],
                template_language="en",
                source_version=VERSION,
            )
        return result
    if entry == "start" and not selection.key and not selection.task:
        result.update(
            purposes=policy.commands,
            next=["beadloom flow task-init", "beadloom flow --task <id>"],
        )
        return result
    if entry != "start":
        result["purpose"] = policy.commands[entry]
        if not selection.key and not selection.task:
            result.update(
                reason="needs_input",
                missing=list(ENTRIES[entry].selectors),
                next=[f"beadloom flow {entry} --help"],
            )
            return result
    if selection.target:
        result.update(
            key=selection.key,
            target=selection.target,
            phase="explore",
            next=["Derive impact for the target and confirm scope with the owner."],
            impact_argv=["beadloom", "impact", "--section", "--", selection.target],
        )
        return result
    if not policy.project:
        return result | refusal(
            "migration_required",
            "A declared project identity is required for work inspection.",
            outcome="unavailable",
        )
    if reader is not None:
        try:
            confirmed = confirmed_snapshot(
                root, policy, reader, key=selection.key, task=selection.task
            )
        except BindingError as exc:
            return refusal(
                str(exc), "Verify the assignment and request a new read.", outcome="conflict"
            )
        except ReadUnavailableError as exc:
            return refusal(str(exc), "Restore the missing read source.", outcome="unavailable")
        except (OSError, InvalidPolicyError, UnicodeError):
            return refusal(
                "read_unavailable", "Recheck the project binding.", outcome="unavailable"
            )
        if controls is not None and not assess(controls).eligible:
            return refusal("stale_binding", "Obtain a fresh host binding.", outcome="conflict")
        duties = instructions(policy, reader.access.revision.role, {"checkpoint", "coordinator"})
        return result | confirmed | duties
    rows = tracker(root) if tracker else None
    offline = rows is None
    if offline:
        rows = read_export(root)
    if rows is None:
        return result | refusal(
            "tracker_offline", "No complete local tracker response.", outcome="unavailable"
        )
    try:
        snapshot = public_snapshot(root, policy, rows, key=selection.key, task=selection.task)
    except BindingError as exc:
        if offline and str(exc) in {"task_not_found", "item_not_found"}:
            result["source"] = "export"
            return result | refusal(
                "tracker_offline",
                "The export cannot establish absence. Reconnect to the live tracker.",
                outcome="unavailable",
            )
        return result | refusal(
            str(exc), "Resolve the item binding before continuing.", outcome="conflict"
        )
    except (OSError, InvalidPolicyError, UnicodeError):
        return result | refusal(
            "unreadable_documents", "Cannot verify the document root.", outcome="unavailable"
        )
    if offline:
        snapshot.update(
            source="export",
            outcome="unavailable",
            reason="tracker_offline",
            message="Exported snapshot only. Reconnect before relying on status or ownership.",
            next=["Inspect again with the live tracker available."],
        )
    else:
        snapshot["source"] = "tracker"
    return result | snapshot
