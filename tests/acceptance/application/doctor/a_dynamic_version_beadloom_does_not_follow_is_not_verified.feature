# BDL-083 S4, BDL-UX #495, `beadloom-eeje`.
#
# Measured on 2026-10-27 at `38d1abcf` (its src identical to `177ef466`) over a pyproject.toml
# declaring `dynamic = ["version"]` with `[tool.hatch.version]` `path = "src/app/__init__.py"`,
# the file absent or holding `__version__ = 1`, with `**Current version:** 1.0.0` in CLAUDE.md:
# doctor read
# `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
# The project declares its version dynamically, through a module Beadloom did not follow. The
# row now names the declaration and the reason. A pyproject.toml that declares no dynamic
# version keeps the old row. A dynamic version not followed stops the reading order, so a
# package.json beside it gives CLAUDE.md no version line: before, a package.json declaring
# 2.0.0 wrote `- **Current version:** 2.0.0`.
#
# Since BDL-UX #500 (`beadloom-9uia`) a hatch path module is read by hatch's default pattern,
# so the module holding `__version__ = 1` is named for the pattern it does not match.

@bead:beadloom-eeje @node:doctor
Feature: a dynamic version Beadloom does not follow leaves the version claim not verified

  Scenario: a hatch version path naming a missing file names the dynamic declaration
    Given a project whose pyproject.toml declares a dynamic version through a hatch path to "src/app/__init__.py" that does not exist, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the dynamic version claim
    Then the dynamic version row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (src/app/__init__.py does not exist) — not verified."
    And the closing line counts no warning and 1 info for the dynamic version claim

  Scenario: a hatch version module whose dunder version is a number names the dynamic declaration
    Given a project whose pyproject.toml declares a dynamic version through a hatch path to "src/app/__init__.py" holding "__version__ = 1", with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the dynamic version claim
    Then the dynamic version row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (no line of src/app/__init__.py matches hatch's default version pattern) — not verified."

  Scenario: a hatch version path in a pyproject.toml declaring no dynamic version keeps the declares-none row
    Given a project whose pyproject.toml has a hatch path to "src/app/__init__.py" that does not exist and no dynamic declaration, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the dynamic version claim
    Then the dynamic version row reads "[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified."

  @node:agent-prime
  Scenario: a dynamic version Beadloom does not follow ahead of a package.json writes no version line into CLAUDE.md
    Given a project whose pyproject.toml declares a dynamic version through a hatch path to a missing file beside a package.json declaring version 2.0.0, with a project-info region in CLAUDE.md
    When the CLAUDE.md regions are refreshed over the dynamic version
    Then the project-info region holds no current version line over the dynamic version
