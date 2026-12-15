# BDL-083 S4, BDL-UX #496, `beadloom-ihbb`.
#
# Measured on 2026-10-28 at `195706d6` over a Cargo.toml whose `[package]` declares
# `version.workspace = true` or `version = { workspace = true }`, with `**Current version:** 1.0.0`
# in CLAUDE.md: doctor read
# `[info] CLAUDE.md claims version 1.0.0; Beadloom could not read Cargo.toml (version is not a string) — not verified.`
# whether or not the same file held the `[workspace.package]` table Cargo reads the version
# from, and the CLAUDE.md renderer wrote no version line. Beadloom had read the file: the owner
# ruled on 2026-10-27 (question 18) that `could not read` over it is a false word. The
# inheritance is now followed to `[workspace.package].version` of the same file. The package is
# the project root's own Cargo.toml, so the project root bounds the search and no Cargo.toml
# above it is read; an inheritance not followed is named as one.

@bead:beadloom-ihbb @node:doctor
Feature: a Cargo version inherited from the workspace is followed, or named as not followed

  Scenario: a Cargo version inherited from the workspace table of the same file is verified
    Given a project whose Cargo.toml inherits its package version from a workspace package table declaring "1.0.0" in the same file, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the inherited version claim
    Then the inherited version row reads "[ok] Version claim matches: 1.0.0"

  Scenario: a Cargo version inherited from a workspace Beadloom did not find is named as the inheritance
    Given a project whose Cargo.toml inherits its package version and holds no workspace package table, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the inherited version claim
    Then the inherited version row reads "[info] CLAUDE.md claims version 1.0.0; Cargo.toml inherits its version from the workspace, which Beadloom did not find (no [workspace.package] table in Cargo.toml, and Beadloom reads no Cargo.toml above the project root) — not verified."
    And the closing line counts no warning and 1 info for the inherited version claim

  Scenario: a workspace root above the project root is not read for an inherited Cargo version
    Given a project root below a workspace root whose Cargo.toml declares "1.0.0" in its workspace package table, the project's Cargo.toml inheriting its package version, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the inherited version claim
    Then the inherited version row reads "[info] CLAUDE.md claims version 1.0.0; Cargo.toml inherits its version from the workspace, which Beadloom did not find (no [workspace.package] table in Cargo.toml, and Beadloom reads no Cargo.toml above the project root) — not verified."

  Scenario: a workspace package version that is not a string is named as the inheritance
    Given a project whose Cargo.toml inherits its package version from a workspace package table declaring the number 1, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the inherited version claim
    Then the inherited version row reads "[info] CLAUDE.md claims version 1.0.0; Cargo.toml inherits its version from the workspace, whose [workspace.package] version in Cargo.toml is not a string — not verified."

  @node:agent-prime
  Scenario: a Cargo version inherited from the workspace writes the current version line into CLAUDE.md
    Given a project whose Cargo.toml inherits its package version from a workspace package table declaring "2.0.0" in the same file, with a project-info region in CLAUDE.md
    When the CLAUDE.md regions are refreshed over the inherited version
    Then the project-info region holds the current version line "- **Current version:** 2.0.0"
