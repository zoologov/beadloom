# BDL-083 S4, BDL-UX #490, `beadloom-w2dq`.
#
# Measured on 2026-10-28 at `599c4980`: `setup-agentic-flow` over a Python project declaring
# nothing but its `[project]` table composed `- **Package manager:** uv`,
# `- **Linter:** ruff (lint + format)` and `- **Typing:** mypy --strict` into
# `.claude/commands/templates.md`, `uv run pytest` into the dev and test roles and
# `--cov-fail-under=80` into the test role. Over a JavaScript project the stack-neutral core
# composed `Bash(uv:*)`, `Bash(pytest:*)`, `Bash(ruff:*)` and `Bash(mypy:*)` and
# `□ uv run pytest — all pass` into the coordinator command. A command and a role carry no
# auto-region, so a fact composed into them freezes there; they now state no tool and point
# at the composed core, where the commands are rendered from the project.

@bead:beadloom-w2dq @node:flow-composer
Feature: no composed command or role names a tool as the project's

  Scenario: the templates command and the roles composed for a Python project name no tool
    Given a Python project for Claude and Cursor whose pyproject.toml declares "nothing"
    When beadloom setup-agentic-flow composes the project's flow
    Then no composed command or role of either tool holds a tooling row
    And the composed templates command points at the composed core for the project's tools

  Scenario: the coordinator command composed for a JavaScript project names no Python tool
    Given a JavaScript project for Claude and Cursor whose package.json declares "jest" and "eslint"
    When beadloom setup-agentic-flow composes the project's flow
    Then no composed command or role of either tool holds a tooling row
