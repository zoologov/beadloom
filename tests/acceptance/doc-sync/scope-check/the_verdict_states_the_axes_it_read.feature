# BDL-083 S4, BDL-UX #316, `beadloom-zuby`.
#
# Measured on 2026-10-21 at ff7f4bcd: `beadloom scope-check --base origin/main` on BDL-083
# printed `29 staged path(s) a node owns, 89 no node owns` and 29 findings, judged against an
# `## Axes` section it had read as zero rows. Nothing on the line said so.
#
# The rule is the entry's Expected: the verdict states the population of axes it read, zero
# included, and a section read as zero rows states "0 axes read" instead of reporting every
# owned path.

@bead:beadloom-zuby @node:scope-check
Feature: the commit-scope verdict states the axes it read

  Scenario: the verdict states the tables, rows and approved nodes it judged against
    Given a work item whose Axes tables sit under two subsections
    When a commit staging a path a subsection keeps is judged
    Then no path is reported outside the declared axes
    And the verdict states 2 table(s), 3 row(s) and 2 approved node(s)

  Scenario: a section read as zero rows is stated and no path is reported
    Given a work item whose Axes section carries prose and no table
    When the branch's commit scope is checked
    Then the verdict states that 0 axes were read
    And no path is reported outside the declared axes
