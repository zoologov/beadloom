"""``doctor`` names a file two nodes claim (BDL-UX #342).

``beadloom-kela``. On the S3 version a module annotated to ``fh-auth`` inside
``file-history``'s source directory paired with both nodes' documents, its import edge
landed on ``file-history``, and ``doctor`` named neither. The annotation now decides, and
``doctor`` names the file, both nodes and the one that owns it, as a warning: the two
declarations disagree, and only their author can say which one is wrong.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from click.testing import CliRunner

from beadloom.application.doctor import Severity, run_checks
from beadloom.application.reindex import reindex
from beadloom.infrastructure.db import open_db
from beadloom.services.cli import main
from tests.support import annotated_module_fixture as fixture
from tests.support.shipped_monorepo import shipped_monorepo_checkout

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


def test_doctor_names_the_file_both_nodes_and_the_owner(tmp_path: Path) -> None:
    root = fixture.annotated_module_checkout(tmp_path)

    (check,) = _checks(root)

    assert check.severity is Severity.WARNING
    assert fixture.MODULE in check.description
    assert f"'{fixture.ANNOTATED}'" in check.description
    assert f"'{fixture.DIRECTORY}'" in check.description
    assert check.description.endswith(f"the annotation decides: '{fixture.ANNOTATED}' owns it.")


def test_doctor_prints_the_row_and_still_exits_0(tmp_path: Path) -> None:
    root = fixture.annotated_module_checkout(tmp_path)
    reindex(root)

    result = CliRunner().invoke(main, ["doctor", "--project", str(root)])

    assert result.exit_code == 0, result.output
    assert fixture.MODULE in result.output


def test_a_tree_no_annotation_contradicts_reads_ok(tmp_path: Path) -> None:
    root = shipped_monorepo_checkout(tmp_path)

    (check,) = _checks(root)

    assert check.severity is Severity.OK


def test_an_annotation_naming_two_other_nodes_decides_nothing_and_says_so(
    tmp_path: Path,
) -> None:
    root = fixture.annotated_module_checkout(tmp_path)
    module = root / fixture.MODULE
    module.write_text(
        f"# beadloom:feature={fixture.IMPORTER}\n" + module.read_text(encoding="utf-8"),
        encoding="utf-8",
    )

    (check,) = _checks(root)

    assert check.severity is Severity.WARNING
    assert f"names '{fixture.IMPORTER}', '{fixture.ANNOTATED}'" in check.description
    assert check.description.endswith(
        f"no one annotation decides: '{fixture.DIRECTORY}', whose source holds it, keeps it."
    )
