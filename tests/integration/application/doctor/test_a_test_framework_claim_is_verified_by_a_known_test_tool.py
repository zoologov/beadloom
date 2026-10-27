"""Doctor verifies a test-framework claim by the test tools Beadloom knows (BDL-UX #506).

``beadloom-7dsh``. Measured on 2026-10-28 at ``2f5ee3cd``: over each of the seven dependency
manifests, a CLAUDE.md claiming a declared dependency that is no test tool (``click``,
``express``, ``serde``, ``cobra``, ``rails``, ``guava``) read
``[ok] Test framework claim is declared by this project: <name>``, because since #473 any
declared dependency counted as a test-framework name. The sub-check now reads the one list of
known test tools the CLAUDE.md renderer reads too: a declared tool on the list reads ``OK``, a
declared name not on it reads ``INFO … not verified``, and a name the project does not declare
keeps #473's warning.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_ROW = "agent_instructions_test_framework"

#: Each manifest, a text declaring a known test tool and a dependency that is none, and the
#: two names.
_MANIFESTS: dict[str, tuple[str, str, str]] = {
    "pyproject.toml": (
        '[project]\nname = "app"\nversion = "1.2.3"\ndependencies = ["click"]\n\n'
        '[project.optional-dependencies]\ndev = ["pytest"]\n',
        "pytest",
        "click",
    ),
    "package.json": (
        '{"name": "web", "dependencies": {"express": "^4"}, "devDependencies": {"jest": "^29"}}\n',
        "jest",
        "express",
    ),
    "Cargo.toml": (
        '[package]\nname = "app"\nversion = "0.1.0"\n\n[dependencies]\nserde = "1"\n\n'
        '[dev-dependencies]\nrstest = "0.18"\n',
        "rstest",
        "serde",
    ),
    "go.mod": (
        "module example.com/app\n\ngo 1.22\n\nrequire (\n\tgithub.com/spf13/cobra v1.8.0\n"
        "\tgithub.com/stretchr/testify v1.9.0\n)\n",
        "testify",
        "cobra",
    ),
    "Gemfile": ('source "https://rubygems.org"\n\ngem "rails"\ngem "rspec"\n', "rspec", "rails"),
    "build.gradle": (
        "dependencies {\n    implementation 'com.google.guava:guava:33.0.0-jre'\n"
        "    testImplementation 'org.junit.jupiter:junit-jupiter:5.10.0'\n}\n",
        "junit-jupiter",
        "guava",
    ),
    "pom.xml": (
        "<project>\n  <dependencies>\n"
        "    <dependency><groupId>com.google.guava</groupId>"
        "<artifactId>guava</artifactId></dependency>\n"
        "    <dependency><groupId>org.junit.jupiter</groupId>"
        "<artifactId>junit-jupiter</artifactId></dependency>\n"
        "  </dependencies>\n</project>\n",
        "junit-jupiter",
        "guava",
    ),
}

_EVERY_MANIFEST = pytest.mark.parametrize("manifest", sorted(_MANIFESTS))


def _rows(root: Path, manifest: str, claim: str | None) -> list[Check]:
    text, _known, _unknown = _MANIFESTS[manifest]
    (root / manifest).write_text(text, encoding="utf-8")
    (root / ".claude").mkdir()
    tests = f"- **Tests:** {claim}\n" if claim is not None else ""
    (root / ".claude" / "CLAUDE.md").write_text(f"# Instructions\n\n{tests}", encoding="utf-8")
    return [c for c in _check_agent_instructions(root) if c.name == _ROW]


@_EVERY_MANIFEST
def test_a_declared_known_test_tool_reads_ok(tmp_path: Path, manifest: str) -> None:
    known = _MANIFESTS[manifest][1]

    rows = _rows(tmp_path, manifest, known)

    assert [(r.severity, r.description) for r in rows] == [
        (Severity.OK, f"Test framework claim is declared by this project: {known}")
    ]


@_EVERY_MANIFEST
def test_a_declared_dependency_that_is_no_known_test_tool_is_not_verified(
    tmp_path: Path, manifest: str
) -> None:
    """The measured defect, over each manifest: the declared non-test name read ``OK``."""
    unknown = _MANIFESTS[manifest][2]

    rows = _rows(tmp_path, manifest, unknown)

    assert [(r.severity, r.description) for r in rows] == [
        (
            Severity.INFO,
            f"Test framework claim {unknown!r} names {unknown}, which this project declares "
            "and Beadloom does not know as a test framework — not verified.",
        )
    ]


@_EVERY_MANIFEST
def test_an_undeclared_tool_keeps_its_warning(tmp_path: Path, manifest: str) -> None:
    _text, known, unknown = _MANIFESTS[manifest]
    undeclared = "jest" if known == "pytest" else "pytest"

    rows = _rows(tmp_path, manifest, undeclared)

    declared = ", ".join(sorted([known, unknown]))
    assert [(r.severity, r.description) for r in rows] == [
        (
            Severity.WARNING,
            f"Test framework claim names nothing this project declares: {undeclared} "
            f"(declared: {declared})",
        )
    ]


@_EVERY_MANIFEST
def test_no_claim_has_no_row(tmp_path: Path, manifest: str) -> None:
    assert _rows(tmp_path, manifest, None) == []


def test_the_measured_manifest_claiming_click_is_not_verified(tmp_path: Path) -> None:
    """``geso``'s call 3: ``**Tests:** click`` over a pyproject declaring only click."""
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "app"\ndependencies = ["click"]\n', encoding="utf-8"
    )
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "CLAUDE.md").write_text("- **Tests:** click\n", encoding="utf-8")

    (row,) = [c for c in _check_agent_instructions(tmp_path) if c.name == _ROW]

    assert row.severity is Severity.INFO
    assert row.description == (
        "Test framework claim 'click' names click, which this project declares and Beadloom "
        "does not know as a test framework — not verified."
    )


def test_the_ok_row_names_only_the_known_tools_the_claim_holds(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "app"\ndependencies = ["click", "pytest", "pytest-cov"]\n',
        encoding="utf-8",
    )
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "CLAUDE.md").write_text(
        "- **Tests:** pytest + pytest-cov, driven by click\n", encoding="utf-8"
    )

    (row,) = [c for c in _check_agent_instructions(tmp_path) if c.name == _ROW]

    assert (row.severity, row.description) == (
        Severity.OK,
        "Test framework claim is declared by this project: pytest, pytest-cov",
    )


def test_two_declared_names_that_are_no_test_tools_are_named_together(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(
        '{"dependencies": {"express": "^4", "lodash": "^4"}}', encoding="utf-8"
    )
    (tmp_path / ".claude").mkdir()
    (tmp_path / ".claude" / "CLAUDE.md").write_text(
        "- **Tests:** express and lodash\n", encoding="utf-8"
    )

    (row,) = [c for c in _check_agent_instructions(tmp_path) if c.name == _ROW]

    assert (row.severity, row.description) == (
        Severity.INFO,
        "Test framework claim 'express and lodash' names express, lodash, which this project "
        "declares and Beadloom does not know as test frameworks — not verified.",
    )
