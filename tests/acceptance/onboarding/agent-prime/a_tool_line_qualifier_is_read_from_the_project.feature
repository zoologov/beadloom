# BDL-083 S4, BDL-UX #488, `beadloom-b0jl`.
#
# Measured on 2026-10-27 at `0b30d7f9` over the monorepo fixture: a pyproject.toml declaring
# `ruff` and `mypy` in a dev group, with `[tool.mypy] strict = false`, got
# `- **Linter/formatter:** ruff (lint + format)` and `- **Type checking:** mypy --strict`
# from `setup-rules --refresh`. The two qualifiers were Beadloom's own toolchain, written for
# every project that declares the tool. A qualifier word is now written only when the
# project's own configuration of the tool says it, and dropped when it does not.

@bead:beadloom-b0jl @node:agent-prime
Feature: a tool line's qualifier in CLAUDE.md is one the project configures

  Scenario: a project whose mypy is not strict and whose ruff is not configured gets the bare tool names
    Given the monorepo fixture with a pyproject.toml declaring "click", "ruff" and "mypy", configured by "[tool.mypy] strict = false", indexed
    When beadloom setup-rules refreshes CLAUDE.md and doctor runs over the configured project
    Then the configured project's region reads "- **Stack:** Python — click / - **Linter/formatter:** ruff / - **Type checking:** mypy / - **Current version:** 1.2.3"
    And doctor closes clean over the configured project

  Scenario: a project configuring ruff's linter and formatter and mypy's strict mode keeps both qualifiers
    Given the monorepo fixture with a pyproject.toml declaring "click", "ruff" and "mypy", configured by "[tool.ruff.lint], [tool.ruff.format] and [tool.mypy] strict = true", indexed
    When beadloom setup-rules refreshes CLAUDE.md and doctor runs over the configured project
    Then the configured project's region reads "- **Stack:** Python — click / - **Linter/formatter:** ruff (lint + format) / - **Type checking:** mypy --strict / - **Current version:** 1.2.3"
    And doctor closes clean over the configured project

  Scenario: a project configuring only ruff's linter gets the lint qualifier alone
    Given the monorepo fixture with a pyproject.toml declaring "click", "ruff" and "mypy", configured by "[tool.ruff.lint]", indexed
    When beadloom setup-rules refreshes CLAUDE.md and doctor runs over the configured project
    Then the configured project's region reads "- **Stack:** Python — click / - **Linter/formatter:** ruff (lint) / - **Type checking:** mypy / - **Current version:** 1.2.3"
    And doctor closes clean over the configured project

  Scenario: a project whose pre-commit hooks format with ruff and run mypy strict gets those qualifiers
    Given the monorepo fixture with a pyproject.toml declaring "click", "ruff" and "mypy", configured by "a ruff-format hook and a mypy hook with --strict", indexed
    When beadloom setup-rules refreshes CLAUDE.md and doctor runs over the configured project
    Then the configured project's region reads "- **Stack:** Python — click / - **Linter/formatter:** ruff (format) / - **Type checking:** mypy --strict / - **Current version:** 1.2.3"
    And doctor closes clean over the configured project
