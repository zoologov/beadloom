"""A comment in a dependency manifest declares no dependency (BDL-UX #475).

``beadloom-8xcv``, closing ``beadloom-xx30``. Measured on 2026-10-26 at ``676f8c9f``: both
readers of ``pyproject.toml``'s dependency arrays collected every quoted string, a quoted
string inside a ``#`` comment included. ``declared_dependency_names`` read
``"click",  # replaces 'nose'`` as ``('click', 'nose')``, so doctor read a ``**Tests:** nose``
claim as declared; ``detect_declared_dependencies`` read the comment
``# VitePress's own parser and markdown-it's port`` between ``click`` and ``rich`` as
``('click', 's', 'rich')``, and ``setup-rules --refresh`` wrote the ``s`` into CLAUDE.md.

The other manifests were measured for the same class with one minimal manifest each, and the
readers a comment could fool are fixed here: a Gradle ``//`` or ``/* */`` comment, a POM
``<!-- -->`` comment, a Ruby ``=begin``/``=end`` block, npm's ``"//"`` comment key, and a
TOML table header followed by a comment, which hid the table's names.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import (
    declared_dependency_names,
    detect_declared_dependencies,
)

if TYPE_CHECKING:
    from pathlib import Path

#: geso's manifest (#475): the comment's quoted word is the only ``nose`` in the file.
_NOSE = '[project]\nname = "x"\ndependencies = [\n  "click",  # replaces \'nose\'\n]\n'

#: xx30's manifest: two apostrophes in a comment line open and close a quoted ``s ...``.
_APOSTROPHES = (
    '[project]\nname = "x"\ndependencies = [\n  "click",\n'
    "  # VitePress's own parser and markdown-it's port\n"
    '  "rich",\n]\n'
)


def _write(root: Path, name: str, text: str) -> Path:
    (root / name).write_text(text, encoding="utf-8")
    return root


class TestBothPyprojectReaders:
    def test_a_quoted_word_in_a_trailing_comment_is_no_name(self, tmp_path: Path) -> None:
        root = _write(tmp_path, "pyproject.toml", _NOSE)

        assert declared_dependency_names(root) == ("click",)
        assert detect_declared_dependencies(root) == ("click",)

    def test_apostrophes_in_a_comment_line_make_no_name(self, tmp_path: Path) -> None:
        """The ``beadloom-xx30`` case, as a test."""
        root = _write(tmp_path, "pyproject.toml", _APOSTROPHES)

        assert declared_dependency_names(root) == ("click", "rich")
        assert detect_declared_dependencies(root) == ("click", "rich")

    def test_a_comment_in_an_optional_group_is_no_name(self, tmp_path: Path) -> None:
        root = _write(
            tmp_path,
            "pyproject.toml",
            '[project]\nname = "x"\n[project.optional-dependencies]\n'
            'dev = [\n  "pytest",  # not "nose"\n]\n',
        )

        assert declared_dependency_names(root) == ("pytest",)

    def test_a_hash_inside_a_requirement_string_is_no_comment(self, tmp_path: Path) -> None:
        """A URL fragment is part of the string; the names after it survive."""
        root = _write(
            tmp_path,
            "pyproject.toml",
            '[project]\nname = "x"\ndependencies = [\n'
            '  "pkg @ https://example.invalid/p.whl#sha256=ab",\n  "rich",\n]\n',
        )

        assert declared_dependency_names(root) == ("pkg", "rich")
        assert detect_declared_dependencies(root) == ("pkg", "rich")

    def test_a_table_header_followed_by_a_comment_is_read(self, tmp_path: Path) -> None:
        """The comment used to hide the whole table from ``declared_dependency_names``."""
        root = _write(
            tmp_path,
            "pyproject.toml",
            '[project]  # the package\nname = "x"\ndependencies = ["click"]\n',
        )

        assert declared_dependency_names(root) == ("click",)
        assert detect_declared_dependencies(root) == ("click",)

    def test_a_requirement_with_extras_does_not_end_the_array(self, tmp_path: Path) -> None:
        """One reader for both: ``detect_declared_dependencies`` stopped at the extra's ``]``."""
        root = _write(
            tmp_path,
            "pyproject.toml",
            '[project]\nname = "x"\ndependencies = ["click", "rich[jupyter]>=13", "pyyaml"]\n',
        )

        assert detect_declared_dependencies(root) == ("click", "rich", "pyyaml")
        assert declared_dependency_names(root) == ("click", "pyyaml", "rich")


@pytest.mark.parametrize(
    ("manifest", "text", "names"),
    [
        pytest.param(
            "Cargo.toml",
            '[package]\nname = "c"\n[dependencies]  # runtime\nserde = "1"\n',
            ("serde",),
            id="cargo-header-followed-by-a-comment",
        ),
        pytest.param(
            "build.gradle",
            "dependencies {\n  // testImplementation 'org.nose:nose:1.0'\n"
            "  implementation 'com.google.guava:guava:32.0'\n}\n",
            ("guava",),
            id="gradle-line-comment",
        ),
        pytest.param(
            "build.gradle",
            "dependencies {\n  /* testImplementation 'org.nose:nose:1.0'\n  */\n"
            "  implementation 'com.google.guava:guava:32.0'\n}\n",
            ("guava",),
            id="gradle-block-comment",
        ),
        pytest.param(
            "build.gradle",
            "repositories { maven { url 'https://repo.example.invalid/m2' } }\n"
            "dependencies {\n  implementation 'com.google.guava:guava:32.0'"
            "  // was 'org.nose:nose:1.0'\n}\n",
            ("guava",),
            id="gradle-slashes-inside-a-string",
        ),
        pytest.param(
            "pom.xml",
            "<project><dependencies>\n"
            "<!-- <dependency><artifactId>nose</artifactId></dependency> -->\n"
            "<dependency><artifactId>junit</artifactId></dependency>\n"
            "</dependencies></project>\n",
            ("junit",),
            id="pom-comment",
        ),
        pytest.param(
            "Gemfile",
            'gem "rails"\n=begin\ngem "nose"\n=end\ngem "rspec"\n',
            ("rails", "rspec"),
            id="gemfile-block-comment",
        ),
        pytest.param(
            "package.json",
            '{"name": "w", "dependencies": {"//": "pinned: see nose", "react": "^18"}}',
            ("react",),
            id="package-json-comment-key",
        ),
    ],
)
def test_a_comment_in_another_manifest_declares_no_name(
    tmp_path: Path, manifest: str, text: str, names: tuple[str, ...]
) -> None:
    root = _write(tmp_path, manifest, text)

    assert declared_dependency_names(root) == names


def test_npm_s_comment_key_is_no_runtime_dependency(tmp_path: Path) -> None:
    """``detect_declared_dependencies`` wrote ``//`` into CLAUDE.md's project-info line."""
    root = _write(
        tmp_path,
        "package.json",
        '{"name": "w", "dependencies": {"//": "pinned: see nose", "react": "^18"}}',
    )

    assert detect_declared_dependencies(root) == ("react",)
