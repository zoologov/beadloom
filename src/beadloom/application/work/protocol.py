"""One versioned request boundary for CLI, MCP and the trusted host."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import json
import re
from functools import lru_cache
from importlib.resources import files
from typing import TYPE_CHECKING, Any

from beadloom.application.work.catalog import ENTRIES
from beadloom.application.work.inspection import Selection, inspect_work, refusal
from beadloom.application.work.plan_model import PlanningError, canonical
from beadloom.application.work.policy import InvalidPolicyError
from beadloom.application.work.records import BindingError
from beadloom.application.work.resume import ReadUnavailableError
from beadloom.application.work.tracker import (
    AcceptedElsewhereError,
    CheckpointDueError,
    PartialOperationError,
    SnapshotConflictError,
    TrackerError,
    UnresolvedRefsError,
)
from beadloom.infrastructure.work_host import channel
from beadloom.infrastructure.work_host.journal import JournalError

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping, Sequence
    from pathlib import Path
    from socket import socket

    from beadloom.application.work.authority import ReadChannel
    from beadloom.application.work.bridge import WorkHost
    from beadloom.application.work.protection import ControlChannel

MAX_BODY = channel.MAX_BODY
OWNERS = {action: name for name, entry in ENTRIES.items() for action in entry.actions}
CONFLICT = {
    "intent_mismatch",
    "stale_context",
    "stale_version",
    "stale_claim",
    "binding_mismatch",
    "authority_mismatch",
    "candidate_changed",
    "overlapping_local_edits",
    "item_busy",
    "ambiguous_root",
    "authority_busy",
    "stale_checkpoint",
    "stale_binding",
    "approval_changed",
}
UNAVAILABLE = {
    "tracker_offline",
    "migration_required",
    "authority_unbound",
    "unavailable_store",
    "candidate_unavailable",
    "missing_capability",
    "role_source_required",
    "transitions_unverified",
    "integration_unverified",
    "isolation_unverified",
    "missing_project_records",
}


def schema(operation: str) -> dict[str, Any]:
    if operation not in {"inspect", "apply"}:
        raise ValueError("invalid_operation")
    resource = files("beadloom.application.work").joinpath(f"work-{operation}.v1.schema.json")
    return dict(json.loads(resource.read_text(encoding="utf-8")))


@lru_cache(maxsize=2)
def _validator(operation: str) -> Any:
    # jsonschema currently ships without a py.typed marker.
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

    return Draft202012Validator(schema(operation))


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate_field")
    return result


def _validate_tree(data: object, depth: int = 0) -> None:
    if depth > 16:
        raise ValueError("invalid_depth")
    if type(data) is dict:
        for key, value in data.items():
            if not isinstance(key, str):
                raise ValueError("invalid_field")
            _validate_tree(value, depth + 1)
    elif type(data) is list:
        for element in data:
            _validate_tree(element, depth + 1)
    elif type(data) is str:
        data.encode("utf-8")
        if "\x00" in data:
            raise ValueError("invalid_text")
    elif type(data) is not int or data < 0 or data >= 2**63:
        raise ValueError("invalid_value")


class _InvalidApplyError(ValueError):
    """Report only server-defined field names, never unvalidated request values."""

    def __init__(self, body: dict[str, Any]) -> None:
        super().__init__("invalid_request")
        rules = _validator("apply").schema
        self.missing = [name for name in rules["required"] if name not in body]
        for branch in rules["oneOf"]:
            fields = branch["properties"]
            action = fields["action"]["const"]
            if body.get("action") != action:
                continue
            if action not in rules["if"]["properties"]["action"]["enum"]:
                self.missing.extend(name for name in rules["else"]["required"] if name not in body)
            inputs = body.get("input")
            if isinstance(inputs, dict):
                definition = fields["input"]["$ref"].removeprefix("#/$defs/")
                required = rules["$defs"][definition]["required"]
                self.missing.extend(f"input.{name}" for name in required if name not in inputs)
            break


class _MissingReceiptError(ValueError):
    def __init__(self, body: dict[str, Any]) -> None:
        super().__init__("invalid_request")
        self.body = body


def _refresh(body: dict[str, Any]) -> str:
    if "task" in body:
        return f"beadloom flow --task {body['task']} --json"
    return f"beadloom flow --key {body['input']['key']} --json"


def decode(raw: object, operation: str) -> dict[str, Any]:
    if isinstance(raw, bytes):
        if len(raw) > MAX_BODY:
            raise ValueError("request_too_large")
        raw = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    _validate_tree(raw)
    if (
        operation == "apply"
        and isinstance(raw, dict)
        and "context_receipt" not in raw
        and len(canonical(raw).encode()) <= MAX_BODY
        and _validator(operation).is_valid(raw | {"context_receipt": "missing"})
        and raw.get("task", raw["input"].get("key", "")).isprintable()
    ):
        raise _MissingReceiptError(raw)
    if not isinstance(raw, dict) or len(canonical(raw).encode()) > MAX_BODY:
        raise ValueError("invalid_request")
    if not _validator(operation).is_valid(raw):
        if operation == "apply":
            raise _InvalidApplyError(raw)
        raise ValueError("invalid_request")
    for field in ("task", "key", "request_id", "context_receipt", "authority_epoch", "project"):
        if field in raw and not raw[field].isprintable():
            raise ValueError("invalid_identifier")
    return raw


def effects(rows: tuple[tuple[str, str | None], ...]) -> list[dict[str, str]]:
    return [
        {"destination": k, "state": "verified" if v is not None else "pending"} for k, v in rows
    ]


def _failure(exc: Exception, body: dict[str, Any]) -> dict[str, object]:
    if isinstance(exc, PartialOperationError):
        return refusal(
            "partial_operation",
            "Inspect the pending request and resume the original operation.",
            outcome="partial",
        ) | {
            "request_id": exc.request_id,
            "version": body["expected_version"],
            "effects": effects(
                tuple((v, "ok") for v in exc.verified) + tuple((v, None) for v in exc.missing)
            ),
            "missing": list(exc.missing),
            "next": ["inspect_pending"],
        }
    reason = str(exc)
    if reason == "candidate_unavailable:overlapping_local_edits":
        reason = "overlapping_local_edits"
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,80}(?::[A-Za-z0-9_.-]{1,120})?", reason):
        reason = "verification_failed"
    outcome = (
        "conflict" if reason in CONFLICT else "unavailable" if reason in UNAVAILABLE else "refused"
    )
    messages = {
        "candidate_changed": "Reconcile the candidate with the approved revision.",
        "candidate_unavailable": "Restore the missing change set and verify its evidence.",
        "overlapping_local_edits": "Preserve the local edits and reconcile in a clean workspace.",
        "unresolved_refs": "Restore the approved graph references and rebuild the project index.",
        "ambiguous_root": "Resolve the authoritative planning root before resuming.",
        "binding_mismatch": "Verify the project identity and assignment before resuming.",
        "tracker_offline": "Reconnect to the live tracker to verify current ownership.",
        "checkpoint_due": "Record a checkpoint before further progress.",
    }
    message = messages.get(reason, "Refresh the authorised context and check prerequisites.")
    details: dict[str, object] = {"missing": [reason], "effects": [], "next": ["inspect"]}
    if isinstance(exc, SnapshotConflictError):
        details["version"] = exc.version
    if isinstance(exc, UnresolvedRefsError) and "action" not in body and exc.refs:
        details["unresolved_refs"] = list(exc.refs)
        message += " Missing graph nodes include " + ", ".join(exc.refs) + "."
    if isinstance(exc, CheckpointDueError):
        details["elapsed_seconds"] = exc.elapsed
        message += f" Elapsed time since the last measurement was {exc.elapsed:g} seconds."
    if isinstance(exc, AcceptedElsewhereError):
        details.update(owner=exc.owner, ownership_verified=True)
        message = (
            f"The other authorised session accepted the offer. Confirmed owner is {exc.owner}."
        )
    if "action" in body:
        command = _refresh(body)
        details["next"] = [command]
        message += f" Run {command}."
    return refusal(reason, message, outcome=outcome) | details


def _blocked(result: dict[str, object], body: dict[str, Any], point: str) -> dict[str, object]:
    """Report only the refusal rule and the validated action it prevented."""
    if "action" in body and result.get("outcome") != "partial":
        result["guard"] = {
            "rule": result["reason"],
            "coverage": body["action"],
            "enforcement_point": point,
        }
    return result


def dispatch(
    root: Path,
    raw: object,
    *,
    write: bool,
    tracker: Callable[[Path], Sequence[Mapping[str, object]] | None],
    host: object = None,
    entry: str | None = None,
    reader: ReadChannel | None = None,
    controls: ControlChannel | None = None,
) -> dict[str, object]:
    """Only trusted embedding code supplies bindings. No implicit local writer."""
    if host is None and channel.connected():
        try:
            answer = channel.call(root, raw, write=write, entry=entry, report_loss=True)
        except channel.ReplyLostError:
            try:
                submitted = decode(raw, "apply")
            except (ValueError, TypeError, OverflowError, RecursionError):
                return refusal("invalid_request", "Check the request before reconnecting.")
            # A missing reply proves neither absence nor success at any destination.
            return refusal(
                "reply_lost",
                "Reconnect, inspect by ID and retry only the original request.",
                outcome="partial",
            ) | {
                "request_id": submitted["request_id"],
                "version": submitted["expected_version"],
                "effects": effects((("host", None),)),
                "missing": ["host"],
                "next": ["inspect_pending"],
            }
        if answer is None:
            return refusal(
                "channel_unavailable",
                "Inspect the request ID before retrying.",
                outcome="unavailable",
            )
        return answer
    if write and host is None and (reader is not None or controls is not None):
        return inspect_work(
            root,
            Selection(entry or "coordinator", request=True),
            tracker=tracker,
            reader=reader,
            controls=controls,
        )
    try:
        body = decode(raw, "apply" if write else "inspect")
    except _MissingReceiptError as exc:
        command = _refresh(exc.body)
        return _blocked(
            refusal("invalid_request", f"Missing context receipt. Run {command}.")
            | {"missing": ["context_receipt"], "next": [command]},
            exc.body,
            "command",
        )
    except _InvalidApplyError as exc:
        return refusal(
            "invalid_request", "Supply one version 1 request with the documented fields."
        ) | {"missing": exc.missing}
    except (ValueError, TypeError, OverflowError, RecursionError):
        return refusal(
            "invalid_request" if write else "invalid_selection",
            "Supply one version 1 request with the documented fields.",
        )
    if write:
        owner = OWNERS[body["action"]]
        if entry is not None and entry != owner:
            return _blocked(
                refusal("wrong_command", f"Submit this action through beadloom flow {owner}."),
                body,
                "command",
            )
        selection = Selection(owner, request=True)
    else:
        selection = Selection(**{k: v for k, v in body.items() if k != "contract_version"})
        if not selection.valid():
            return refusal("invalid_selection", "Check the command and its selectors.")
    if host is None:
        return inspect_work(root, selection, tracker=tracker, reader=reader, controls=controls)
    from beadloom.application.work.bridge import WorkHost

    if not isinstance(host, WorkHost):
        return refusal("authority_unbound", "Restore the verified host.", outcome="unavailable")
    try:
        return host.apply(root, body) if write else host.inspect(root, selection)
    except (
        JournalError,
        PlanningError,
        TrackerError,
        InvalidPolicyError,
        BindingError,
        ReadUnavailableError,
    ) as exc:
        return _blocked(_failure(exc, body), body, "transition")
    except Exception:
        # External providers may raise exceptions containing private data.
        return refusal(
            "provider_unavailable",
            "Inspect the last confirmed state before retrying.",
            outcome="unavailable",
        )


def serve(peer: socket, host: WorkHost) -> None:
    """Bind the host endpoint to the authorised workspace for this session."""
    binding = host.controls.binding

    def handle(packet: dict[str, object]) -> dict[str, object]:
        raw = packet.get("body")
        write = packet.get("write")
        entry = packet.get("entry")
        if (
            packet.get("workspace") != str(binding.workspace)
            or type(write) is not bool
            or not isinstance(raw, str)
            or (entry is not None and not isinstance(entry, str))
            or set(packet) != {"workspace", "body", "write", "entry"}
        ):
            return refusal("binding_mismatch", "Use the assigned workspace.", outcome="conflict")
        return dispatch(
            binding.root, raw.encode(), write=write, entry=entry, host=host, tracker=lambda _: ()
        )

    channel.serve_packets(peer, handle)
