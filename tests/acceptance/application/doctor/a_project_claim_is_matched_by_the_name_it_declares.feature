# BDL-083 S4, BDL-UX #473, `beadloom-geso`.
#
# Measured on 2026-10-26 at `401bb164` over the monorepo fixture with instruction files: a
# CLAUDE.md claiming `jest for this project` over a pyproject that declares only pytest read
# `[ok] Test framework claim is declared by this project: jest for this project`, because the
# word `project` occurs in `[project]`. A claim is now matched by a name the project declares
# occurring in it as a whole word, never by a word of the claim found somewhere in a manifest.

@bead:beadloom-geso @node:doctor
Feature: doctor matches a project claim by the name the project declares

  Scenario: a test framework claim that names no declared dependency is a warning naming both
    Given the monorepo fixture declaring pytest and the python stack, with CLAUDE.md claiming "Rust, not python" and "jest for this project", indexed
    When beadloom doctor runs over the claims
    Then the test framework row is a warning naming "jest for this project" and pytest
    And the stack row reads "[ok] Stack claim covers the declared stack: python."
    And the closing line counts 1 warning

  Scenario: a stack claim that holds the declared name inside another word is a warning
    Given the monorepo fixture declaring pytest and the python stack, with CLAUDE.md claiming "Rust with pythonic bindings" and "pytest", indexed
    When beadloom doctor runs over the claims
    Then the stack row is a warning naming python and "Rust with pythonic bindings"
    And the test framework row reads "[ok] Test framework claim is declared by this project: pytest"

  Scenario: a claim naming the declared facts reads ok and names them
    Given the monorepo fixture declaring pytest and the python stack, with CLAUDE.md claiming "Python" and "pytest", indexed
    When beadloom doctor runs over the claims
    Then the stack row reads "[ok] Stack claim covers the declared stack: python."
    And the test framework row reads "[ok] Test framework claim is declared by this project: pytest"
    And the closing line counts no warning
