# BDL-083 S4, beadloom-ub74 (BDL-UX #374, the hooks clause added by the owner's word).
#
# Measured on this repository on 2026-10-21: both hooks `install-hooks` wrote called a
# bare `beadloom`, which PATH resolved to the released 9.0.0 installed as a tool. The
# pre-push hook's `landing-check` answered `No such command`; the pre-commit hook printed
# "Architecture lint: NOT CHECKED" because 9.0.0 has no `lint --staged`, and its
# scope check warned about two paths the tree's own scope check did not.

@bead:beadloom-ub74 @node:cli-commands
Feature: the hooks run the project's own beadloom and name it

  A hook judges the tree with the beadloom the project's own environment holds,
  `.venv/bin/beadloom` beside the repository, and only without one the beadloom on the
  PATH git runs it with. The hook's verdict line names the executable that ran, so a
  push judged by another copy says which.

  Scenario: the pre-push hook runs the project's own beadloom ahead of the one on the PATH
    Given a repository with the composed hooks installed
    And the project's own environment holds a beadloom
    And another beadloom is first on the PATH
    When the pre-push hook runs
    Then the project's own beadloom ran and the one on the PATH did not
    And the hook's verdict line names the project's own beadloom

  Scenario: without a project environment the pre-push hook runs the beadloom on the PATH
    Given a repository with the composed hooks installed
    And another beadloom is first on the PATH
    When the pre-push hook runs
    Then the beadloom on the PATH ran
    And the hook's verdict line names the beadloom on the PATH

  Scenario: the pre-commit hook runs the project's own beadloom and names it
    Given a repository with the composed hooks installed
    And the project's own environment holds a beadloom
    And another beadloom is first on the PATH
    When the pre-commit hook runs
    Then the project's own beadloom ran and the one on the PATH did not
    And the hook names the project's own beadloom
