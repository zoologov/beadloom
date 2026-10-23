"""Every ``except sqlite3.OperationalError`` in the package asks whether the table is missing.

S4R Minor 6 (``beadloom-evgb``, ``beadloom-vc0c``). SQLite raises one ``OperationalError`` for
an index built before a table existed and the same class for a locked database, a corrupt
file or a failed disk. A reader that catches the class and answers with an empty population
reads all of them as "nothing recorded", which is a green verdict about rows it never read.
``infrastructure.db.is_missing_table_error`` is the one definition of the case a reader may
answer empty; this test pins that every handler of the class under ``src/`` consults it, so a
new broad catch is red here before it is a false green somewhere else.

The population is the handlers that name ``OperationalError``, under any module alias
(``sqlite3.OperationalError``, ``_sqlite3.OperationalError``), alone or in a tuple beside other
exceptions. A tuple hides the class as well as a bare handler does: the TUI's sync provider
caught ``(OSError, ValueError, sqlite3.OperationalError)`` and read a locked index as zero
stale pairs, outside this test until ``beadloom-8rc9`` widened it. A handler of a superclass
(``sqlite3.Error``, ``sqlite3.DatabaseError``) does not name the class and is not judged here.

A catch-all handler (bare ``except:``, ``except Exception``, ``except BaseException``) is not
judged either, even where its ``try`` reads the index, and ``beadloom-mgux`` measured why the
population cannot be widened to it. This test asks one question of a handler, whether it
consults the narrowing, and for a handler that names the class the answer is the verdict: one
that does not consult it reads every database error as the missing table. A catch-all handler
also meets errors that are not the database's, so whether it is a false green depends on what
its body answers, which the syntax does not say. At 68630f88, ten catch-all handlers wrapped a
direct ``execute`` under ``src/``. Two were doctor's sync-state checks, which answered a locked
index with an ``OK`` row; ``beadloom-mgux`` made them name the class, so they are judged here
now. The third of doctor's was its ``PRAGMA database_list`` read, and beside it a catch-all
handler around the source-coverage computation, which meets a locked ``sync_state`` through
``doc_sync`` rather than through a direct ``execute``; both answered ``OK``. BDL-UX #380
(``beadloom-vvxy``) put the two under one handler that names the class, judged here since, and
the handler count went from 22 to 23. Seven remain after it: six in ``doc_sync/audit.py``
decline the fact they could not read by name, which is the honest answer, and the widened rule
would call each of them red. The seventh, ``context_oracle.search.has_fts5``, answers as if
nothing were wrong, and is reported to the coordinator rather than exempted here. The remedy for
a catch-all handler over an index read is to name the class, which brings it into this
population.
"""

from __future__ import annotations

import ast
from typing import TYPE_CHECKING

from tests.support.package_under_test import PACKAGE_ROOT

if TYPE_CHECKING:
    from pathlib import Path

#: The name the one definition is reached by. The reindex's alias of it went with
#: ``beadloom-mgux``, so a second name is a new alias and fails this test.
_NARROWING = frozenset({"is_missing_table_error"})

_ERROR = "OperationalError"


def _is_the_error(kind: ast.expr) -> bool:
    if isinstance(kind, ast.Attribute):
        return kind.attr == _ERROR
    return isinstance(kind, ast.Name) and kind.id == _ERROR


def _names_the_error(handler: ast.ExceptHandler) -> bool:
    """Whether *handler* catches the class by name, alone or as one member of a tuple."""
    kind = handler.type
    if isinstance(kind, ast.Tuple):
        return any(_is_the_error(member) for member in kind.elts)
    return kind is not None and _is_the_error(kind)


def _consults_the_narrowing(handler: ast.ExceptHandler) -> bool:
    for node in ast.walk(ast.Module(body=handler.body, type_ignores=[])):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
        if name in _NARROWING:
            return True
    return False


def _handlers(source: str) -> list[ast.ExceptHandler]:
    return [
        node
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.ExceptHandler) and _names_the_error(node)
    ]


def _broad_handlers(root: Path) -> tuple[int, list[str]]:
    """How many handlers name the error under *root*, and where those that do not narrow are."""
    seen = 0
    broad: list[str] = []
    for path in sorted(root.rglob("*.py")):
        for handler in _handlers(path.read_text(encoding="utf-8")):
            seen += 1
            if not _consults_the_narrowing(handler):
                broad.append(f"{path.relative_to(root).as_posix()}:{handler.lineno}")
    return seen, broad


def test_every_operational_error_handler_reads_only_the_missing_table() -> None:
    seen, broad = _broad_handlers(PACKAGE_ROOT)

    assert seen > 0, f"no `except ... {_ERROR}` handler found under {PACKAGE_ROOT}"
    assert broad == [], (
        f"{len(broad)} of {seen} `except ... {_ERROR}` handler(s) read every database error "
        "as an empty answer; narrow each through infrastructure.db.is_missing_table_error"
    )


def test_the_check_tells_a_broad_handler_from_a_narrowed_one() -> None:
    broad = (
        "import sqlite3 as _sqlite3\n"
        "try:\n    pass\nexcept _sqlite3.OperationalError:\n    pass\n"
    )
    narrowed = (
        "try:\n    pass\n"
        "except sqlite3.OperationalError as exc:\n"
        "    if not is_missing_table_error(exc):\n        raise\n"
    )
    in_a_tuple = "try:\n    pass\nexcept (OSError, sqlite3.OperationalError):\n    pass\n"
    narrowed_in_a_tuple = (
        "try:\n    pass\n"
        "except (OSError, sqlite3.OperationalError) as exc:\n"
        "    if isinstance(exc, sqlite3.OperationalError) and is_missing_table_error(exc):\n"
        "        pass\n"
    )
    a_superclass = "try:\n    pass\nexcept (LookupError, sqlite3.Error):\n    pass\n"

    assert [_consults_the_narrowing(h) for h in _handlers(broad)] == [False]
    assert [_consults_the_narrowing(h) for h in _handlers(narrowed)] == [True]
    assert [_consults_the_narrowing(h) for h in _handlers(in_a_tuple)] == [False]
    assert [_consults_the_narrowing(h) for h in _handlers(narrowed_in_a_tuple)] == [True]
    assert _handlers(a_superclass) == []
