# BDL-083 S4, BDL-UX #506, `beadloom-7dsh`.
#
# Measured on 2026-10-28 at `2f5ee3cd` over the monorepo fixture with a root pyproject.toml
# declaring `click`: a CLAUDE.md claiming `**Tests:** click` read
# `[ok] Test framework claim is declared by this project: click` and the run closed
# `14 check(s) clean`, because any dependency the project declares counted as a test
# framework. A claim now reads `ok` when it names a declared tool on the one list of test tools
# Beadloom knows, and a declared name that is not on the list is not verified.

@bead:beadloom-7dsh @node:doctor
Feature: doctor verifies a test framework claim by the test tools Beadloom knows

  Scenario: a test framework claim naming a declared dependency that is no known test tool is not verified
    Given the monorepo fixture whose root pyproject.toml declares "click", with CLAUDE.md claiming the test framework "click", indexed
    When beadloom doctor runs over the known test tools
    Then doctor's known test tool row reads "[info] Test framework claim 'click' names click, which this project declares and Beadloom does not know as a test framework — not verified."
    And the run closes with no warning and 1 info

  Scenario: a test framework claim naming a declared known test tool reads ok
    Given the monorepo fixture whose root pyproject.toml declares "click, pytest", with CLAUDE.md claiming the test framework "pytest", indexed
    When beadloom doctor runs over the known test tools
    Then doctor's known test tool row reads "[ok] Test framework claim is declared by this project: pytest"
    And the run closes clean

  Scenario: a test framework claim naming a known test tool beside another dependency names the known one
    Given the monorepo fixture whose root pyproject.toml declares "click, pytest", with CLAUDE.md claiming the test framework "pytest + click", indexed
    When beadloom doctor runs over the known test tools
    Then doctor's known test tool row reads "[ok] Test framework claim is declared by this project: pytest"

  Scenario: a test framework claim naming a tool the project does not declare keeps its warning
    Given the monorepo fixture whose root pyproject.toml declares "click, pytest", with CLAUDE.md claiming the test framework "jest", indexed
    When beadloom doctor runs over the known test tools
    Then doctor's known test tool row reads "[warn] Test framework claim names nothing this project declares: jest (declared: click, pytest)"
