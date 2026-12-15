"""The monorepo fixture with a file that is the ``source:`` of its own node, inside a directory.

BDL-083 S4, BDL-UX #347, ``beadloom-su66``. The adopter's layout: a node ``http-auth`` whose
``source:`` is ``routes/auth.py``, inside the directory ``routes/`` that is the ``source:`` of
``http-routes``. On the fixture the file is ``file_history/auth.py``, inside
``file-history``'s source; the node it is the source of is ``fh-auth``, ``part_of`` the
backend service and not of ``file-history``, with a document of its own. The state is the one
S3b measured the entry on (``s3/S3b.md``), committed, not indexed: there the file also carried
``# beadloom:component=fh-auth``, and the file is the source of its node with it or without it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests.support.committed_project import git
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The node whose ``source:`` is the file, and the node whose source directory holds it.
OWNER = "fh-auth"
DIRECTORY = "file-history"
#: The file, and its name as an ``untracked_files`` row's details spell it.
FILE = "backend/src/file_history/auth.py"
FILE_NAME = "auth.py"
#: The owner's document, as ``sync_state`` names it (relative to the docs directory).
OWNER_DOC = "backend/fh-auth.md"

_NODE = f"""  - ref_id: {OWNER}
    kind: component
    summary: "The upload check: whether a recorded upload may be read"
    source: {FILE}
    docs:
      - docs/{OWNER_DOC}
edges:
  - src: {OWNER}
    dst: backend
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

- `auth` — the check.

## Specification

- `may_read`: whether an upload may be read.
"""


def file_with_its_own_node_checkout(workdir: Path, *, annotated: bool = True) -> Path:
    """The monorepo fixture under *workdir* with ``auth.py`` the source of ``fh-auth``.

    *annotated* writes ``# beadloom:component=fh-auth`` at the top of the file, as S3b did;
    without it the node's ``source:`` is the file's only owner.
    """
    root = shipped_monorepo_checkout(workdir)
    graph = root / ".beadloom" / "_graph" / "backend.yml"
    graph.write_text(graph.read_text(encoding="utf-8").replace("edges:\n", _NODE, 1), "utf-8")
    header = f"# beadloom:component={OWNER}\n" if annotated else ""
    (root / FILE).write_text(header + _SOURCE, encoding="utf-8")
    (root / "docs" / OWNER_DOC).write_text(_DOCUMENT, encoding="utf-8")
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
        "a file with its own node inside another node's directory",
    )
    return root
