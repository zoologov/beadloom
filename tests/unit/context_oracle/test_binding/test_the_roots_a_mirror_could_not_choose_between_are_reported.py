"""A test file several roots resolved and none was bound for names them (BDL-UX #339).

Bead ``beadloom-5xrz``. Before it, the S3 version bound the monorepo fixture's
``backend/tests/unit/digest/test_sections.py`` to the deeper root's ``application-digest``
and no line said that ``backend/src/`` had resolved as well. A file the module-file rule
leaves unbound now carries every code path it resolved to, and
:func:`describe_mirror_ambiguity` is the one sentence the reindex reports it in.
"""

from __future__ import annotations

from beadloom.context_oracle.test_binding import (
    PLACEMENT_UNOWNED,
    BoundTestFile,
    bind_test_file,
    describe_mirror_ambiguity,
)
from beadloom.context_oracle.test_layout import TestLayout

SHALLOW = "backend/src/digest/sections.py"
DEEP = "backend/src/application/digest/sections.py"
PACKAGES = frozenset(
    {
        "backend/src/application/__init__.py",
        "backend/src/application/digest/__init__.py",
        "backend/src/digest/__init__.py",
    }
)
NODE_SOURCES = (
    ("digest", "backend/src/digest/"),
    ("application-digest", "backend/src/application/digest/"),
)
TEST = "backend/tests/unit/digest/test_sections.py"


def _bind(code_files: frozenset[str], path: str = TEST) -> BoundTestFile:
    return bind_test_file(
        path,
        code_files=code_files,
        scan_paths=("backend/src",),
        node_sources=NODE_SOURCES,
        overrides=(),
        layout=TestLayout(roots=("backend/tests",)),
    )


class TestTheUnboundFileCarriesItsResolutions:
    def test_both_paths_are_carried_in_path_order(self) -> None:
        assert _bind(PACKAGES | {SHALLOW, DEEP}).candidates == (DEEP, SHALLOW)

    def test_a_file_the_module_file_bound_carries_none(self) -> None:
        bound = _bind(PACKAGES | {SHALLOW, "backend/src/application/digest/builder.py"})

        assert (bound.ref_id, bound.candidates) == ("digest", ())

    def test_a_file_no_root_resolves_carries_none(self) -> None:
        bound = _bind(PACKAGES | {SHALLOW}, "backend/tests/unit/nowhere/test_x.py")

        assert (bound.placement, bound.candidates) == (PLACEMENT_UNOWNED, ())


class TestTheSentence:
    def test_it_names_the_file_every_path_the_rule_and_the_declaration(self) -> None:
        assert describe_mirror_ambiguity(_bind(PACKAGES | {SHALLOW, DEEP})) == (
            f"Test file '{TEST}' mirrors 2 code paths, one under each of 2 roots: {DEEP} and "
            f"{SHALLOW}. A mirror binds only where exactly one root holds the module file, so "
            "it binds to no node; list it in one node's `tests:` to bind it"
        )

    def test_three_paths_are_listed_with_commas_and_one_and(self) -> None:
        bound = BoundTestFile(TEST, "unit", None, PLACEMENT_UNOWNED, candidates=("a", "b", "c"))

        assert "3 code paths, one under each of 3 roots: a, b and c." in (
            describe_mirror_ambiguity(bound) or ""
        )

    def test_a_bound_file_has_no_sentence(self) -> None:
        assert describe_mirror_ambiguity(_bind(PACKAGES | {DEEP})) is None
