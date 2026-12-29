"""Corroborate public tracker facts without granting authority or revealing work notes."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import shutil
import sqlite3
import tempfile
from pathlib import Path
from typing import TYPE_CHECKING

from beadloom.application.active_table.row_ids import names_bead
from beadloom.application.active_table.statuses import bd_status_to_cell, states_agree
from beadloom.application.active_table.table import find_status_column, split_table_row
from beadloom.application.work.plan_model import MAX_SPEC_BYTES
from beadloom.application.work.policy import InvalidPolicyError, competing_root, project_file
from beadloom.doc_sync.axes_section import read_axes_section
from beadloom.infrastructure.db import readonly_connection
from beadloom.infrastructure.repository import get_node
from beadloom.infrastructure.work_host.channel import MAX_BODY

if TYPE_CHECKING:
    from beadloom.application.work.policy import Policy
    from beadloom.application.work.snapshot import Assignment


class BindingError(ValueError):
    """A missing or inconsistent binding, safe to describe without disclosing raw data."""


def specifications(
    root: Path, planning: str, key: str, refs: list[str]
) -> tuple[list[dict[str, str]], bool]:
    """Expose digests of specifications only. Never return working notes or author text."""
    folder = f"{planning}/{key}"
    if competing_root(root, planning, key):
        raise BindingError("ambiguous_root")
    documents = []
    declared = False
    for kind in ("BRIEF", "PRD", "RFC", "CONTEXT", "PLAN"):
        relative = f"{folder}/{kind}.md"
        path = project_file(root, relative)
        if not path.exists():
            continue
        if not path.is_file():
            raise BindingError("invalid_document")
        if path.stat().st_size > MAX_SPEC_BYTES:
            raise BindingError("oversized_document")
        body = path.read_bytes()
        digest = hashlib.sha256(body)
        if kind in {"BRIEF", "RFC"}:
            section = read_axes_section(body.decode("utf-8"))
            if section and section.axes:
                kept = {a.node for a in section.kept}
                excluded = {a.node for a in section.axes if not a.in_scope}
                if not set(refs) <= kept or set(refs) & excluded:
                    raise BindingError("scope_conflict")
                declared = True
        documents.append(
            {"kind": kind, "path": relative, "digest": "sha256:" + digest.hexdigest()}
        )
    kinds = {doc["kind"] for doc in documents}
    if "BRIEF" in kinds and len(kinds) > 1:
        raise BindingError("ambiguous_route")
    return documents, declared


def _index_version(root: Path, database: Path) -> tuple[int, int, int, int]:
    """Never infer a complete snapshot while SQLite has uncheckpointed pages."""
    for suffix in ("-wal", "-journal"):
        sidecar = project_file(root, ".beadloom/beadloom.db" + suffix)
        if sidecar.exists() and sidecar.stat().st_size:
            raise OSError("Index has a pending journal.")
    if not database.is_file():
        raise OSError("No local index.")
    info = database.stat()
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def check_graph(root: Path, refs: list[str]) -> dict[str, object]:
    """An index can corroborate names. It cannot certify the approved scope."""
    try:
        database = project_file(root, ".beadloom/beadloom.db")
        version = _index_version(root, database)
        # Even mode=ro creates WAL sidecars. Keep SQLite entirely off the checkout.
        with tempfile.TemporaryDirectory(prefix="beadloom-inspect-") as directory:
            copy = Path(directory) / "index.db"
            shutil.copyfile(database, copy)
            if _index_version(root, database) != version:
                return {"status": "unavailable"}
            with readonly_connection(copy) as conn:
                unresolved = [ref for ref in refs if get_node(conn, ref) is None]
    except (OSError, InvalidPolicyError, sqlite3.Error):
        return {"status": "unavailable"}
    return {"status": "incomplete" if unresolved else "indexed", "unresolved": unresolved}


def _active_row(root: Path, planning: str, assignment: Assignment, *, blocked: bool) -> str:
    """Compare only the selected status cell. No working text leaves this function."""
    path = project_file(root, f"{planning}/{assignment.key}/ACTIVE.md")
    if not path.is_file():
        return "missing"
    # Each note fits one request, but the history has no aggregate size limit.
    previous = ""
    index = None
    status = None
    try:
        with path.open(encoding="utf-8") as stream:
            while line := stream.readline(MAX_BODY + 1):
                if len(line) > MAX_BODY:
                    return "unavailable"
                if index is None:
                    column = find_status_column([previous, line])
                    previous = line
                    if column is not None:
                        _, index = column
                    continue
                cells = split_table_row(line)
                if not cells:
                    break
                if names_bead(cells[0], assignment.task):
                    if status is not None:
                        return "ambiguous"
                    status = cells[index] if len(cells) > index else ""
    except UnicodeError:
        return "unavailable"
    if status is None:
        return "missing"
    state = "blocked" if blocked and assignment.status == "open" else assignment.status
    if assignment.tracking and state in ("open", "closed"):
        state = "tracking"
    wanted = bd_status_to_cell(state)
    return "matches" if wanted and states_agree(status, wanted) else "stale"


def check_records(
    root: Path,
    policy: Policy,
    key: str,
    refs: list[str],
    assignment: Assignment | None,
    *,
    blocked: bool,
) -> dict[str, object]:
    """Report document, index and progress gaps independently of the live tracker."""
    documents, declared = specifications(root, policy.root, key, refs)
    missing = ["authority_unbound", "approved_scope", "checkpoint", "candidate", "evidence"]
    if not declared:
        missing.append("declared_scope")
    graph = check_graph(root, refs)
    if graph["status"] != "indexed":
        missing.append("graph_refs")
    active = None
    if assignment:
        active = _active_row(root, policy.root, assignment, blocked=blocked)
        if active != "matches":
            missing.append("active_row")
    kinds = {doc["kind"] for doc in documents}
    if not kinds:
        missing.append("planning_documents")
    elif "BRIEF" not in kinds:
        missing.extend(sorted({"PRD", "RFC", "CONTEXT", "PLAN"} - kinds))
    return {
        "graph": graph,
        "active_row": active,
        "documents": documents,
        "scope": "declared" if declared else "unavailable",
        "missing": missing,
    }
