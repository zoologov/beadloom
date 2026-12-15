"""In ``go.mod`` only a ``require`` directive declares a dependency (BDL-UX #484).

``beadloom-fn16``. Measured by ``beadloom-jdin`` on 2026-10-27 at ``1dbb6666`` and again at
``e8afb6bf``: ``declared_dependency_names`` over a ``go.mod`` that requires ``real``, excludes
``excluded`` in an ``exclude (`` block and replaces ``old`` in a ``replace (`` block returned
``('excluded', 'old', 'real')``. The reader was one pattern matched against every line, so
a module line inside any block read as a requirement. An excluded module is one the project
refuses and a replaced one is a redirection of a module required elsewhere; neither is a
dependency the project declares.

The file is now read by its directives, as the ``go`` command reads it: a line is a verb and
its arguments, a ``verb (`` line opens a block whose lines take that verb, and a ``//``
comment is no argument. A ``require`` line and each line of a ``require (`` block name a
module path and its version; every other directive declares nothing.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import declared_dependency_names

if TYPE_CHECKING:
    from pathlib import Path

#: The first lines of every manifest below: the module and the language version.
_HEAD = "module example.com/app\n\ngo 1.22\n\n"

#: The one requirement the manifests that judge another directive hold beside it.
_REAL = "require example.com/real v1.0.0\n"

#: The measured manifest of #484.
_MEASURED = (
    f"{_HEAD}{_REAL}\n"
    "exclude (\n\texample.com/excluded v1.0.0\n)\n\n"
    "replace (\n\texample.com/old v1.0.0 => example.com/new v1.1.0\n)\n"
)


def _names(root: Path, text: str) -> tuple[str, ...] | None:
    (root / "go.mod").write_bytes(text.encode("utf-8"))
    return declared_dependency_names(root)


def test_the_measured_go_mod_declares_only_what_it_requires(tmp_path: Path) -> None:
    assert _names(tmp_path, _MEASURED) == ("real",)


class TestARequireDeclares:
    @pytest.mark.parametrize(
        ("text", "names"),
        [
            pytest.param(_REAL, ("real",), id="single-line"),
            pytest.param(
                "require example.com/real v1.0.0 // indirect\n", ("real",), id="indirect"
            ),
            pytest.param(
                "require example.com/real v1.0.0 // pinned for CI\n",
                ("real",),
                id="trailing-comment",
            ),
            pytest.param("\t  require example.com/real v1.0.0\n", ("real",), id="indented"),
            pytest.param(
                "require example.com/real/v2 v2.0.0\n", ("real",), id="major-version-suffix"
            ),
            pytest.param(
                "require (\n\texample.com/real v1.0.0\n\texample.com/other v1.2.0\n)\n",
                ("other", "real"),
                id="block",
            ),
            pytest.param(
                "require (\n\texample.com/real v1.0.0 // indirect\n)\n",
                ("real",),
                id="block-indirect",
            ),
            pytest.param(
                "  require (\n    example.com/real v1.0.0\n  )\n", ("real",), id="block-indented"
            ),
            pytest.param(
                "require(\n\texample.com/real v1.0.0\n)\n", ("real",), id="block-no-space"
            ),
            pytest.param(
                "require ( // runtime\n\texample.com/real v1.0.0\n) // end\n",
                ("real",),
                id="block-comments-on-the-parentheses",
            ),
            pytest.param(
                "require (\n\t// example.com/gone v1.0.0\n\n\texample.com/real v1.0.0\n)\n",
                ("real",),
                id="block-commented-out-line",
            ),
            pytest.param('require "example.com/real" v1.0.0\n', ("real",), id="quoted-path"),
            pytest.param("require real v1.0.0\n", ("real",), id="one-segment-path"),
        ],
    )
    def test_the_required_module_is_declared(
        self, tmp_path: Path, text: str, names: tuple[str, ...]
    ) -> None:
        assert _names(tmp_path, _HEAD + text) == names

    def test_a_required_module_that_is_also_replaced_is_declared_by_its_require(
        self, tmp_path: Path
    ) -> None:
        text = f"{_HEAD}require example.com/old v1.0.0\nreplace example.com/old => ../local\n"

        assert _names(tmp_path, text) == ("old",)

    def test_a_require_without_a_version_declares_nothing(self, tmp_path: Path) -> None:
        assert _names(tmp_path, f"{_HEAD}require example.com/real\n") == ()


class TestEveryOtherDirectiveDeclaresNothing:
    @pytest.mark.parametrize(
        "text",
        [
            pytest.param("toolchain go1.22.1\n", id="toolchain"),
            pytest.param("exclude example.com/excluded v1.0.0\n", id="exclude"),
            pytest.param("  exclude example.com/excluded v1.0.0\n", id="exclude-indented"),
            pytest.param("exclude (\n\texample.com/excluded v1.0.0\n)\n", id="exclude-block"),
            pytest.param(
                "exclude (\n\texample.com/excluded v1.0.0 // broken\n)\n",
                id="exclude-block-trailing-comment",
            ),
            pytest.param(
                "exclude(\n\texample.com/excluded v1.0.0\n)\n", id="exclude-block-no-space"
            ),
            pytest.param(
                "replace example.com/old v1.0.0 => example.com/new v1.1.0\n",
                id="replace-module-to-module",
            ),
            pytest.param(
                "replace example.com/old => example.com/new v1.1.0\n",
                id="replace-unversioned-to-module",
            ),
            pytest.param("replace example.com/old => ../local\n", id="replace-to-a-directory"),
            pytest.param(
                "replace (\n\texample.com/old v1.0.0 => example.com/new v1.1.0\n)\n",
                id="replace-block",
            ),
            pytest.param(
                "replace (\n\texample.com/old => ../local\n)\n",
                id="replace-block-to-a-directory",
            ),
            pytest.param(
                "  replace (\n    example.com/old v1.0.0 => ../local\n  )\n",
                id="replace-block-indented",
            ),
            pytest.param("retract v1.0.1\n", id="retract"),
            pytest.param("retract [v1.0.0, v1.0.5] // broken\n", id="retract-range"),
            pytest.param(
                "retract (\n\tv1.0.1 // published by mistake\n\t[v1.1.0, v1.1.3]\n)\n",
                id="retract-block",
            ),
            pytest.param("tool example.com/gen/cmd/stringer\n", id="tool"),
            pytest.param(
                "tool (\n\texample.com/gen/cmd/stringer\n\texample.com/lint/cmd/vet\n)\n",
                id="tool-block",
            ),
            pytest.param("godebug default=go1.21\n", id="godebug"),
            pytest.param("godebug (\n\tpanicnil=1\n)\n", id="godebug-block"),
            pytest.param("ignore ./node_modules\n", id="ignore"),
        ],
    )
    def test_the_directive_declares_no_name(self, tmp_path: Path, text: str) -> None:
        assert _names(tmp_path, f"{_HEAD}{_REAL}{text}") == ("real",)

    @pytest.mark.parametrize(
        "text",
        [
            pytest.param("module example.com/app\n", id="module"),
            pytest.param("module (\n\texample.com/app\n)\n", id="module-block"),
            pytest.param("  module example.com/app\n", id="module-indented"),
            pytest.param("module example.com/app\n\ngo 1.22\n", id="go"),
        ],
    )
    def test_a_manifest_of_module_and_go_lines_declares_none(
        self, tmp_path: Path, text: str
    ) -> None:
        assert _names(tmp_path, text) == ()

    def test_a_require_inside_a_block_that_never_closes_is_not_read(self, tmp_path: Path) -> None:
        text = f"{_HEAD}exclude (\n\texample.com/excluded v1.0.0\n{_REAL}"

        assert _names(tmp_path, text) == ()
