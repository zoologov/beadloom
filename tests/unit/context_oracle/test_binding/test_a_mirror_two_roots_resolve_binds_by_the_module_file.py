"""A mirror that several code roots resolve binds only where the module file exists (BDL-UX #339).

Bead ``beadloom-5xrz``. The mirror's roots are each scan path and each package directly
beneath one, so ``backend/src/`` and ``backend/src/application/`` are both roots of the
monorepo fixture, and ``tests/unit/digest/test_sections.py`` names a path under each. Until
this bead the deeper root won whenever its ``digest/`` folder held code, whether or not it
held ``sections.py``, and nothing said a second root had resolved. The owner's rule of
2026-10-20: the module file must exist, or the resolutions are reported and none is bound.

Every case is data and uses only the API the S3 version had, so each case that moved was red
there by assertion. What a file left unbound carries, and the sentence that reports it, are
in ``test_the_roots_a_mirror_could_not_choose_between_are_reported.py``.
"""

from __future__ import annotations

from beadloom.context_oracle.test_binding import (
    PLACEMENT_MIRROR,
    PLACEMENT_UNOWNED,
    bind_test_file,
    mirrored_code_path,
)
from beadloom.context_oracle.test_layout import TestLayout

#: The monorepo fixture's backend: a domain and a feature share the subpackage ``digest``.
SHALLOW = "backend/src/digest/sections.py"
DEEP = "backend/src/application/digest/sections.py"
PACKAGES = frozenset(
    {
        "backend/src/application/__init__.py",
        "backend/src/application/digest/__init__.py",
        "backend/src/digest/__init__.py",
    }
)
SCAN_PATHS = ("backend/src",)
NODE_SOURCES = (
    ("digest", "backend/src/digest/"),
    ("application-digest", "backend/src/application/digest/"),
)
LAYOUT = TestLayout(roots=("backend/tests",))
TEST = "backend/tests/unit/digest/test_sections.py"


def _bind(code_files: frozenset[str]) -> tuple[str | None, str]:
    bound = bind_test_file(
        TEST,
        code_files=code_files,
        scan_paths=SCAN_PATHS,
        node_sources=NODE_SOURCES,
        overrides=(),
        layout=LAYOUT,
    )
    return bound.ref_id, bound.placement


class TestTheModuleFileDecides:
    """Two roots resolve: the one holding the module file binds, whatever its depth."""

    def test_the_shallower_root_wins_when_only_it_holds_the_module_file(self) -> None:
        # The entry's own case: the deeper `digest/` holds code, but not `sections.py`.
        code = PACKAGES | {SHALLOW, "backend/src/application/digest/builder.py"}

        assert _bind(code) == ("digest", PLACEMENT_MIRROR)

    def test_the_deeper_root_still_wins_when_only_it_holds_the_module_file(self) -> None:
        code = PACKAGES | {DEEP, "backend/src/digest/render.py"}

        assert _bind(code) == ("application-digest", PLACEMENT_MIRROR)

    def test_one_resolving_root_binds_by_its_folder_as_before(self) -> None:
        # Only `digest/` resolves, and it holds no `sections.py`: the folder's owner binds.
        code = frozenset({"backend/src/digest/__init__.py", "backend/src/digest/render.py"})

        assert _bind(code) == ("digest", PLACEMENT_MIRROR)


class TestNoRootIsChosenByDepth:
    """When the module file does not single one root out, no root is bound."""

    def test_the_module_file_under_both_roots_binds_to_none(self) -> None:
        # The monorepo fixture: `sections.py` exists under both roots.
        assert _bind(PACKAGES | {SHALLOW, DEEP}) == (None, PLACEMENT_UNOWNED)

    def test_the_module_file_under_neither_root_binds_to_none(self) -> None:
        code = PACKAGES | {"backend/src/digest/render.py", "backend/src/application/digest/a.py"}

        assert _bind(code) == (None, PLACEMENT_UNOWNED)

    def test_the_code_path_is_none_when_both_roots_hold_the_module(self) -> None:
        resolved = mirrored_code_path(
            "digest/test_sections.py", code_files=PACKAGES | {SHALLOW, DEEP}, scan_paths=SCAN_PATHS
        )

        assert resolved is None
