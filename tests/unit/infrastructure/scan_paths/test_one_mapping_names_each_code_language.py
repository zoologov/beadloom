"""One mapping names the language of each code extension the index reads (BDL-UX #377).

BDL-083 S4, ``beadloom-ywff``. The docs audit's ``language_count`` fact read a mapping of its
own, ``doc_sync/audit._EXT_TO_LANGUAGE``, beside the index's ``LANGUAGE_OF``: it lacked
``.mjs``, ``.cjs``, ``.vue``, ``.kts`` and ``.mm`` and held ``.cc``, which the index does not
read. The mapping now lives beside the extension list in ``infrastructure/scan_paths.py``,
where the index and a domain can both reach it. The first test reads the source tree and fails
while any other module writes a mapping from code extensions to language names.

A mapping to something else, such as a grammar loader or a lower-case label one extractor
keys on, answers a question of its own and is not read here.
"""

from __future__ import annotations

import ast
import importlib
from pathlib import Path

import beadloom
from beadloom.infrastructure import scan_paths
from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS

_SOURCE = Path(beadloom.__file__).parent
_HOME = _SOURCE / "infrastructure" / "scan_paths.py"

#: The names a language is reported under, as the index names them.
_LANGUAGE_NAMES = frozenset(
    {
        "Python",
        "TypeScript",
        "JavaScript",
        "Vue",
        "Go",
        "Rust",
        "Kotlin",
        "Java",
        "Swift",
        "Objective-C",
        "C",
        "C++",
    }
)

#: A mapping naming fewer code extensions than this answers about one family, not the index.
_MIN_KEYS = 2


def _is_language_mapping(node: ast.Dict) -> bool:
    keys = [key.value for key in node.keys if isinstance(key, ast.Constant)]
    values = [value.value if isinstance(value, ast.Constant) else None for value in node.values]
    return (
        len([key for key in keys if key in CODE_EXTENSIONS]) >= _MIN_KEYS
        and bool(values)
        and all(value in _LANGUAGE_NAMES for value in values)
    )


def _mappings(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return [
        f"{path.relative_to(_SOURCE).as_posix()}:{node.lineno}"
        for node in ast.walk(tree)
        if isinstance(node, ast.Dict) and _is_language_mapping(node)
    ]


def test_no_module_but_scan_paths_maps_code_extensions_to_languages() -> None:
    others = [path for path in sorted(_SOURCE.rglob("*.py")) if path != _HOME]
    copies = [found for path in others for found in _mappings(path)]

    assert copies == []


def test_the_mapping_names_a_language_for_every_extension_the_index_reads() -> None:
    mapping = getattr(scan_paths, "LANGUAGE_OF", {})

    assert set(mapping) == CODE_EXTENSIONS
    assert set(mapping.values()) == _LANGUAGE_NAMES


def test_the_index_and_the_audit_read_the_one_mapping() -> None:
    # The package re-exports a function named ``unread_code``, so the module is imported by name.
    unread_code = importlib.import_module("beadloom.application.reindex.unread_code")
    from beadloom.doc_sync import audit

    assert unread_code.LANGUAGE_OF is getattr(scan_paths, "LANGUAGE_OF", None)
    assert not hasattr(audit, "_EXT_TO_LANGUAGE")
