"""The two sync-check fixtures committed to git, with one document staged or nothing staged.

BDL-083 S4, BDL-UX #420, ``beadloom-tnyn``. A narrowed ``sync-check`` that matched no pair
printed ``No sync pairs found`` over :mod:`tests.support.every_verdict_project`, which declares
no reference document, and a counted lead over :mod:`tests.support.reference_document_project`,
which declares two; so the same flag answered in two shapes by a property of the project.
Holding the empty case in one shape means running the same flags over both projects, and
``--staged`` asks git what a commit stages, so each is made a repository first.

The index is left out of the commit, as an adopter's ``.gitignore`` leaves it out, so a run
that rewrites it stages nothing. With *staged*, the stale node's document is left out of the
commit and then staged, which gives ``--staged`` one pair to narrow to; without it nothing is
staged and ``--staged`` narrows to no pair.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests.support import every_verdict_project, reference_document_project
from tests.support.committed_project import git

if TYPE_CHECKING:
    from pathlib import Path

#: A committer identity for the one commit, so the build does not depend on the machine's.
_IDENTITY = ("-c", "user.name=Test Committer", "-c", "user.email=committer@example.invalid")

#: The stale node's document as git spells it, the one a *staged* build stages.
STAGED_DOCUMENT = f"docs/{every_verdict_project.doc_path(every_verdict_project.STALE)}"


def _commit(root: Path, *, leave_out: str | None) -> None:
    git(root, "init", "-q", "-b", "main")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    paths = [".gitignore", ".beadloom/_graph", "src", "docs"]
    if leave_out is not None:
        paths.append(f":!{leave_out}")
    git(root, "add", "--", *paths)
    git(root, *_IDENTITY, "commit", "-q", "-m", "the project")
    if leave_out is not None:
        git(root, "add", "--", leave_out)


def every_verdict(root: Path, *, staged: bool) -> Path:
    """The every-verdict project, committed; with *staged*, the stale node's document staged."""
    every_verdict_project.build(root)
    _commit(root, leave_out=STAGED_DOCUMENT if staged else None)
    return root


def with_reference_documents(root: Path) -> Path:
    """The reference-document project, one reference drifted, committed with nothing staged."""
    reference_document_project.build(root)
    _commit(root, leave_out=None)
    return root
