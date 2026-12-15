"""A graph `docs:` entry resolves inside the docs directory, or it is refused.

BDL-083 S4, BDL-UX #449, ``beadloom-3x0f``. Before the owner's ruling of 2026-10-25 an entry
outside the docs directory (``../NOTES.md``) became ``docs/../NOTES.md``, matched no indexed
document and was dropped without a word, and ``./README.md`` was kept as ``./README.md``, a key
no indexed document has. The rule is one function; these cases are its contract, every
spelling a node can write.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from beadloom.infrastructure.declared_doc_path import (
    RefusedDoc,
    display_docs_dir,
    docs_relative,
)

ROOT = Path("/work/project")
DOCS = ROOT / "docs"


@pytest.mark.parametrize(
    ("entry", "expected"),
    [
        # The two spellings the contract has always accepted, unchanged.
        ("domains/x/README.md", "domains/x/README.md"),
        ("docs/domains/x/README.md", "domains/x/README.md"),
        # A bare name is docs-relative: README.md is docs/README.md, not the root README.
        ("README.md", "README.md"),
        # A `./` prefix and an inner `..` name the document under the docs directory they spell.
        ("./README.md", "README.md"),
        ("./docs/README.md", "README.md"),
        ("docs/a/../README.md", "README.md"),
        # An absolute path inside the docs directory is the document it names.
        ("/work/project/docs/guide.md", "guide.md"),
    ],
)
def test_an_entry_inside_the_docs_directory_is_its_docs_relative_path(
    entry: str, expected: str
) -> None:
    assert docs_relative(entry, ROOT, DOCS) == expected


@pytest.mark.parametrize(
    "entry",
    [
        "../NOTES.md",  # docs/../NOTES.md: the project root
        "../../elsewhere.md",
        "docs/../NOTES.md",  # project-relative, then out of the docs directory
        "/work/project/NOTES.md",  # absolute, at the project root
        "/elsewhere/NOTES.md",  # absolute, outside the project
        "/work/project/docs/../NOTES.md",
    ],
)
def test_an_entry_outside_the_docs_directory_is_refused(entry: str) -> None:
    assert docs_relative(entry, ROOT, DOCS) is None


def test_a_configured_docs_directory_is_the_one_judged_against() -> None:
    documentation = ROOT / "documentation"
    assert docs_relative("README.md", ROOT, documentation) == "README.md"
    assert docs_relative("documentation/a.md", ROOT, documentation) == "a.md"
    assert docs_relative("../docs/a.md", ROOT, documentation) is None


def test_the_docs_directory_is_named_project_relative() -> None:
    assert display_docs_dir(ROOT, DOCS) == "docs"
    assert display_docs_dir(ROOT, Path("/shared/docs")) == "/shared/docs"


def test_one_sentence_names_the_entry_the_node_and_the_docs_directory() -> None:
    refusal = RefusedDoc("added", "../NOTES.md", "docs", ".beadloom/_graph/graph.yml")
    assert refusal.sentence() == (
        "Node 'added' declares docs: ../NOTES.md, which resolves outside docs/ (docs_dir); "
        "refused: move the document under docs/ and declare it there."
    )
    assert refusal.bracket() == "../NOTES.md (refused: outside docs/)"
