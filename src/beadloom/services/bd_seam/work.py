"""The workflow host's explicitly bound embedded Beads tracker. No client configuration."""
# beadloom:component=bd-seam

from __future__ import annotations

import hashlib
import json
import re
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from beadloom.application.work.tracker import MAX_COMMENT_BYTES, TrackerError
from beadloom.services.bd_seam.answers import coverage_of, ready_ids
from beadloom.services.bd_seam.assumptions import BD_MEASURED_VERSION
from beadloom.services.bd_seam.client import BdResult, BdUnavailableError, run_bd
from beadloom.services.bd_seam.creation import PlannedBead, allocated_ids, graph_plan

if TYPE_CHECKING:
    from collections.abc import Iterator

    from beadloom.application.work.tracker import NewTask


def _json_rows(result: BdResult) -> list[dict[str, object]]:
    try:
        rows = json.loads(result.stdout)
    except (ValueError, UnicodeError) as exc:
        raise TrackerError("invalid_tracker_response") from exc
    if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
        raise TrackerError("invalid_tracker_response")
    return rows


_LIST_ARGS = ["list", "--all", "--limit", "0", "--readonly", "--sandbox", "--json"]


def read_assignments(root: Path) -> list[dict[str, object]] | None:
    """Public inspection has no write-capable tracker or hidden page limit."""
    directory = root / ".beads"
    if not directory.is_dir() or directory.is_symlink():
        return None
    try:
        result = run_bd(_LIST_ARGS, cwd=str(root), project_only=True)
        if not result.ok or not coverage_of(tuple(_LIST_ARGS), result.stderr).as_asked:
            return None
        return _json_rows(result)
    except (BdUnavailableError, TrackerError):
        return None


def _id(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", value):
        raise TrackerError("invalid_assignment_id")
    return value


def _checked(result: BdResult) -> BdResult:
    if not result.ok:
        raise TrackerError("tracker_refused")
    return result


def embedded_identity(root: Path, *, tracker_id: str) -> str:
    """Pin the UUID and physical store without opening bd on a frozen checkout."""
    directory = root.resolve(strict=True) / ".beads"
    database = directory / "embeddeddolt"
    metadata = directory / "metadata.json"
    redirect = directory / "redirect"
    try:
        if (
            not tracker_id
            or directory.is_symlink()
            or metadata.is_symlink()
            or redirect.exists()
            or redirect.is_symlink()
            or database.is_symlink()
            or not database.is_dir()
        ):
            raise TrackerError("tracker_unbound")
        config = json.loads(metadata.read_text(encoding="utf-8"))
        if (
            not isinstance(config, dict)
            or config.get("project_id") != tracker_id
            or config.get("dolt_mode") != "embedded"
            or config.get("backend") != "dolt"
        ):
            raise TrackerError("tracker_mismatch")
        name = config.get("dolt_database")
        if not isinstance(name, str) or not name or Path(name).name != name or name == "..":
            raise TrackerError("tracker_mismatch")
        store = database / name
        parts = [tracker_id, str(store)]
        for path in (database, store, store / ".dolt"):
            if path.is_symlink() or not path.is_dir():
                raise TrackerError("tracker_unbound")
            info = path.stat()
            parts.extend((str(info.st_dev), str(info.st_ino)))
        return hashlib.sha256(json.dumps(parts).encode()).hexdigest()
    except (OSError, ValueError) as exc:
        raise TrackerError("tracker_unbound") from exc


class BeadsTracker:
    """Use the local authority selected by the operator. An export is never sufficient."""

    def __init__(self, root: Path, *, tracker_id: str) -> None:
        self.root = root.resolve(strict=True)
        self._id = tracker_id
        self._directory = self.root / ".beads"
        self._database = self._directory / "embeddeddolt"
        self._identity = embedded_identity(self.root, tracker_id=tracker_id)
        with self._bound() as db:
            version = _checked(run_bd(["version"], cwd=str(self.root)))
            if not version.stdout.startswith(f"bd version {BD_MEASURED_VERSION} "):
                raise TrackerError("unverified_tracker_version")
            where = _checked(
                run_bd(
                    ["where", "--readonly", "--sandbox", "--json", "--db", db], cwd=str(self.root)
                )
            )
            source = json.loads(where.stdout)
            if (
                not isinstance(source, dict)
                or source.get("database_path") != db
                or source.get("path") != str(self._directory)
            ):
                raise TrackerError("tracker_mismatch")

    @property
    def identity(self) -> str:
        """Match both the declared project and the live local store across processes."""
        return self._identity

    @contextmanager
    def _bound(self) -> Iterator[str]:
        if embedded_identity(self.root, tracker_id=self._id) != self._identity:
            raise TrackerError("tracker_replaced")
        try:
            yield str(self._database)
            if embedded_identity(self.root, tracker_id=self._id) != self._identity:
                raise TrackerError("tracker_replaced")
        except BdUnavailableError as exc:
            raise TrackerError("tracker_offline") from exc

    def read(self) -> list[dict[str, object]]:
        with self._bound() as db:
            reply = _checked(
                run_bd(
                    [
                        "list",
                        "--all",
                        "--limit",
                        "0",
                        "--readonly",
                        "--json",
                        "--sandbox",
                        "--db",
                        db,
                    ],
                    cwd=str(self.root),
                )
            )
        if not coverage_of(("list", "--all", "--limit", "0", "--json"), reply.stderr).as_asked:
            raise TrackerError("incomplete_tracker")
        return _json_rows(reply)

    def ready(self) -> set[str]:
        with self._bound() as db:
            reply = _checked(
                run_bd(
                    ["ready", "--limit", "0", "--readonly", "--json", "--sandbox", "--db", db],
                    cwd=str(self.root),
                )
            )
        ids = ready_ids(reply.stdout)
        if (
            ids is None
            or not coverage_of(("ready", "--limit", "0", "--json"), reply.stderr).as_asked
        ):
            raise TrackerError("incomplete_tracker")
        return set(ids)

    def allocate(self, nodes: tuple[NewTask, ...]) -> dict[str, str]:
        plan = graph_plan(
            tuple(
                PlannedBead(
                    key=n.key,
                    title=n.title,
                    bead_type=n.kind,
                    parent_id=n.parent,
                    depends_on=n.depends_on,
                    metadata=n.metadata,
                    description=n.description,
                )
                for n in nodes
            )
        )
        with tempfile.TemporaryDirectory(prefix="beadloom-graph-") as directory:
            path = Path(directory) / "plan.json"
            if path.resolve().is_relative_to(self.root):
                raise TrackerError("unsafe_plan_directory")
            path.write_text(json.dumps(plan), encoding="utf-8")
            with self._bound() as db:
                result = _checked(
                    run_bd(
                        ["create", "--graph", str(path), "--json", "--sandbox", "--db", db],
                        cwd=str(self.root),
                    )
                )
        ids = allocated_ids(result.stdout)
        if ids is None or len(set(ids.values())) != len(nodes):
            raise TrackerError("incomplete_allocation")
        return ids

    def link(self, task: str, blocker: str) -> None:
        with self._bound() as db:
            _checked(
                run_bd(
                    ["dep", "add", _id(task), _id(blocker), "--json", "--sandbox", "--db", db],
                    cwd=str(self.root),
                )
            )

            # Repair of an interrupted graph allocation is the only path using
            # raw IDs. Confirm the direct edge in the same bound database.
            tree = _checked(
                run_bd(
                    [
                        "dep",
                        "tree",
                        task,
                        "--max-depth",
                        "2",
                        "--readonly",
                        "--json",
                        "--sandbox",
                        "--db",
                        db,
                    ],
                    cwd=str(self.root),
                )
            )
            if not any(
                row.get("depth") == 1 and row.get("parent_id") == task and row.get("id") == blocker
                for row in _json_rows(tree)
            ):
                raise TrackerError("dependency_unverified")

    def assign(self, task: str, owner: str, marker: str, *, claim: bool) -> None:
        if not owner.strip() or owner.startswith("-") or not owner.isprintable():
            raise TrackerError("invalid_owner")
        with self._bound() as db:
            effect = "beadloom_effect=" + marker
            if claim:
                _checked(
                    run_bd(
                        [
                            "update",
                            _id(task),
                            "--claim",
                            "--status",
                            "in_progress",
                            "--actor",
                            owner,
                            "--set-metadata",
                            effect,
                            "--json",
                            "--sandbox",
                            "--db",
                            db,
                        ],
                        cwd=str(self.root),
                    )
                )
            else:
                _checked(
                    run_bd(
                        [
                            "update",
                            _id(task),
                            "--assignee",
                            owner,
                            "--set-metadata",
                            effect,
                            "--json",
                            "--sandbox",
                            "--db",
                            db,
                        ],
                        cwd=str(self.root),
                    )
                )

    def transition(self, task: str, marker: str, *, closed: bool) -> None:
        """Atomically change state and effect marker. Reopening must clear the old owner."""
        with self._bound() as db:
            _checked(
                run_bd(
                    [
                        "update",
                        _id(task),
                        "--status",
                        "closed" if closed else "open",
                        *([] if closed else ["--assignee", ""]),
                        "--set-metadata",
                        "beadloom_effect=" + marker,
                        "--json",
                        "--sandbox",
                        "--db",
                        db,
                    ],
                    cwd=str(self.root),
                )
            )

    def comments(self, task: str) -> tuple[str, ...]:
        with self._bound() as db:
            result = _checked(
                run_bd(
                    ["comments", _id(task), "--readonly", "--json", "--sandbox", "--db", db],
                    cwd=str(self.root),
                )
            )
        texts = []
        for entry in _json_rows(result):
            body = entry.get("text")
            if not isinstance(body, str) or entry.get("issue_id") != task:
                raise TrackerError("invalid_comment")
            texts.append(body)
        return tuple(texts)

    def comment(self, task: str, text: str) -> None:
        if len(text.encode()) > MAX_COMMENT_BYTES:
            raise TrackerError("oversized_comment")
        with self._bound() as db:
            _checked(
                run_bd(
                    ["comments", "add", _id(task), text, "--json", "--sandbox", "--db", db],
                    cwd=str(self.root),
                )
            )
