"""The entry's own Command on the monorepo fixture: ``reindex``, then the edges (#342).

``beadloom-kela``. On the S3 version the import of ``file_history.entries`` — a module
annotated to ``fh-auth`` inside ``file-history``'s source directory — became the edge
``application-digest -> file-history``, and no edge reached ``fh-auth``: the annotation
decided the module's document pair and not its owner. The annotation now decides both ends
of an edge as it decides the pair, on a full and on an incremental reindex alike.

The finding set this moves — the ``depends_on`` edges — is asserted here, so the cases that
name ``fh-auth`` were red on the S3 version by assertion.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

from beadloom.application.reindex import incremental_reindex, reindex
from tests.support import annotated_module_fixture as fixture

if TYPE_CHECKING:
    from pathlib import Path

#: An import the annotated module is given, so the edge it starts has an owner to start from.
_IMPORT = "from digest.sections import Section\n"


def _depends_on(root: Path) -> set[tuple[str, str]]:
    with sqlite3.connect(root / ".beadloom" / "beadloom.db") as conn:
        rows = conn.execute(
            "SELECT src_ref_id, dst_ref_id FROM edges WHERE kind = 'depends_on'"
        ).fetchall()
    return {(str(src), str(dst)) for src, dst in rows}


def test_the_import_of_the_module_lands_on_the_node_its_annotation_names(
    tmp_path: Path,
) -> None:
    root = fixture.annotated_module_checkout(tmp_path)

    reindex(root)

    edges = _depends_on(root)
    assert (fixture.IMPORTER, fixture.ANNOTATED) in edges
    assert (fixture.IMPORTER, fixture.DIRECTORY) not in edges


def test_an_import_the_module_makes_starts_from_the_node_its_annotation_names(
    tmp_path: Path,
) -> None:
    root = fixture.annotated_module_checkout(tmp_path)
    module = root / fixture.MODULE
    text = module.read_text(encoding="utf-8")
    module.write_text(text.replace("\n\n", f"\n\n{_IMPORT}", 1), encoding="utf-8")

    reindex(root)

    edges = _depends_on(root)
    assert (fixture.ANNOTATED, "digest") in edges
    assert (fixture.DIRECTORY, "digest") not in edges


def test_an_incremental_reindex_moves_the_edge_back_when_the_annotation_goes(
    tmp_path: Path,
) -> None:
    root = fixture.annotated_module_checkout(tmp_path)
    reindex(root)
    module = root / fixture.MODULE
    module.write_text(
        module.read_text(encoding="utf-8").replace(
            f"# beadloom:component={fixture.ANNOTATED}\n", ""
        ),
        encoding="utf-8",
    )

    incremental_reindex(root)

    edges = _depends_on(root)
    assert (fixture.IMPORTER, fixture.DIRECTORY) in edges
    assert (fixture.IMPORTER, fixture.ANNOTATED) not in edges
