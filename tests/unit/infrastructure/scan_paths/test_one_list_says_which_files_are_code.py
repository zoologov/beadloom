"""One list says which files are code, and every reader of the question reads it.

BDL-083 S4, BDL-UX #376, ``beadloom-gzla``. ``infrastructure/scan_paths.CODE_EXTENSIONS`` is
the list the index reads (BDL-UX #375). Four more readers kept lists of their own: the
onboarding scanner's had ``.rb`` and lacked ``.mjs``, ``.cjs``, ``.kts``, ``.swift`` and the C
family, so ``init`` scanned a set the index does not read, and the two watchers listed seven
of the index's twenty extensions. The first test reads the source tree and fails while any
module other than ``scan_paths.py`` writes a list of code extensions out again; the others pin
each reader to the list by name.

A literal set of extensions from one language family is not a copy: it answers a question
about that family, such as which files a JavaScript specifier resolves to or which files hold
a Swift target. A set that spans two or more families answers "is this file code", and that
is the one list's question. A mapping from an extension to something else (a grammar, a
language name, a test form) answers a question per extension and is not read here.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

import beadloom
from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS

_SOURCE = Path(beadloom.__file__).parent
_HOME = _SOURCE / "infrastructure" / "scan_paths.py"

#: The language family of each extension the index reads. Every extension of the list is
#: placed, so an extension added to it is placed here too or the second test fails.
_FAMILY: dict[str, str] = {
    ".py": "python",
    ".ts": "web",
    ".tsx": "web",
    ".js": "web",
    ".jsx": "web",
    ".mjs": "web",
    ".cjs": "web",
    ".vue": "web",
    ".go": "go",
    ".rs": "rust",
    ".kt": "jvm",
    ".kts": "jvm",
    ".java": "jvm",
    ".swift": "apple",
    ".m": "apple",
    ".mm": "apple",
    ".c": "c",
    ".h": "c",
    ".cpp": "c",
    ".hpp": "c",
}

#: The extensions the watchers watch beside the code: the graph's YAML and the documents.
_GRAPH_AND_DOCUMENT_EXTENSIONS = frozenset({".yml", ".yaml", ".md"})


def _families(node: ast.Set | ast.Tuple | ast.List) -> set[str]:
    return {
        _FAMILY[element.value]
        for element in node.elts
        if isinstance(element, ast.Constant) and element.value in _FAMILY
    }


def _lists_of_code_extensions(path: Path) -> list[str]:
    """Each literal collection in *path* naming extensions of two or more families."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [
        f"{path.relative_to(_SOURCE).as_posix()}:{node.lineno}"
        for node in ast.walk(tree)
        if isinstance(node, (ast.Set, ast.Tuple, ast.List)) and len(_families(node)) >= 2
    ]


def test_no_module_but_scan_paths_writes_a_list_of_code_extensions() -> None:
    copies = [
        found
        for path in sorted(_SOURCE.rglob("*.py"))
        if path != _HOME
        for found in _lists_of_code_extensions(path)
    ]

    assert copies == []


def test_the_family_table_places_every_extension_the_index_reads() -> None:
    assert set(_FAMILY) == CODE_EXTENSIONS
    assert _lists_of_code_extensions(_HOME) != []


def test_the_scanner_reads_the_index_list_less_what_it_reads_through_a_manifest() -> None:
    from beadloom.onboarding.scanner import constants

    through_a_manifest = getattr(constants, "_READ_THROUGH_A_MANIFEST", frozenset())

    assert through_a_manifest == {".swift"}
    assert CODE_EXTENSIONS - through_a_manifest == constants._CODE_EXTENSIONS


def test_the_watcher_watches_the_index_list_and_the_graph_and_documents() -> None:
    from beadloom.application import watcher

    watched = getattr(watcher, "WATCH_EXTENSIONS", None)

    assert watched == CODE_EXTENSIONS | _GRAPH_AND_DOCUMENT_EXTENSIONS


def test_the_tui_watches_what_the_watcher_watches() -> None:
    pytest.importorskip("textual")
    from beadloom.application import watcher
    from beadloom.tui import file_watcher

    # Since BDL-UX #377 the TUI filters through the application's filter, which reads the set.
    assert file_watcher.filter_relevant is watcher.filter_relevant
