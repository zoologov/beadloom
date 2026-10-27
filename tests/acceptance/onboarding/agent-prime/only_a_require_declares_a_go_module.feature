# BDL-083 S4, BDL-UX #484, `beadloom-fn16`.
#
# Measured on 2026-10-27 at `e8afb6bf` over the monorepo fixture with a root go.mod that
# requires `example.com/real`, excludes `example.com/excluded` in an `exclude (` block and
# replaces `example.com/old` in a `replace (` block: `**Tests:** excluded` in CLAUDE.md made
# doctor read `[ok] Test framework claim is declared by this project: excluded`, and
# `**Tests:** old` read the same. The go.mod reader matched a module line inside any block as
# a requirement; an excluded module is one the project refuses and a replaced one is a
# redirection, so neither is a dependency the project declares.

@bead:beadloom-fn16 @node:agent-prime
Feature: only a require directive declares a Go module

  Scenario: a test framework claim naming a module go.mod excludes is not declared
    Given the monorepo fixture with the go.mod that requires "real", excludes "excluded" and replaces "old", and CLAUDE.md claiming "excluded", indexed
    When beadloom doctor runs over the go.mod
    Then the go.mod's test framework row reads "[warn] Test framework claim names nothing this project declares: excluded (declared: real)"

  Scenario: a test framework claim naming a module go.mod replaces is not declared
    Given the monorepo fixture with the go.mod that requires "real", excludes "excluded" and replaces "old", and CLAUDE.md claiming "old", indexed
    When beadloom doctor runs over the go.mod
    Then the go.mod's test framework row reads "[warn] Test framework claim names nothing this project declares: old (declared: real)"

  Scenario: a test framework claim naming a module go.mod requires is declared
    Given the monorepo fixture with the go.mod that requires "real", excludes "excluded" and replaces "old", and CLAUDE.md claiming "real", indexed
    When beadloom doctor runs over the go.mod
    Then the go.mod's test framework row reads "[ok] Test framework claim is declared by this project: real"
