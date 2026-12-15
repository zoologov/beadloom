# BDL-083 S4, BDL-UX #480, `beadloom-jdin`.
#
# Measured on 2026-10-27 at `9823dd97` over the monorepo fixture: a Cargo.toml whose
# dev-dependencies header is written `  [dev-dependencies]`, with `**Tests:** proptest` in
# CLAUDE.md, made doctor read `[warn] Test framework claim names nothing this project
# declares: proptest (declared: no dependency)`; a pyproject.toml whose group header is
# written `  [project.optional-dependencies]` read the same over a `pytest` claim; and a
# pyproject.toml whose `[project]` header is indented made `setup-rules --refresh` write
# `- **Stack:** Python` with no dependency and no version bullet. TOML ignores the whitespace
# before a header, so each manifest is valid and declares the names; the reader looked for a
# header at the start of its line only.

@bead:beadloom-jdin @node:agent-prime
Feature: a TOML table header written after indentation is read

  Scenario: a test framework declared under an indented Cargo header is declared
    Given the monorepo fixture with a "Cargo.toml" whose only dependency "proptest" sits under the header "  [dev-dependencies]", the stack "rust" and CLAUDE.md claiming "proptest", indexed
    When beadloom doctor runs over the indented manifest
    Then the indented manifest's test framework row reads "[ok] Test framework claim is declared by this project: proptest"

  Scenario: a test framework declared under an indented optional group is declared
    Given the monorepo fixture with a "pyproject.toml" whose only dependency "pytest" sits under the header "  [project.optional-dependencies]", the stack "python" and CLAUDE.md claiming "pytest", indexed
    When beadloom doctor runs over the indented manifest
    Then the indented manifest's test framework row reads "[ok] Test framework claim is declared by this project: pytest"

  Scenario: an indented project table reaches the project-info line
    Given the monorepo fixture with a "pyproject.toml" whose table "  [project]" declares "click" and "rich" at version "1.2.3", the stack "python" and CLAUDE.md claiming "pytest", indexed
    When beadloom setup-rules refreshes CLAUDE.md over the indented manifest
    Then the project-info region holds "- **Stack:** Python — click, rich" and "- **Current version:** 1.2.3"
