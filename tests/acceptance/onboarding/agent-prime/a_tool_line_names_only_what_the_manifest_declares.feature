# BDL-083 S4, BDL-UX #476, `beadloom-cjwe`.
#
# Measured on 2026-10-27 at `91843ae1` over the monorepo fixture: `setup-rules --refresh`
# wrote `- **Tests:** pytest` into the project-info region over a go.mod whose only `pytest`
# is the module `example.com/pytest-shim` it excludes, and over a pyproject.toml whose only
# `pytest` is in a comment. The renderer looked for the tool's name as a substring of the
# manifests' text. Doctor then read the line as a claim and warned that it names nothing the
# project declares. A tool line is now written from the names the project declares, read by
# the reader doctor uses.

@bead:beadloom-cjwe @node:agent-prime
Feature: a tool line in CLAUDE.md names only what the manifest declares

  Scenario: a go.mod excluding a module named after pytest gets no tests line
    Given the monorepo fixture with a go.mod that requires "real" and excludes "pytest-shim", the stack "typescript", indexed
    When beadloom setup-rules refreshes CLAUDE.md and doctor runs
    Then the project-info region reads "- **Stack:** TypeScript"
    And doctor has no test framework row

  Scenario: a pyproject naming pytest only in a comment gets no tests line
    Given the monorepo fixture with a pyproject.toml declaring "click" and naming "pytest" in a comment, the stack "python", indexed
    When beadloom setup-rules refreshes CLAUDE.md and doctor runs
    Then the project-info region reads "- **Stack:** Python — click / - **Current version:** 1.2.3"
    And doctor has no test framework row

  Scenario: a pyproject declaring pytest keeps its tests line
    Given the monorepo fixture with a pyproject.toml declaring "pytest>=8", the stack "python", indexed
    When beadloom setup-rules refreshes CLAUDE.md and doctor runs
    Then the project-info region reads "- **Stack:** Python — pytest / - **Tests:** pytest / - **Current version:** 1.2.3"
    And doctor's test framework row reads "[ok] Test framework claim is declared by this project: pytest"
