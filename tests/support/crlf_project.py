"""A committed project whose code and document are written with CRLF line endings.

BDL-083 S4, BDL-UX #370 (``beadloom-tvap``). One node owns one document and two modules: an
annotated one, whose pair's code baseline the index takes from ``code_symbols``, and one with
no annotation, whose baseline it takes from ``file_index``. The document's baseline comes from
``docs``. So the three stores the index hashes a file into are all reached by one project, and
each file is written with CRLF bytes, the way a checkout with ``core.autocrlf`` writes them.

The repository is committed with ``core.autocrlf`` off unless the caller asks for a checkout
that converts: then the commit holds LF and the working tree is checked out again with
``core.autocrlf=true``, which writes CRLF, as a Windows checkout does.
"""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import yaml

if TYPE_CHECKING:
    from pathlib import Path

REF_ID = "widgets"
#: The document as the index spells it (relative to ``docs/``), and as git spells it.
DOC_PATH = "widgets.md"
DOC_FILE = f"docs/{DOC_PATH}"
#: The annotated module, and the module whose node is reached through ``source`` alone.
ANNOTATED = "src/widgets/alpha.py"
UNANNOTATED = "src/widgets/beta.py"
FILES = (DOC_FILE, ANNOTATED, UNANNOTATED)

_TEXTS = {
    DOC_FILE: f"# {REF_ID}\n\n## Modules\n\n- `alpha.py`\n- `beta.py`\n",
    ANNOTATED: f"# beadloom:domain={REF_ID}\ndef alpha():\n    return 1\n",
    UNANNOTATED: "def beta():\n    return 2\n",
}


def git(root: Path, *args: str) -> str:
    result = subprocess.run(  # noqa: S603 - fixed git arguments written by the calling test
        ["git", *args],  # noqa: S607 - the git on PATH
        cwd=root,
        check=True,
        capture_output=True,
        encoding="utf-8",
    )
    return result.stdout


def to_lf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def to_crlf(data: bytes) -> bytes:
    return to_lf(data).replace(b"\n", b"\r\n")


def build(root: Path, *, converting_checkout: bool = False) -> Path:
    """Write and commit the project; every file in the working tree ends its lines with CRLF.

    *converting_checkout* commits LF and checks the files out again under
    ``core.autocrlf=true``; otherwise the CRLF bytes are what git stores.
    """
    graph = {
        "nodes": [
            {
                "ref_id": REF_ID,
                "kind": "domain",
                "summary": REF_ID,
                "source": "src/widgets/",
                "docs": [DOC_FILE],
            }
        ]
    }
    (root / ".beadloom" / "_graph").mkdir(parents=True)
    (root / ".beadloom" / "_graph" / "graph.yml").write_text(yaml.dump(graph), encoding="utf-8")
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n", encoding="utf-8")
    for rel, text in _TEXTS.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        lf = text.encode("utf-8")
        path.write_bytes(lf if converting_checkout else to_crlf(lf))
    git(root, "init", "-q", "-b", "main")
    git(root, "config", "user.email", "test@example.invalid")
    git(root, "config", "user.name", "Test")
    git(root, "config", "core.autocrlf", "false")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "baseline")
    if converting_checkout:
        git(root, "config", "core.autocrlf", "true")
        for rel in FILES:
            (root / rel).unlink()
        git(root, "checkout", "HEAD", "--", *FILES)
    for rel in FILES:
        data = (root / rel).read_bytes()
        assert data == to_crlf(data), f"{rel} is not written with CRLF line endings"
    assert git(root, "status", "--porcelain") == "", "the checkout is not clean"
    return root
