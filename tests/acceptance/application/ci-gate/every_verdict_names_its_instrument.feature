# BDL-083 S4, beadloom-ub74 (BDL-UX #374).
#
# Measured on this repository on 2026-10-21: a `uv tool install` of the released 9.0.0
# put ~/.local/bin/beadloom ahead of .venv/bin on PATH, and for an hour every plain
# `beadloom` call measured the branch's tree and index with the released code. Both
# report 9.0.0, so the version could not tell them apart and no verdict named either.

@bead:beadloom-ub74 @node:ci-gate
Feature: every verdict names the beadloom that produced it

  A verdict is a measurement, and a measurement names its instrument: the version and the
  import path of the beadloom that took it. When the project's own environment resolves a
  different beadloom, the run says so in one line before the verdict, and the exit code
  is the one the verdict decided.

  Scenario: the Gate's verdict line names the beadloom that measured it
    Given a project with an index
    When the Gate runs
    Then the Gate's verdict line names the running beadloom's version and import path
    And the Gate's JSON carries the same instrument

  Scenario: a project environment whose beadloom imports another copy is named before the verdict
    Given a project with an index
    And the project's own environment holds a beadloom that imports another copy
    When the Gate runs
    Then one line before the verdict names the project's own beadloom and what it imports
    And the Gate's exit code is the one it has without that environment
