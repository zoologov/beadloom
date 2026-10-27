# BDL-083 S4, BDL-UX #502, `beadloom-58j7`.
#
# Measured on 2026-10-27 on `65c1230c`'s src over a pyproject.toml declaring
# `dynamic = ["version"]` with `[tool.hatch.version]` `source = "code"` and
# `path = "src/app/__init__.py"`: over a module holding `__version__ = "1.0.0"` then
# `__version__ = "2.0.0"`, with `**Current version:** 1.0.0` in CLAUDE.md, doctor read
# `[ok] Version claim matches: 1.0.0` and `setup-rules --refresh` kept the line
# `- **Current version:** 1.0.0`, while hatchling 1.32.4 executes the module and builds `2.0.0`.
# Beadloom does not execute project code, so the code source is named, not read.

@bead:beadloom-58j7 @node:doctor
Feature: a hatch code source is named, not read

  Scenario: a hatch code source module assigning the dunder version twice is named, not compared
    Given a project whose hatch code source module assigns the dunder version 1.0.0 and then 2.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the hatch code source claim
    Then the hatch code source version row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow ([tool.hatch.version] sets source "code", which executes the module for its version, and Beadloom does not execute project code) — not verified."

  @node:agent-prime
  Scenario: the CLAUDE.md version line is not written from a hatch code source module
    Given a project whose hatch code source module assigns the dunder version 1.0.0 and then 2.0.0, with a project-info region claiming version 1.0.0
    When the CLAUDE.md regions are refreshed over the hatch code source
    Then the hatch code source project-info region holds no version line
