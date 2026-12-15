"""The ``Tests:`` line over a locked index is an error, not a count of zero test files.

S4R Minor 6, the ``evgb`` follow-up (``beadloom-vc0c``). The line read its counts through two
repository reads that answered ``{}`` for any ``sqlite3.OperationalError`` and caught every
such error again itself, so a locked database printed ``0 files (0 bound to a node, 0
unplaced)`` or nothing, both of them a statement about tests the run never read.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

import pytest

from beadloom.services.commands.index_ops import _echo_tests_line
from tests.support.locked_index import connect_without_waiting, locked_index

if TYPE_CHECKING:
    from pathlib import Path


def test_a_locked_index_raises_instead_of_stating_the_tests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    connect_without_waiting(monkeypatch)
    with (
        locked_index(tmp_path / ".beadloom" / "beadloom.db"),
        pytest.raises(sqlite3.OperationalError, match="locked"),
    ):
        _echo_tests_line(tmp_path)

    assert "Tests:" not in capsys.readouterr().out
