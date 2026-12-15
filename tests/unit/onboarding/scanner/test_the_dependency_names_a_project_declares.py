"""The dependency names a project's manifests declare, in every group (BDL-UX #473).

``beadloom-geso``. Doctor's test-framework sub-check used to look for each word of the claim
as a substring of the concatenated manifests, so ``jest for this project`` matched the
``[project]`` table header. It now asks which names the project DECLARES and looks for those
in the claim. These tests pin what counts as a declared name: a dependency in any group of
the seven manifests the reader reads, and nothing else a manifest holds — not a
table header, not the project's own name, not an interpreter constraint.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner.project_facts import declared_dependency_names

if TYPE_CHECKING:
    from pathlib import Path


def _write(root: Path, name: str, text: str) -> Path:
    (root / name).write_text(text, encoding="utf-8")
    return root


def test_no_manifest_is_unknown_not_an_empty_declaration(tmp_path: Path) -> None:
    assert declared_dependency_names(tmp_path) is None


def test_a_manifest_that_declares_nothing_is_an_empty_declaration(tmp_path: Path) -> None:
    _write(tmp_path, "pyproject.toml", '[project]\nname = "metrics-desk"\nversion = "1.2.3"\n')

    assert declared_dependency_names(tmp_path) == ()


def test_the_project_table_s_words_are_not_dependency_names(tmp_path: Path) -> None:
    """The #473 fixture: ``project`` occurs in ``[project]`` and is no dependency."""
    _write(
        tmp_path,
        "pyproject.toml",
        '[project]\nname = "metrics-desk"\nversion = "1.2.3"\ndependencies = ["pytest>=8"]\n',
    )

    assert declared_dependency_names(tmp_path) == ("pytest",)


def test_every_pyproject_group_declares_names(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "pyproject.toml",
        "[project]\n"
        'name = "svc"\n'
        'keywords = ["testing"]\n'
        'dependencies = [\n  "click>=8",\n  "rich[jupyter] ; python_version > \'3.10\'",\n]\n\n'
        "[project.optional-dependencies]\n"
        'dev = ["pytest>=8", "pytest-cov"]\n\n'
        "[dependency-groups]\n"
        'lint = ["ruff", {include-group = "typing"}]\n'
        'typing = ["mypy"]\n\n'
        "[tool.uv]\n"
        'dev-dependencies = ["hypothesis"]\n',
    )

    assert declared_dependency_names(tmp_path) == (
        "click",
        "hypothesis",
        "mypy",
        "pytest",
        "pytest-cov",
        "rich",
        "ruff",
    )


def test_poetry_tables_declare_names_and_the_interpreter_is_none(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "pyproject.toml",
        "[tool.poetry]\n"
        'name = "warehouse"\n\n'
        "[tool.poetry.dependencies]\n"
        'python = "^3.10"\n'
        'requests = "^2.31"\n\n'
        "[tool.poetry.group.test.dependencies]\n"
        'pytest = "^8"\n',
    )

    assert declared_dependency_names(tmp_path) == ("pytest", "requests")


def test_package_json_declares_every_dependency_kind(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "package.json",
        json.dumps(
            {
                "name": "orders-web",
                "scripts": {"test": "vitest"},
                "dependencies": {"vue": "^3"},
                "devDependencies": {"vitest": "^1", "@vue/test-utils": "^2"},
                "peerDependencies": {"pinia": "^2"},
                "optionalDependencies": {"fsevents": "^2"},
            }
        ),
    )

    assert declared_dependency_names(tmp_path) == (
        "@vue/test-utils",
        "fsevents",
        "pinia",
        "vitest",
        "vue",
    )


def test_cargo_dependency_tables_declare_names(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "Cargo.toml",
        '[package]\nname = "ledger-core"\nversion = "1.2.3"\n\n'
        '[dependencies]\nserde = "1"\n\n'
        '[dev-dependencies]\nproptest = "1"\n\n'
        "[target.'cfg(unix)'.dependencies]\nlibc = \"0.2\"\n\n"
        '[dependencies.tokio]\nversion = "1"\n',
    )

    assert declared_dependency_names(tmp_path) == ("libc", "proptest", "serde", "tokio")


def test_go_mod_requires_declare_the_module_s_last_name(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "go.mod",
        "module example.com/ledger\n\ngo 1.22\n\n"
        "require github.com/stretchr/testify v1.9.0\n\n"
        "require (\n\tgithub.com/onsi/ginkgo/v2 v2.17.0\n"
        "\tgolang.org/x/sync v0.7.0 // indirect\n)\n",
    )

    assert declared_dependency_names(tmp_path) == ("ginkgo", "sync", "testify")


def test_a_gemfile_declares_its_gems(tmp_path: Path) -> None:
    _write(
        tmp_path, "Gemfile", "source 'https://rubygems.org'\ngem 'rails'\ngem \"rspec\", '~> 3'\n"
    )

    assert declared_dependency_names(tmp_path) == ("rails", "rspec")


def test_a_gemfile_heredoc_declares_no_gem(tmp_path: Path) -> None:
    """The #531 fixture: a heredoc body is data, even when its text starts with ``gem``."""
    _write(
        tmp_path,
        "Gemfile",
        'source "https://rubygems.org"\ngem "rails"\nnotes = <<~RUBY\n  gem "rspec"\nRUBY\n',
    )

    assert declared_dependency_names(tmp_path) == ("rails",)


@pytest.mark.parametrize("quote", ['"', "'", "`"])
@pytest.mark.parametrize("operator", ["<<", "<<-", "<<~"])
@pytest.mark.parametrize("delimiter", ["RUBY-1", "1", "A B", "#", "A.B+?[]", "λ中", "", "A "])
def test_quoted_heredoc_uses_the_literal_delimiter(
    tmp_path: Path, operator: str, quote: str, delimiter: str
) -> None:
    indent = "" if operator == "<<" else "  "
    _write(
        tmp_path,
        "Gemfile",
        f'gem "rails"\nnotes = {operator}{quote}{delimiter}{quote}\n'
        f'  gem "rspec"\n{indent}{delimiter}\ngem "rack"\n',
    )
    assert declared_dependency_names(tmp_path) == ("rack", "rails")


def test_a_quoted_terminator_must_occupy_the_whole_line(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "Gemfile",
        'notes = <<"END-1"\n  END-1\nEND-1 \ngem "rspec"\nEND-1\ngem "rack"\n',
    )
    assert declared_dependency_names(tmp_path) == ("rack",)


def test_a_quoted_opener_in_text_or_a_comment_keeps_real_declarations(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "Gemfile",
        """# example <<"DOC-1"
gem "rails"
DOC-1
example = '<<"DOC-2"'
gem "rack"
DOC-2
""",
    )
    assert declared_dependency_names(tmp_path) == ("rack", "rails")


def test_array_append_without_a_terminator_does_not_consume_the_file(tmp_path: Path) -> None:
    _write(tmp_path, "Gemfile", 'names = []\nnames <<"ITEM-1"\ngem "rack"\n')
    assert declared_dependency_names(tmp_path) == ("rack",)


def test_comment_marker_in_a_heredoc_does_not_start_a_block(tmp_path: Path) -> None:
    _write(tmp_path, "Gemfile", 'notes = <<"A-1"\n=begin\ngem "rspec"\nA-1\ngem "rack"\n')
    assert declared_dependency_names(tmp_path) == ("rack",)


def test_heredoc_bodies_follow_the_order_of_the_openers(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "Gemfile",
        'notes = [<<"A-1", <<~"B B"]\ngem "rspec"\nA-1\ngem "minitest"\n  B B\ngem "rack"\n',
    )
    assert declared_dependency_names(tmp_path) == ("rack",)


@pytest.mark.parametrize(
    "separator", ["\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029", "\r"]
)
@pytest.mark.parametrize("position", ["body", "label"])
def test_heredoc_boundaries_use_physical_lines(
    tmp_path: Path, separator: str, position: str
) -> None:
    label = f"RUBY{separator}1" if position == "label" else "RUBY"
    text = (
        f'gem "rails"\nnotes = <<~"{label}"\ntext{separator}RUBY\n'
        f'  gem "rspec"\n{label}\ngem "rack"\n'
    )
    (tmp_path / "Gemfile").write_bytes(text.encode())
    assert declared_dependency_names(tmp_path) == ("rack", "rails")


@pytest.mark.parametrize(
    "opener",
    [
        '''notes = "#{<<~'RUBY'}"''',
        'notes = `#{<<"RUBY"}`',
        'notes = "#{call({key: <<-RUBY})}"',
        'notes = "#{call("#{<<RUBY}")}"',
    ],
)
def test_a_heredoc_can_start_in_an_interpolated_expression(tmp_path: Path, opener: str) -> None:
    text = f'{opener}\r\ngem "rspec"\r\nRUBY\r\ngem "rack"\r\n'
    (tmp_path / "Gemfile").write_bytes(text.encode())
    assert declared_dependency_names(tmp_path) == ("rack",)


@pytest.mark.parametrize("example", ["'#{<<RUBY}'", r'"\#{<<RUBY}"', r'`\#{<<RUBY}`'])
def test_literal_interpolation_examples_cannot_open_heredocs(tmp_path: Path, example: str) -> None:
    _write(tmp_path, "Gemfile", f'notes = {example}\ngem "rack"\nRUBY\n')
    assert declared_dependency_names(tmp_path) == ("rack",)


def test_pom_cdata_declares_no_dependency(tmp_path: Path) -> None:
    """The #531 fixture: markup inside CDATA is text, beside a real junit declaration."""
    _write(
        tmp_path,
        "pom.xml",
        '<project xmlns="http://maven.apache.org/POM/4.0.0"><dependencies>'
        "<dependency><groupId>junit</groupId><artifactId>junit</artifactId></dependency>"
        "<![CDATA[<dependency><groupId>org.testng</groupId><artifactId>testng</artifactId>"
        "</dependency>]]></dependencies></project>\n",
    )

    assert declared_dependency_names(tmp_path) == ("junit",)


def test_jvm_manifests_declare_their_artifacts(tmp_path: Path) -> None:
    _write(
        tmp_path,
        "build.gradle",
        "dependencies {\n"
        "    testImplementation 'org.junit.jupiter:junit-jupiter:5.10.0'\n"
        '    implementation "com.google.guava:guava:33.0.0-jre"\n'
        "}\n",
    )
    _write(
        tmp_path,
        "pom.xml",
        "<project>\n  <artifactId>ledger</artifactId>\n  <dependencies>\n"
        "    <dependency>\n      <groupId>org.testng</groupId>\n"
        "      <artifactId>testng</artifactId>\n    </dependency>\n"
        "  </dependencies>\n</project>\n",
    )

    assert declared_dependency_names(tmp_path) == ("guava", "junit-jupiter", "testng")
