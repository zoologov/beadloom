"""The monorepo fixture with one document paired with two code files, both stale by symbols.

BDL-083 S4, BDL-UX #372, ``beadloom-e8ds``. The state two beads met on this repository's own
tree on 2026-10-21: a document paired with several code files of one node, the document edited
since the baseline and the index rebuilt, so the content hashes are the tree's own and the
pairs read ``stale (symbols_changed)`` because the symbols of their files moved. On the fixture
the node is ``digest``: its two modules are annotated to it so they carry symbols, the commit
and a first index record the baseline, then both modules rename a symbol, the document gains a
line and an incremental reindex runs. Both pairs of ``backend/digest.md`` then read stale.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from click.testing import CliRunner

from beadloom.services.cli import main
from tests.support.committed_project import git
from tests.support.shipped_monorepo import shipped_monorepo_checkout

if TYPE_CHECKING:
    from pathlib import Path

#: The node, its document as ``sync_state`` names it, and its two code files: the one the
#: narrowed attestation names and the one nobody read.
REF = "digest"
DOC = "backend/digest.md"
READ = "backend/src/digest/sections.py"
UNREAD = "backend/src/digest/__init__.py"

_ANNOTATION = f"# beadloom:domain={REF}\n"

_PACKAGE = '''"""The digest: the sections a day's metrics are reported in."""


def title() -> str:
    """The digest's title."""
    return "digest"
'''


def two_stale_symbol_pairs_checkout(workdir: Path) -> Path:
    """The monorepo fixture under *workdir*, indexed, with both pairs of ``digest`` stale."""
    root = shipped_monorepo_checkout(workdir)
    (root / UNREAD).write_text(_ANNOTATION + _PACKAGE, encoding="utf-8")
    _prepend(root / READ, _ANNOTATION)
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
        "the digest's modules annotated to it",
    )
    _cli(root, "reindex")
    _cli(root, "sync-check")
    _replace(root / UNREAD, "def title()", "def heading()")
    _replace(root / READ, "class Section:", "class DigestSection:")
    doc = root / "docs" / DOC
    doc.write_text(
        doc.read_text(encoding="utf-8") + "\nThe digest also has a heading.\n", encoding="utf-8"
    )
    _cli(root, "reindex")
    return root


def _cli(root: Path, *args: str) -> None:
    """Run one command on *root*; a ``sync-check`` that finds stale pairs exits 2 here."""
    result = CliRunner().invoke(main, [*args, "--project", str(root)])
    assert result.exit_code in (0, 2), result.output


def _prepend(path: Path, text: str) -> None:
    path.write_text(text + path.read_text(encoding="utf-8"), encoding="utf-8")


def _replace(path: Path, old: str, new: str) -> None:
    content = path.read_text(encoding="utf-8")
    assert old in content, f"{old!r} not in {path}"
    path.write_text(content.replace(old, new, 1), encoding="utf-8")
