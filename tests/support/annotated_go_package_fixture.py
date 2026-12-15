"""A Go project of three packages, one of whose files can be annotated to another node.

BDL-083 S4, BDL-UX #383, ``beadloom-4epc``. The reviewer's probe of the third
``beadloom-law7`` run: the nodes ``berths``, ``ledger`` and ``anchor`` are sourced at the
packages of those names under ``internal/``; ``berths.go`` and ``ledger.go`` import each
other's package, and ``anchor`` imports nothing. Annotated ``// beadloom:domain=anchor``,
``berths.go`` belongs to ``anchor`` (``FileOwnership.owner_of``), so the file's own import
starts from ``anchor`` and the import of its package lands on ``anchor``. Before the fix the
second edge landed on ``berths``: one file, two owners.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

#: The node the annotation names, and the node whose source directory holds the file.
ANNOTATED = "anchor"
DIRECTORY = "berths"
#: The other package's node, importing the annotated file's package and imported by it.
NEIGHBOUR = "ledger"
#: The annotated file, the first and only Go file of its package, and its import path.
FILE = "internal/berths/berths.go"
PACKAGE_IMPORT = "example.org/quay/internal/berths"
#: The file that imports the annotated file's package.
IMPORTER_FILE = "internal/ledger/ledger.go"

_ANNOTATION = f"// beadloom:domain={ANNOTATED}\n"
_GRAPH = (
    "nodes:\n"
    '  - ref_id: quay\n    kind: service\n    summary: The project.\n    source: ""\n'
    "  - ref_id: berths\n    kind: domain\n    summary: Berths.\n    source: internal/berths/\n"
    "  - ref_id: ledger\n    kind: domain\n    summary: Ledger.\n    source: internal/ledger/\n"
    "  - ref_id: anchor\n    kind: domain\n    summary: Anchor.\n    source: internal/anchor/\n"
    "edges:\n"
    "  - {src: berths, dst: quay, kind: part_of}\n"
    "  - {src: ledger, dst: quay, kind: part_of}\n"
    "  - {src: anchor, dst: quay, kind: part_of}\n"
)
_CONFIG = "scan_paths:\n- internal\nlanguages:\n- .go\n"
_BERTHS = (
    'package berths\n\nimport "example.org/quay/internal/ledger"\n\n'
    "func Moor() { ledger.Post() }\n"
)
_FILES: dict[str, str] = {
    "go.mod": "module example.org/quay\n",
    "internal/anchor/anchor.go": "package anchor\n\nfunc Drop() {}\n",
    FILE: _BERTHS,
    IMPORTER_FILE: (
        f'package ledger\n\nimport "{PACKAGE_IMPORT}"\n\nfunc Post() {{ berths.Moor() }}\n'
    ),
}


def go_package_checkout(workdir: Path, *, annotated: bool) -> Path:
    """Write the project under *workdir* and return its root; not indexed.

    *annotated* writes the annotation on ``berths.go``; without it the directory decides.
    """
    root = workdir / "quay"
    graph = root / ".beadloom" / "_graph"
    graph.mkdir(parents=True)
    (graph / "graph.yml").write_text(_GRAPH, encoding="utf-8")
    (root / ".beadloom" / "config.yml").write_text(_CONFIG, encoding="utf-8")
    for rel_path, text in _FILES.items():
        path = root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    if annotated:
        annotate(root)
    return root


def annotate(root: Path) -> None:
    """Give ``berths.go`` to ``anchor`` by its annotation."""
    (root / FILE).write_text(_ANNOTATION + _BERTHS, encoding="utf-8")
