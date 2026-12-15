# BDL-083 S4, BDL-UX #479, `beadloom-k33s`.
#
# Measured on 2026-10-27 at `b0236144` over the monorepo fixture with a root package.json whose
# first line inside the object is the comment `// the web client` and which declares version
# 1.0.0, with `**Current version:** 1.0.0` in CLAUDE.md: doctor read
# `[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified.`
# The project declares its version in a file Beadloom could not read. The row now names the
# file and the reason, as the test framework row of #478 does. A manifest that is read and
# declares no version keeps the old row. A manifest that is not read ahead of the one that
# declares a version, in the reading order, leaves the version unknown, so CLAUDE.md gets no
# version line: before, a package.json that did not parse beside a Cargo.toml declaring 2.0.0
# wrote `- **Current version:** 2.0.0`.

@bead:beadloom-k33s @node:doctor
Feature: a version manifest Beadloom cannot read leaves the version claim not verified

  Scenario: a package.json holding a comment leaves the version claim not verified, naming the file
    Given the monorepo fixture whose root package.json declares version 1.0.0 under the comment line "// the web client", with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the version claim
    Then the version row reads "[info] CLAUDE.md claims version 1.0.0; Beadloom could not read package.json (not JSON: Expecting property name enclosed in double quotes at line 2, column 3) — not verified."
    And the closing line counts no warning and 1 info for the version claim

  Scenario: a package.json that parses and declares no version keeps the row that says the project declares none
    Given the monorepo fixture whose root package.json parses and declares no version, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the version claim
    Then the version row reads "[info] CLAUDE.md claims version 1.0.0; this project declares none in pyproject.toml, package.json or Cargo.toml — not verified."

  @node:agent-prime
  Scenario: a package.json Beadloom cannot read ahead of a Cargo.toml writes no version line into CLAUDE.md
    Given the monorepo fixture whose root package.json holds a comment ahead of a Cargo.toml declaring version 2.0.0, with a project-info region in CLAUDE.md
    When the CLAUDE.md regions are refreshed
    Then the project-info region holds no current version line
