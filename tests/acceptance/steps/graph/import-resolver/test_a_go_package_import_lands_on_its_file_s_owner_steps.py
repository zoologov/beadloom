"""Steps for `graph/import-resolver/a_go_package_import_lands_on_its_file_s_owner.feature`.

BDL-083 S4, BDL-UX #383, ``beadloom-4epc``. The fixture is the reviewer's probe of the third
``beadloom-law7`` run (:mod:`tests.support.annotated_go_package_fixture`): three nodes
sourced at three Go packages, ``berths`` and ``ledger`` importing each other, ``anchor``
importing nothing. Annotating ``berths.go`` to ``anchor`` takes that file from its
directory's node, so the file's own import and the import of its package must both start or
land on ``anchor``. The real ``reindex`` runs; nothing is stubbed.

The shared When/Then steps are in this folder's ``conftest.py``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import pytest
from pytest_bdd import given, scenarios, when

from beadloom.application.reindex import incremental_reindex
from tests.support import annotated_go_package_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

pytest.importorskip("tree_sitter_go")

scenarios("../../../graph/import-resolver/a_go_package_import_lands_on_its_file_s_owner.feature")


@given("a Go project whose berths.go is annotated to the anchor node")
def _annotated(tmp_path: Path, state: dict[str, Any]) -> None:
    state["root"] = fixture.go_package_checkout(tmp_path, annotated=True)


@given("a Go project whose berths.go carries no annotation")
def _plain(tmp_path: Path, state: dict[str, Any]) -> None:
    state["root"] = fixture.go_package_checkout(tmp_path, annotated=False)


@when("berths.go is annotated to the anchor node and the index is updated")
def _annotate_later(state: dict[str, Any]) -> None:
    fixture.annotate(state["root"])
    incremental_reindex(state["root"])
