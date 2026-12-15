# BDL-083 S4, BDL-UX #490, `beadloom-w2dq`.
#
# Measured on 2026-10-28 at `599c4980`: `setup-agentic-flow` over a Python project whose
# pyproject.toml declares nothing but its `[project]` table wrote `uv run pytest`,
# `uv run ruff check src/ tests/` and `uv run mypy src/` into the STACK section of CLAUDE.md
# and of the Cursor core rule, while the project-info region of the same file read
# `- **Stack:** Python` alone. Those commands were fixed text, outside every auto-region, so no
# later manifest edit could reach them either. They are now the `stack-commands` region,
# rendered from the reading the project-info tool lines take and refreshed with them.

@bead:beadloom-w2dq @node:agent-prime
Feature: the STACK section's commands are the ones the project declares

  Scenario: a Python project declaring nothing but its project table is given no tool command
    Given a Python project for Claude and Cursor whose pyproject.toml declares "nothing"
    When beadloom setup-agentic-flow composes the project's flow
    Then the stack commands of both composed cores read "# no test command: pytest is not among the names Beadloom read from the project's manifests / # no lint command: ruff is not among the names Beadloom read from the project's manifests / # no type-check command: mypy is not among the names Beadloom read from the project's manifests / beadloom ci                        # the full pre-push Gate (rc 0 required)"
    And beadloom config-check finds the project's agent config in sync

  Scenario: a project on uv linting with ruff and checking strict mypy is given those commands
    Given a Python project for Claude and Cursor whose pyproject.toml declares "pytest, ruff and mypy on uv, with [tool.ruff.lint] and [tool.mypy] strict = true"
    When beadloom setup-agentic-flow composes the project's flow
    Then the stack commands of both composed cores read "uv run pytest                      # 1. tests pass / uv run ruff check src/ tests/      # 2. lint / uv run mypy src/                   # 2. types (strict) / for v in $(beadloom rooms --dimension python); do uv run mypy --python-version "$v" src/; done / beadloom ci                        # the full pre-push Gate (rc 0 required)"
    And beadloom config-check finds the project's agent config in sync

  Scenario: a tool declared after the composition reaches the stack commands through setup-rules --refresh
    Given a Python project for Claude and Cursor whose pyproject.toml declares "nothing"
    And beadloom setup-agentic-flow has composed the project's flow
    When the project's pyproject.toml comes to declare "pytest"
    Then beadloom config-check exits 1 naming "auto-managed section(s) stale: project-info, stack-commands" in both composed cores
    When beadloom setup-rules refreshes the project
    Then the stack commands of both composed cores read "pytest                             # 1. tests pass / # no lint command: ruff is not among the names Beadloom read from the project's manifests / # no type-check command: mypy is not among the names Beadloom read from the project's manifests / beadloom ci                        # the full pre-push Gate (rc 0 required)"
    And beadloom config-check finds the project's agent config in sync
