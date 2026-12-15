"""The monorepo fixture with a module annotated to a node whose source does not hold it.

BDL-083 S4, BDL-UX #342, ``beadloom-kela``. The adopter's layout: ``# beadloom:component=``
on a module inside another node's ``source:`` directory, the annotated node's own source a
single file elsewhere. On the fixture the module is ``file_history/entries.py``, inside
``file-history``'s source; the node it is annotated to is ``fh-auth``, sourced at
``backend/src/fh_auth.py`` with a document of its own. ``application/digest/sections.py``
imports ``file_history.entries``, so the import edge to the module has an owner to land on.
The state is the one S3b measured the entry on (``s3/S3b.md``), committed, not indexed.

``beadloom-swov`` adds one variant: ``fh-auth`` declared ``part_of`` ``file-history``, the
layout of this repository's docs-audit helpers inside doc-sync's source, where the
annotation names a part of the node whose directory holds the module.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests.support.committed_project import git
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The node the annotation names, and the node whose source directory holds the module.
ANNOTATED = "fh-auth"
DIRECTORY = "file-history"
#: The module the annotation is written on, and the feature that imports it.
MODULE = "backend/src/file_history/entries.py"
IMPORTER = "application-digest"
#: The node ``fh-auth`` is ``part_of`` on the S3b layout: a sibling of the directory's node.
SIBLING_CONTAINER = "backend"
#: The two documents, as ``sync_state`` names them (relative to the docs directory).
ANNOTATED_DOC = "backend/fh-auth.md"
DIRECTORY_DOC = "backend/file-history.md"

_NODE = """  - ref_id: fh-auth
    kind: component
    summary: "The upload check: whether a recorded upload may be read"
    source: backend/src/fh_auth.py
    docs:
      - docs/backend/fh-auth.md
edges:
  - src: fh-auth
    dst: {container}
    kind: part_of
"""

_SOURCE = '''"""The upload check: whether a recorded upload may be read."""


def may_read(name: str) -> bool:
    """Whether the upload called *name* may be read."""
    return bool(name)
'''

_DOCUMENT = """# Upload check

Whether a recorded upload may be read.

## Modules

- `fh_auth` — the check; `entries` — the entry it reads.

## Specification

- `may_read`: whether an upload may be read; `Entry`: the upload it is asked about.
"""

#: The backend's document names the new module directly in its source, as it names the rest.
_README_LINE = "\nThe upload check is `fh_auth`, beside the packages.\n"


def annotated_module_checkout(workdir: Path, *, part_of: str = SIBLING_CONTAINER) -> Path:
    """The monorepo fixture under *workdir* with ``entries.py`` annotated to ``fh-auth``.

    *part_of* is the node ``fh-auth`` is declared a part of: ``backend`` by default, the
    S3b layout, or :data:`DIRECTORY`, which makes the annotation name a part of the node
    whose source holds the module.
    """
    root = shipped_monorepo_checkout(workdir)
    graph = root / ".beadloom" / "_graph" / "backend.yml"
    node = _NODE.format(container=part_of)
    graph.write_text(graph.read_text(encoding="utf-8").replace("edges:\n", node, 1), "utf-8")
    (root / "backend" / "src" / "fh_auth.py").write_text(_SOURCE, encoding="utf-8")
    (root / "docs" / ANNOTATED_DOC).write_text(_DOCUMENT, encoding="utf-8")
    readme = root / "docs" / "backend" / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + _README_LINE, encoding="utf-8")
    module = root / MODULE
    module.write_text(
        f"# beadloom:component={ANNOTATED}\n" + module.read_text(encoding="utf-8"), "utf-8"
    )
    _commit_again(root)
    return root


def _commit_again(root: Path) -> None:
    """Commit the edits on top of the fixture's own commit."""
    git(root, "add", "-A")
    git(
        root,
        "-c",
        "user.name=Test Committer",
        "-c",
        "user.email=committer@example.invalid",
        "commit",
        "-q",
        "-m",
        "a module annotated to another node",
    )
