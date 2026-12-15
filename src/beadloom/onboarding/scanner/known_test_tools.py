"""The test tools Beadloom knows by name: one list, read by the CLAUDE.md renderer and doctor.

A manifest says which dependencies a project declares and never which of them it tests with.
This list is how Beadloom tells the two apart, and it is written once: the project-info
region's ``**Tests:**`` line names the known tools the project declares, and doctor's
test-framework sub-check reads a claim ``OK`` only when it names one of them. Until BDL-UX #506
(``beadloom-7dsh``) the list existed on the renderer's side only, as the one name ``pytest``
and its plugin ``pytest-cov``, while doctor counted any declared dependency as a test
framework: ``**Tests:** click`` over a manifest declaring click read ``OK``.

A tool is known by the name a manifest declares it under, compared as Python's packaging
compares distribution names (:func:`comparable_name`). The ecosystem says which manifests the
tool's own ecosystem declares it in; the match is by name alone, so a tool declared in another
manifest is still the tool. A runner built into a language (``unittest``, ``go test``,
``cargo test``) is declared by no manifest and is not on the list.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable


@dataclass(frozen=True)
class KnownTestTool:
    """A test tool, by the name a manifest declares it under.

    ``plugin_of`` names the framework a plugin runs inside. The tests line writes a plugin
    after its framework and never alone: a project declaring ``pytest-cov`` without ``pytest``
    names no framework it tests with.
    """

    name: str
    ecosystem: str
    plugin_of: str | None = None


_PYTHON = "Python"
_JAVASCRIPT = "JavaScript"
_RUST = "Rust"
_GO = "Go"
_RUBY = "Ruby"
_JVM = "JVM"

#: Every test tool Beadloom knows, grouped by ecosystem in the order the dependency reader
#: reads the manifests. The agent-prime SPEC enumerates the same rows, with where each comes
#: from, and a test holds the two together.
KNOWN_TEST_TOOLS: tuple[KnownTestTool, ...] = (
    KnownTestTool("pytest", _PYTHON),
    KnownTestTool("pytest-cov", _PYTHON, plugin_of="pytest"),
    KnownTestTool("hypothesis", _PYTHON),
    KnownTestTool("nose", _PYTHON),
    KnownTestTool("nose2", _PYTHON),
    KnownTestTool("behave", _PYTHON),
    KnownTestTool("jest", _JAVASCRIPT),
    KnownTestTool("vitest", _JAVASCRIPT),
    KnownTestTool("mocha", _JAVASCRIPT),
    KnownTestTool("jasmine", _JAVASCRIPT),
    KnownTestTool("ava", _JAVASCRIPT),
    KnownTestTool("cypress", _JAVASCRIPT),
    KnownTestTool("@playwright/test", _JAVASCRIPT),
    KnownTestTool("rstest", _RUST),
    KnownTestTool("proptest", _RUST),
    KnownTestTool("testify", _GO),
    KnownTestTool("ginkgo", _GO),
    KnownTestTool("rspec", _RUBY),
    KnownTestTool("rspec-rails", _RUBY),
    KnownTestTool("minitest", _RUBY),
    KnownTestTool("cucumber", _RUBY),
    KnownTestTool("junit", _JVM),
    KnownTestTool("junit-jupiter", _JVM),
    KnownTestTool("junit-jupiter-api", _JVM),
    KnownTestTool("testng", _JVM),
    KnownTestTool("spock-core", _JVM),
)

#: A run of the characters Python's packaging treats as one separator in a distribution name.
_NAME_SEPARATORS_RE = re.compile(r"[-_.]+")


def comparable_name(name: str) -> str:
    """*name* as PEP 503 compares distribution names: lower case, one ``-`` per separator run."""
    return _NAME_SEPARATORS_RE.sub("-", name).lower()


_BY_NAME: dict[str, KnownTestTool] = {comparable_name(t.name): t for t in KNOWN_TEST_TOOLS}


def known_test_tool(name: str) -> KnownTestTool | None:
    """The known test tool a declared *name* is, or ``None`` when Beadloom does not know it."""
    return _BY_NAME.get(comparable_name(name))


def declared_test_tools(names: Iterable[str]) -> tuple[KnownTestTool, ...]:
    """The known test tools among the declared *names*, in the list's order, once each."""
    declared = {comparable_name(name) for name in names}
    return tuple(t for t in KNOWN_TEST_TOOLS if t.name in declared)
