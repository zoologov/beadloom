# BDL-083 S4, BDL-UX #475, `beadloom-8xcv`, closing `beadloom-xx30`.
#
# Measured on 2026-10-26 at `676f8c9f` over the monorepo fixture with a root pyproject.toml:
# a dependency array reading `"click",  # replaces 'nose'` made doctor read a `**Tests:** nose`
# claim as `[ok] Test framework claim is declared by this project: nose`, and the comment
# `# VitePress's own parser and markdown-it's port` between `click` and `rich` made
# `setup-rules --refresh` write `- **Stack:** Python — click, s, rich` into CLAUDE.md. Both
# readers of the arrays collected every quoted string, a quoted string inside a comment
# included. A comment now contributes no name to either reader.

@bead:beadloom-8xcv @node:agent-prime
Feature: a comment inside a dependency manifest declares no dependency

  Scenario: a test framework named only in a manifest comment is not declared
    Given the monorepo fixture whose dependency array reads "click" with the comment "# replaces 'nose'", and CLAUDE.md claiming "nose", indexed
    When beadloom doctor runs over the claim
    Then the test framework row reads "[warn] Test framework claim names nothing this project declares: nose (declared: click)"

  Scenario: a comment line with apostrophes adds no dependency to the project-info line
    Given the monorepo fixture whose dependency array reads "click" and "rich" with the comment line "# VitePress's own parser and markdown-it's port" between them, and CLAUDE.md claiming "pytest", indexed
    When beadloom setup-rules refreshes CLAUDE.md
    Then the project-info stack line reads "- **Stack:** Python — click, rich"
