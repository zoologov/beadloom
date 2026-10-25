"""The two plans BDL-UX #453 was measured on, rebuilt as a graph and a tracker double.

Measured by the coordinator on 2026-10-25. At ``2f99ca11``, with ``beadloom-m0eg`` in
progress, ``beadloom waves beadloom-3x0f beadloom-tek4`` printed ``2 against 1 running
bead(s)`` and ``Wave 1: beadloom-3x0f``. At ``f89629e9``, with ``m0eg`` closed,
``beadloom waves beadloom-m0eg beadloom-3x0f`` serialised the same pair as
``beadloom-3x0f | beadloom-m0eg — shared_node: axes-section``.

The graph is the part of this project's own graph those verdicts were read from:
``axes-section`` is ``part_of`` ``doc-sync``, so two beads that both declare
``doc-sync`` share it, and the plan names the smallest shared ref. The declarations
are the three beads' own ``refs:`` lines, cut to the refs this graph holds.

The tracker double answers the three call forms ``beadloom waves`` makes, in bd's
own spelling: ``bd list`` writes a row's dependencies as ``type`` and
``depends_on_id`` and carries ``status``, ``bd ready`` leaves out a bead in progress,
and ``bd show`` returns the words a bead declares its scope in. It replaces
``beadloom.services.bd_seam.run_bd``, which is the seam every ``bd`` call goes through.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from beadloom.infrastructure.db import create_schema, open_db
from beadloom.services.bd_seam import BdResult

if TYPE_CHECKING:
    from pathlib import Path

#: The work item the three beads sit under.
WORK_ITEM = "beadloom-ba9w"

#: bd's own words for the statuses this comparison reads.
OPEN = "open"
IN_PROGRESS = "in_progress"

#: ``(ref_id, kind, part_of)`` — the nodes the measured verdicts were read from.
NODES: tuple[tuple[str, str, str], ...] = (
    ("cli", "service", ""),
    ("doc-sync", "domain", ""),
    ("axes-section", "component", "doc-sync"),
    ("sync-check", "feature", ""),
)

#: Each bead's declaration, as its tracker record states it.
DECLARATIONS: dict[str, str] = {
    "beadloom-m0eg": "refs: cli, doc-sync, sync-check",
    "beadloom-3x0f": "refs: doc-sync, sync-check",
    "beadloom-tek4": "refs: cli, sync-check",
}


def a_measured_project(root: Path) -> Path:
    """An indexed project under *root* holding :data:`NODES`; the project root."""
    project = root / "proj"
    (project / ".beadloom").mkdir(parents=True)
    conn = open_db(project / ".beadloom" / "beadloom.db")
    create_schema(conn)
    for ref, kind, _container in NODES:
        conn.execute(
            "INSERT INTO nodes (ref_id, kind, summary, source) VALUES (?, ?, ?, ?)",
            (ref, kind, ref, f"src/{ref}/"),
        )
    for ref, _kind, container in NODES:
        if container:
            conn.execute(
                "INSERT INTO edges (src_ref_id, dst_ref_id, kind) VALUES (?, ?, ?)",
                (ref, container, "part_of"),
            )
    conn.commit()
    conn.close()
    return project


class MeasuredTracker:
    """The three beads under :data:`WORK_ITEM`, open unless set in progress."""

    def __init__(self) -> None:
        self.statuses: dict[str, str] = {
            WORK_ITEM: OPEN,
            **dict.fromkeys(DECLARATIONS, OPEN),
        }

    def __call__(self, args: list[str], *, cwd: str | None = None) -> BdResult:
        if args[0] == "list":
            return _answer(self._rows())
        if args[0] == "ready":
            ready = sorted(bead for bead, status in self.statuses.items() if status == OPEN)
            return _answer([{"id": bead} for bead in ready])
        return self._show(args[1])

    def _rows(self) -> list[dict[str, Any]]:
        return [
            {
                "id": bead,
                "status": status,
                "parent": None if bead == WORK_ITEM else WORK_ITEM,
                "dependencies": (
                    []
                    if bead == WORK_ITEM
                    else [
                        {
                            "issue_id": bead,
                            "depends_on_id": WORK_ITEM,
                            "type": "parent-child",
                        }
                    ]
                ),
            }
            for bead, status in sorted(self.statuses.items())
        ]

    def _show(self, bead: str) -> BdResult:
        if bead not in self.statuses:
            return BdResult(returncode=1, stdout="", stderr=f"no issue found: {bead}")
        record = {
            "id": bead,
            "title": f"[{bead}] work",
            "status": self.statuses[bead],
            "description": f"do the work.\n{DECLARATIONS.get(bead, '')}",
            "dependencies": [],
        }
        return _answer([record])


def _answer(payload: object) -> BdResult:
    """A successful bd answer carrying *payload* as its JSON."""
    return BdResult(returncode=0, stdout=json.dumps(payload), stderr="")
