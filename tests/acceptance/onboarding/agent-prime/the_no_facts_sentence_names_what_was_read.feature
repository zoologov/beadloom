# BDL-083 S4, BDL-UX #487, `beadloom-y06r`.
#
# Measured on 2026-10-28 at `3cb37481`: over a `pyproject.toml` holding `[project]`,
# `name = "app"` and `dependencies = ["click"]`, with no `.beadloom/flow.yml`,
# `setup-rules --refresh` wrote a project-info region holding the one sentence
# "Beadloom found no `pyproject.toml`, `package.json` or `Cargo.toml`, and no
# `.beadloom/flow.yml` declaring a stack." over the manifest it had just read. A `package.json`
# that does not parse, a `pyproject.toml` declaring a dynamic version Beadloom does not follow
# and a `flow.yml` the loader refuses reached the same sentence. It now names what Beadloom
# read and what that yielded, and says "found no" only of a project with no manifest at all.

@bead:beadloom-y06r @node:agent-prime
Feature: the CLAUDE.md sentence for a project-info section with no fact names what was read

  Scenario: a pyproject declaring only click is named as read and never as not found
    Given a project holding "a pyproject.toml declaring only click" and "no flow.yml"
    When beadloom setup-rules refreshes the project-info region
    Then the project-info region is "- _No project facts listed: Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff, no mypy and no version. The project has no `.beadloom/flow.yml` file to declare a stack._"

  Scenario: a package.json that does not parse is named with the reason it was not read
    Given a project holding "a package.json with a comment" and "no flow.yml"
    When beadloom setup-rules refreshes the project-info region
    Then the project-info region is "- _No project facts read: Beadloom could not read `package.json` (not JSON: Expecting property name enclosed in double quotes at line 2, column 3). The project has no `.beadloom/flow.yml` file to declare a stack._"

  Scenario: a dynamic version Beadloom did not follow is named beside the manifest read
    Given a project holding "a pyproject.toml declaring a dynamic version under a hatch path" and "no flow.yml"
    When beadloom setup-rules refreshes the project-info region
    Then the project-info region is "- _No project facts listed: Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff and no mypy. `pyproject.toml` declares a dynamic version Beadloom did not follow (src/app/__init__.py does not exist). The project has no `.beadloom/flow.yml` file to declare a stack._"

  Scenario: a project with no manifest names every manifest Beadloom looked for
    Given a project holding "no manifest" and "no flow.yml"
    When beadloom setup-rules refreshes the project-info region
    Then the project-info region is "- _No project facts read: Beadloom found no `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, `build.gradle` or `pom.xml`. The project has no `.beadloom/flow.yml` file to declare a stack._"

  Scenario: a flow.yml the loader refuses is named as the reason no stack was read
    Given a project holding "a pyproject.toml declaring only click" and "a flow.yml listing a stack and no tool"
    When beadloom setup-rules refreshes the project-info region
    Then the project-info region is "- _No project facts listed: Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff, no mypy and no version. `.beadloom/flow.yml` is not a valid flow configuration, so no stack was read from it._"

  Scenario: a flow.yml declaring a stack keeps the stack line over a manifest with no fact
    Given a project holding "a pyproject.toml declaring only click" and "a flow.yml declaring python"
    When beadloom setup-rules refreshes the project-info region
    Then the project-info region is "- **Stack:** Python — click"
