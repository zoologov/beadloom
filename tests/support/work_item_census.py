"""The tracker BDL-UX #458 was measured on, rebuilt as a double over the ``bd`` seam.

Measured by the coordinator on 2026-10-26 at ``cd553f2a`` and re-measured by
``beadloom-btyv`` at ``01270602`` on bd 1.0.4. ``beadloom-ba9w`` holds its beads by
``parent-child`` dependency edges, and ``bd list --all --json`` writes the same fact a
second time as the row's ``parent`` field: 1238 rows carry an edge, 1238 carry the
field, and the two never disagree. No row carries a ``parent_id`` key; that is the
spelling ``bd create --graph`` READS, not one bd writes back.

Two plans were false over that tracker, and this double reproduces both.

* ``beadloom waves gy2n flt2`` — two siblings typed by the short id bd itself resolves —
  printed ``no work item in this census contains every bead the plan was asked about``.
  ``bd show gy2n`` answers with ``beadloom-gy2n``; the plan kept ``gy2n``, and no census
  population holds that string.
* ``beadloom waves beadloom-btyv`` printed ``every ready bead under beadloom-d5i5 is in
  this plan``. ``beadloom-d5i5`` is a review bead with no child: its only population is
  the beads it blocks on, and it was taken as the narrowest work item.

The double answers the three call forms ``beadloom waves`` makes, in bd's own spelling:
``bd list`` rows carry ``parent``, ``status`` and the dependencies as ``type`` and
``depends_on_id``; ``bd ready`` lists the open beads no open bead blocks; ``bd show``
resolves an id the way bd does — the exact id, or the one id whose part after the
prefix begins with what was typed (measured on a bd 1.0.4 rig: ``u3y`` and ``u3`` both
answered ``rig-u3y``) — and answers with the tracker's own id.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from beadloom.services.bd_seam import BdResult

#: The epic every bead of this tracker sits under.
WORK_ITEM = "beadloom-ba9w"

#: bd's own words for the statuses the derivation reads.
OPEN = "open"
IN_PROGRESS = "in_progress"
CLOSED = "closed"

#: bd's word for a containment edge, and for an ordering one.
PARENT_CHILD = "parent-child"
BLOCKS = "blocks"


@dataclass(frozen=True)
class CensusBead:
    """One bead as the measured tracker held it."""

    status: str
    refs: str = ""
    parent: str = WORK_ITEM
    blocked_by: tuple[str, ...] = ()


#: The beads of the measured plans, cut to the refs the fixture graph holds.
#: ``beadloom-d5i5`` and ``beadloom-7bi4`` are the review and coordinator beads: each
#: blocks on the work before it and holds no child.
BEADS: dict[str, CensusBead] = {
    WORK_ITEM: CensusBead(status=OPEN, parent=""),
    "beadloom-gy2n": CensusBead(status=OPEN, refs="sync-check"),
    "beadloom-flt2": CensusBead(status=OPEN, refs="doc-sync"),
    "beadloom-x5jx": CensusBead(status=CLOSED, refs="doc-sync"),
    "beadloom-tek4": CensusBead(status=OPEN, refs="cli, sync-check"),
    "beadloom-btyv": CensusBead(status=IN_PROGRESS, refs="cli"),
    "beadloom-d5i5": CensusBead(status=IN_PROGRESS, blocked_by=("beadloom-btyv", "beadloom-tek4")),
    "beadloom-7bi4": CensusBead(status=OPEN, blocked_by=("beadloom-d5i5",)),
}


@dataclass
class EdgeTracker:
    """A tracker whose hierarchy is the parent-child edge, answering as bd 1.0.4 does."""

    beads: dict[str, CensusBead] = field(default_factory=lambda: dict(BEADS))
    shown: list[str] = field(default_factory=list)

    def __call__(self, args: list[str], *, cwd: str | None = None) -> BdResult:
        if args[0] == "list":
            return _answer(self._rows())
        if args[0] == "ready":
            return _answer([{"id": bead} for bead in self._ready()])
        self.shown.append(args[1])
        return self._show(args[1])

    def resolve(self, typed: str) -> str | None:
        """The one id bd answers *typed* with, or ``None`` when it would refuse."""
        if typed in self.beads:
            return typed
        matches = [bead for bead in self.beads if bead.split("-", 1)[-1].startswith(typed)]
        return matches[0] if len(matches) == 1 else None

    def _ready(self) -> list[str]:
        return sorted(
            bead
            for bead, record in self.beads.items()
            if record.status == OPEN
            and all(self.beads[other].status == CLOSED for other in record.blocked_by)
        )

    def _rows(self) -> list[dict[str, Any]]:
        return [
            {
                "id": bead,
                "status": record.status,
                "parent": record.parent or None,
                "dependencies": _edges(bead, record),
            }
            for bead, record in sorted(self.beads.items())
        ]

    def _show(self, typed: str) -> BdResult:
        bead = self.resolve(typed)
        if bead is None:
            return BdResult(returncode=1, stdout="", stderr=f'no issue found matching "{typed}"')
        record = self.beads[bead]
        declaration = f"\nrefs: {record.refs}" if record.refs else ""
        shown = {
            "id": bead,
            "title": f"[{bead}] work",
            "status": record.status,
            "parent": record.parent or None,
            "description": f"do the work.{declaration}",
            "dependencies": [
                {
                    "id": other,
                    "dependency_type": BLOCKS,
                    "status": self.beads[other].status,
                }
                for other in record.blocked_by
            ],
        }
        return _answer([shown])


def _edges(bead: str, record: CensusBead) -> list[dict[str, str]]:
    """The row's dependencies in ``bd list``'s spelling, the parent edge first."""
    edges = (
        [{"issue_id": bead, "depends_on_id": record.parent, "type": PARENT_CHILD}]
        if record.parent
        else []
    )
    edges.extend(
        {"issue_id": bead, "depends_on_id": other, "type": BLOCKS} for other in record.blocked_by
    )
    return edges


def _answer(payload: object) -> BdResult:
    """A successful bd answer carrying *payload* as its JSON."""
    return BdResult(returncode=0, stdout=json.dumps(payload), stderr="")
