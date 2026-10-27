"""The one list of test tools Beadloom knows, and the CLAUDE.md tests line it writes (#506).

``beadloom-7dsh``. Until BDL-UX #506 a list of known test tools existed on one surface only:
the CLAUDE.md renderer wrote ``**Tests:**`` for ``pytest`` (with ``+ pytest-cov``) and for no
other name, while doctor's test-framework sub-check counted any declared dependency as a test
framework, so ``**Tests:** click`` over a manifest declaring click read ``OK`` (measured on
2026-10-28 at ``2f5ee3cd``). Both now read :data:`KNOWN_TEST_TOOLS`, written once, and the
agent-prime SPEC enumerates it; the last test here holds the two together.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner import _render_project_info_section
from beadloom.onboarding.scanner.known_test_tools import (
    KNOWN_TEST_TOOLS,
    comparable_name,
    declared_test_tools,
    known_test_tool,
)
from tests.support.repository_root import REPO_ROOT

if TYPE_CHECKING:
    from pathlib import Path

#: The ecosystem of each of the seven dependency manifests ``declared_dependency_names`` reads.
_ECOSYSTEM_OF_MANIFEST = {
    "pyproject.toml": "Python",
    "package.json": "JavaScript",
    "Cargo.toml": "Rust",
    "go.mod": "Go",
    "Gemfile": "Ruby",
    "build.gradle": "JVM",
    "pom.xml": "JVM",
}

_SPEC = REPO_ROOT / "docs" / "domains" / "onboarding" / "features" / "agent-prime" / "SPEC.md"

#: A row of the SPEC's table of known test tools: the name, its ecosystem, the framework a
#: plugin runs inside or a dash.
_SPEC_ROW_RE = re.compile(
    r"^\| `(?P<name>[^`]+)` \| (?P<ecosystem>[^|]+?) \| (?P<plugin>[^|]+?) \|"
)
_NO_FRAMEWORK = "—"


# ---------------------------------------------------------------------------
# The list
# ---------------------------------------------------------------------------


def test_every_name_is_written_as_it_is_compared() -> None:
    assert [t.name for t in KNOWN_TEST_TOOLS] == [
        comparable_name(t.name) for t in KNOWN_TEST_TOOLS
    ]


def test_every_name_is_listed_once() -> None:
    names = [t.name for t in KNOWN_TEST_TOOLS]

    assert len(names) == len(set(names))


def test_every_plugin_runs_inside_a_framework_on_the_list() -> None:
    frameworks = {t.name for t in KNOWN_TEST_TOOLS if t.plugin_of is None}

    assert {t.plugin_of for t in KNOWN_TEST_TOOLS if t.plugin_of is not None} <= frameworks


def test_every_ecosystem_of_the_seven_manifests_has_a_tool() -> None:
    assert set(_ECOSYSTEM_OF_MANIFEST.values()) == {t.ecosystem for t in KNOWN_TEST_TOOLS}


def test_the_renderer_s_names_before_506_stay_on_the_list() -> None:
    assert known_test_tool("pytest") is not None
    cov = known_test_tool("pytest-cov")
    assert cov is not None
    assert cov.plugin_of == "pytest"


@pytest.mark.parametrize("name", ["PyTest", "pytest", "Pytest_Cov", "pytest.cov", "JEST"])
def test_a_name_is_known_as_a_distribution_name_is_compared(name: str) -> None:
    assert known_test_tool(name) is not None


@pytest.mark.parametrize(
    "name", ["click", "express", "pytest-shim", "pytest-bdd", "mutmut", "unittest", "tox"]
)
def test_a_name_off_the_list_is_not_known(name: str) -> None:
    assert known_test_tool(name) is None


def test_the_declared_known_tools_come_in_the_list_s_order() -> None:
    tools = declared_test_tools(["click", "jest", "pytest-cov", "PyTest", "express"])

    assert [t.name for t in tools] == ["pytest", "pytest-cov", "jest"]


def test_the_agent_prime_spec_enumerates_the_list() -> None:
    rows = [
        (match["name"], match["ecosystem"], match["plugin"])
        for line in _SPEC.read_text(encoding="utf-8").splitlines()
        if (match := _SPEC_ROW_RE.match(line)) is not None
        and match["ecosystem"] in _ECOSYSTEM_OF_MANIFEST.values()
    ]

    assert rows == [
        (t.name, t.ecosystem, f"`{t.plugin_of}`" if t.plugin_of else _NO_FRAMEWORK)
        for t in KNOWN_TEST_TOOLS
    ]


# ---------------------------------------------------------------------------
# The tests line the renderer writes from the list
# ---------------------------------------------------------------------------


def _tests_lines(root: Path) -> list[str]:
    return [
        line
        for line in _render_project_info_section(root).splitlines()
        if line.startswith("- **Tests:**")
    ]


@pytest.mark.parametrize(
    ("file", "text", "line"),
    [
        (
            "pyproject.toml",
            '[project]\nname = "app"\ndependencies = ["click", "pytest", "pytest-cov"]\n',
            "- **Tests:** pytest + pytest-cov",
        ),
        (
            "package.json",
            '{"dependencies": {"express": "^4"}, "devDependencies": {"vitest": "^1"}}\n',
            "- **Tests:** vitest",
        ),
        (
            "Cargo.toml",
            '[package]\nname = "app"\n\n[dependencies]\nserde = "1"\n\n'
            '[dev-dependencies]\nrstest = "0.18"\n',
            "- **Tests:** rstest",
        ),
        (
            "go.mod",
            "module example.com/app\n\ngo 1.22\n\nrequire github.com/onsi/ginkgo/v2 v2.13.0\n",
            "- **Tests:** ginkgo",
        ),
        ("Gemfile", 'gem "rails"\ngem "rspec"\n', "- **Tests:** rspec"),
        (
            "build.gradle",
            "dependencies {\n    testImplementation 'org.testng:testng:7.8.0'\n}\n",
            "- **Tests:** testng",
        ),
        (
            "pom.xml",
            "<project><dependencies><dependency><groupId>junit</groupId>"
            "<artifactId>junit</artifactId></dependency></dependencies></project>\n",
            "- **Tests:** junit",
        ),
    ],
)
def test_a_known_tool_of_each_manifest_writes_the_tests_line(
    tmp_path: Path, file: str, text: str, line: str
) -> None:
    (tmp_path / file).write_text(text, encoding="utf-8")

    assert _tests_lines(tmp_path) == [line]


def test_two_frameworks_are_named_in_the_list_s_order(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(
        '{"devDependencies": {"vitest": "^1", "@playwright/test": "^1", "jest": "^29"}}\n',
        encoding="utf-8",
    )

    assert _tests_lines(tmp_path) == ["- **Tests:** jest, vitest, @playwright/test"]


def test_a_plugin_is_written_after_its_framework_beside_another_framework(
    tmp_path: Path,
) -> None:
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "app"\ndependencies = ["hypothesis", "pytest-cov", "pytest"]\n',
        encoding="utf-8",
    )

    assert _tests_lines(tmp_path) == ["- **Tests:** pytest + pytest-cov, hypothesis"]


@pytest.mark.parametrize("names", [["click"], ["pytest-cov"], ["pytest-bdd", "tox"]])
def test_no_known_framework_writes_no_tests_line(tmp_path: Path, names: list[str]) -> None:
    listed = ", ".join(f'"{name}"' for name in names)
    (tmp_path / "pyproject.toml").write_text(
        f'[project]\nname = "app"\ndependencies = [{listed}]\n', encoding="utf-8"
    )

    assert _tests_lines(tmp_path) == []
