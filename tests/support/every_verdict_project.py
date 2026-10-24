"""A project in which each verdict ``sync-check`` prints is held by a node of its own.

BDL-083 S4, BDL-UX #394, ``beadloom-9r6o``. ``sync-update <ref> --check`` printed ``[ok]`` for
a pair the check reads ``missing`` or ``unverified``, because it chose its marker from two
words. Whether a surface names the pair's own verdict is a fact about the real pipeline, so
every verdict here is produced the way an adopter produces it — write the files, rebuild the
index, attest a ref, edit or delete a file — and read back through the commands.

The project is deliberately NOT a git repository. A fresh index takes its baseline from the
tree it was built from, and without git there is nothing to corroborate that baseline with,
so a pair nobody attested reads ``unverified (no_baseline)``; every other node is attested
first, so its verdict is about its own files alone.

Every document carries the sections its node kind requires, except the one written to lack
one, so the ``incomplete`` row names that document and no other.

:func:`build` can hold a subset of the verdicts. ``beadloom-xr2i`` (BDL-UX #396) needs a project
whose only verdicts are ``ok`` and ``incomplete``: there a surface that reads no section
requirements has nothing else to report, and its silence is the defect.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import yaml
from click.testing import CliRunner

from beadloom.application.reindex import reindex
from beadloom.services.cli import main

if TYPE_CHECKING:
    from collections.abc import Collection
    from pathlib import Path

#: The node that holds each verdict, keyed by the verdict's status token.
OK = "steady"
STALE = "moved"
MISSING = "gone"
UNVERIFIED = "unsure"
DOC_CHANGED = "edited"
EXEMPT = "excused"
INCOMPLETE = "thin"

REFS: dict[str, str] = {
    "ok": OK,
    "stale": STALE,
    "missing": MISSING,
    "unverified": UNVERIFIED,
    "doc_changed": DOC_CHANGED,
    "exempt": EXEMPT,
    "incomplete": INCOMPLETE,
}

#: The section the incomplete node's document leaves out, which every peer carries.
LOST_SECTION = "Features"


def code_path(ref_id: str) -> str:
    """The node's one code file, relative to the project root."""
    return f"src/{ref_id}/{ref_id}.py"


def doc_path(ref_id: str) -> str:
    """The node's document as the index spells it, relative to ``docs/``.

    The exempt node's document is an ``ACTIVE.md``: the shipped WORKING kind, which is
    exempt from freshness by declaration.
    """
    if ref_id == EXEMPT:
        return f"{ref_id}/ACTIVE.md"
    return f"{ref_id}.md"


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _document(ref_id: str, *, extra: str = "") -> str:
    sections = {
        "Source": f"`{code_path(ref_id)}`",
        "Dependencies": "None.",
        LOST_SECTION: f"- `{ref_id}.py`",
    }
    if ref_id == INCOMPLETE:
        del sections[LOST_SECTION]
    body = "\n\n".join(f"## {name}\n\n{text}" for name, text in sections.items())
    return f"# {ref_id}\n\nThe {ref_id} node, naming `{ref_id}.py`.\n\n{body}\n{extra}"


def _module(ref_id: str, *, body: str = "pass") -> str:
    return f"# beadloom:domain={ref_id}\ndef {ref_id}():\n    {body}\n"


def _attest(root: Path, ref_id: str) -> None:
    result = CliRunner().invoke(
        main, ["sync-update", ref_id, "--yes", "--all-pairs", "--project", str(root)]
    )
    assert result.exit_code == 0, result.output


def build(root: Path, verdicts: Collection[str] = tuple(REFS)) -> Path:
    """The project, indexed, with one node in each of *verdicts* — by default every one
    ``sync-check`` prints.

    A verdict outside :data:`REFS` raises ``KeyError``, so a misspelt verdict cannot build a
    project that silently lacks it.
    """
    refs = [REFS[verdict] for verdict in verdicts]
    root.mkdir(parents=True, exist_ok=True)
    nodes = [
        {
            "ref_id": ref_id,
            "kind": "domain",
            "summary": ref_id,
            "source": f"src/{ref_id}/",
            "docs": [doc_path(ref_id)],
        }
        for ref_id in refs
    ]
    _write(root, ".beadloom/_graph/graph.yml", yaml.dump({"nodes": nodes}))
    for ref_id in refs:
        _write(root, f"docs/{doc_path(ref_id)}", _document(ref_id))
        _write(root, code_path(ref_id), _module(ref_id))
    reindex(root)

    for ref_id in refs:
        if ref_id != UNVERIFIED:
            _attest(root, ref_id)

    if STALE in refs:
        _write(root, code_path(STALE), _module(STALE, body="return 1"))
    if MISSING in refs:
        (root / code_path(MISSING)).unlink()
    if DOC_CHANGED in refs:
        _write(
            root,
            f"docs/{doc_path(DOC_CHANGED)}",
            _document(DOC_CHANGED, extra="\nThe edited node also counts.\n"),
        )
    return root
