# BDL-083 S4, BDL-UX #482, `beadloom-v3os`.
#
# Measured on 2026-10-28 at `36b07a02` with minimal manifests: a pyproject.toml with
# `[tool.custom]` / `name = "not-the-project"` before `[project]` / `name = "real"` made the
# first composition of CLAUDE.md write `## 0.1 Project: not-the-project` and `init` name its
# root `not-the-project`; a Cargo.toml with `[[bin]]` / `name = "tool"` before `[package]` /
# `name = "real"` did the same with `tool`. The reader took the first `name =` line of any
# table as the project's name.

@bead:beadloom-v3os @node:agent-prime
Feature: the project's name is read from the manifest's project table

  Scenario: a first composition is headed by the name the project table declares
    Given a project whose "pyproject.toml" declares the name "not-the-project" in "[tool.custom]" before the name "real" in "[project]"
    When beadloom setup-agentic-flow composes CLAUDE.md for the first time
    Then the CLAUDE.md project heading reads "## 0.1 Project: real"

  Scenario: a first composition is not headed by the name of a Cargo bin target
    Given a project whose "Cargo.toml" declares the name "tool" in "[[bin]]" before the name "real" in "[package]"
    When beadloom setup-agentic-flow composes CLAUDE.md for the first time
    Then the CLAUDE.md project heading reads "## 0.1 Project: real"

  Scenario: init names the root after the Cargo package table
    Given a project whose "Cargo.toml" declares the name "tool" in "[[bin]]" before the name "real" in "[package]"
    When beadloom init bootstraps the project
    Then the root service init wrote is summarised "Root: real"

  Scenario: a project table that declares no name leaves init the directory's name
    Given a project whose "pyproject.toml" declares the name "not-the-project" in "[tool.other]" after a "[project]" that declares none
    When beadloom init bootstraps the project
    Then the root service init wrote is named after the project's directory
