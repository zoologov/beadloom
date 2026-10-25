"""A project with one ok pair and two reference documents, one of them drifted.

BDL-083 S4, BDL-UX #425, ``beadloom-rrx9``. ``sync-check --report`` read the pair rows and not
the reference rows, so over a project whose reference document's watched surface had moved it
closed ``All documentation is up to date.`` beside the drift row the plain ``sync-check``
printed. Whether the report carries those rows is a fact about the real pipeline, so the drift
is produced the way an adopter produces it: declare a watch, rebuild the index, change the
watched surface, rebuild again.

A reference document declares the surface it watches with a line of its own,
``<!-- beadloom:watches=<surface> -->``. :data:`DRIFTED` watches ``graph`` and drifts when a
node is added; :data:`CLEAN` watches ``cli``, the command surface of beadloom itself, which no
step here moves. The pair is the ``ok`` node of :mod:`tests.support.every_verdict_project`, so
the pair rows alone would make the report say 'up to date'.

BDL-UX #445, ``beadloom-f4ij``: with *declared_reference*, :data:`DECLARED` — the document the
graph declares for that ``ok`` node — watches ``graph`` as well, so one reference document is
also a document of a ref and drifts with :data:`DRIFTED`.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import yaml

from beadloom.application.reindex import incremental_reindex, reindex
from tests.support import every_verdict_project

if TYPE_CHECKING:
    from pathlib import Path

#: The reference document whose watched surface the build moves, as the index spells it.
DRIFTED = "docs/overview.md"

#: The reference document whose watched surface nothing moves.
CLEAN = "docs/commands.md"

#: The document the graph declares for the ``ok`` node, as the index spells a reference row.
DECLARED = f"docs/{every_verdict_project.doc_path(every_verdict_project.OK)}"

#: The surface each reference document watches.
WATCHES = {DRIFTED: "graph", CLEAN: "cli", DECLARED: "graph"}

#: The node the build adds to the graph, which moves the ``graph`` surface.
ADDED_NODE = "added"


def _write_reference(root: Path, doc_path: str) -> None:
    title = doc_path.removeprefix("docs/").removesuffix(".md")
    (root / doc_path).write_text(
        f"<!-- beadloom:watches={WATCHES[doc_path]} -->\n# {title}\n\nAn overview.\n",
        encoding="utf-8",
    )


def _add_node(root: Path) -> None:
    graph = root / ".beadloom" / "_graph" / "graph.yml"
    data = yaml.safe_load(graph.read_text(encoding="utf-8"))
    data["nodes"].append({"ref_id": ADDED_NODE, "kind": "domain", "summary": ADDED_NODE})
    graph.write_text(yaml.dump(data), encoding="utf-8")


def _watch_declared(root: Path) -> None:
    path = root / DECLARED
    marker = f"<!-- beadloom:watches={WATCHES[DECLARED]} -->\n"
    path.write_text(marker + path.read_text(encoding="utf-8"), encoding="utf-8")


def build(root: Path, *, drifted: bool = True, declared_reference: bool = False) -> Path:
    """The project, indexed: the ``ok`` pair and the reference documents.

    With *drifted*, both reference documents are written and the graph then gains a node, so
    :data:`DRIFTED` reads ``surface_drift`` and :data:`CLEAN` reads ``ok``. Without it, only
    :data:`CLEAN` is written and nothing moves, so every reference row reads ``ok``. With
    *declared_reference*, :data:`DECLARED` carries a ``watches=graph`` line before the first
    index, so it is a reference document too and drifts whenever :data:`DRIFTED` does; its pair
    stays ``ok``, because the index records the edit before any verdict reads it.
    """
    every_verdict_project.build(root, ["ok"])
    references = (DRIFTED, CLEAN) if drifted else (CLEAN,)
    for doc_path in references:
        _write_reference(root, doc_path)
    if declared_reference:
        _watch_declared(root)
    reindex(root)
    if drifted:
        _add_node(root)
        incremental_reindex(root)
    return root
