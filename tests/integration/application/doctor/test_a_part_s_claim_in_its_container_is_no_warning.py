"""``doctor``'s two-nodes row: silent for a part's file, and a remedy where it remains.

``beadloom-swov``, the S4R verdict's Minor 4 on ``beadloom-kela`` (BDL-UX #342). On this
repository the row named four docs-audit helpers in doc-sync's source, although docs-audit
is ``part_of`` doc-sync, and offered no remedy. The rule of #347 decides it: a file a part
claims inside its container's source belongs to the part and is no warning; the ``OK`` row
states how many claims it judged and how many of them were a part's. A row that remains
says what to change.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.doctor import Severity, run_checks
from beadloom.application.reindex import reindex
from beadloom.infrastructure.db import open_db
from tests.support import annotated_module_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.doctor import Check

CHECK = "file_owner"


def _checks(root: Path) -> list[Check]:
    reindex(root)
    conn = open_db(root / ".beadloom" / "beadloom.db")
    try:
        return [c for c in run_checks(conn, project_root=root) if c.name == CHECK]
    finally:
        conn.close()


def test_a_module_a_part_claims_in_its_containers_source_is_no_warning(tmp_path: Path) -> None:
    root = fixture.annotated_module_checkout(tmp_path, part_of=fixture.DIRECTORY)

    (check,) = _checks(root)

    assert check.severity is Severity.OK, check.description
    assert check.description == (
        "No file is claimed by two nodes: an annotation claims 1 file(s), "
        "1 of them for a part of the node whose source holds it, which owns it."
    )


def test_the_row_of_a_siblings_claim_names_its_remedy(tmp_path: Path) -> None:
    root = fixture.annotated_module_checkout(tmp_path)

    (check,) = _checks(root)

    assert check.severity is Severity.WARNING
    assert check.description.endswith(
        f"To keep it so, declare '{fixture.ANNOTATED}' part_of '{fixture.DIRECTORY}'; "
        f"to leave it with '{fixture.DIRECTORY}', remove the annotation."
    )


def test_the_row_of_a_claim_no_one_annotation_decides_names_its_remedy(tmp_path: Path) -> None:
    root = fixture.annotated_module_checkout(tmp_path, part_of=fixture.DIRECTORY)
    module = root / fixture.MODULE
    module.write_text(
        f"# beadloom:feature={fixture.IMPORTER}\n" + module.read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    (check,) = _checks(root)

    assert check.severity is Severity.WARNING
    assert check.description.endswith(
        f"'{fixture.DIRECTORY}', whose source holds it, keeps it. "
        "Name one node in the annotation."
    )
