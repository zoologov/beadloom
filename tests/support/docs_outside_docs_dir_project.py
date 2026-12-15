"""A project whose node `added` declares documents in the spellings a `docs:` entry can take.

BDL-083 S4, BDL-UX #449, ``beadloom-3x0f``. The coordinator measured, at ``e0ded298``, a node
given ``docs: [../NOTES.md, README.md]`` with both files at the project root: ``sync-check``
printed a ``missing`` row for ``docs/README.md`` and nothing for ``../NOTES.md``, and
``doctor`` said ``Node 'added' has no doc linked.`` of a node that declares two. The owner's
ruling: a declared document lives inside ``docs_dir``, and an entry that resolves outside it is
refused by name.

:func:`build` writes the project and nothing else: one documented node, ``steady``, so the
graph has a document that is judged, and ``added`` with the entries the caller names. Every
file named in *files* is written with one line of text, so an entry is never refused or
missed merely because its file is absent.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import yaml

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

#: The node whose `docs:` entries the scenarios vary.
NODE = "added"

#: The documented node beside it, whose one document is inside the docs directory.
STEADY = "steady"

#: The coordinator's two spellings: one outside the docs directory, one docs-relative.
OUTSIDE = "../NOTES.md"
DOCS_RELATIVE = "README.md"


def build(root: Path, entries: Iterable[str], files: Iterable[str] = ()) -> Path:
    """Write the project under *root*: `added` declares *entries*, and *files* exist."""
    graph = root / ".beadloom" / "_graph"
    graph.mkdir(parents=True)
    nodes = [
        {
            "ref_id": STEADY,
            "kind": "domain",
            "summary": STEADY,
            "source": f"src/{STEADY}/",
            "docs": [f"{STEADY}.md"],
        },
        {"ref_id": NODE, "kind": "domain", "summary": NODE, "docs": list(entries)},
    ]
    (graph / "graph.yml").write_text(yaml.safe_dump({"nodes": nodes}), encoding="utf-8")
    (root / "docs").mkdir()
    (root / "docs" / f"{STEADY}.md").write_text(
        f"# {STEADY}\n\nThe steady node.\n", encoding="utf-8"
    )
    (root / "src" / STEADY).mkdir(parents=True)
    (root / "src" / STEADY / f"{STEADY}.py").write_text(
        "def steady() -> int:\n    return 1\n", encoding="utf-8"
    )
    for path in files:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(f"{path}\n", encoding="utf-8")
    return root
