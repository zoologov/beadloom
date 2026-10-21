# BDL-083 S4, BDL-UX #369, `beadloom-jbbi`.
#
# Measured on 2026-10-21 at 33a7a183: `beadloom scope-check --base origin/main --branch
# features/BDL-083` reported `src/beadloom/doc_sync/axes_section.py` as `axes-section`, "which
# the axis `callers`, `branches`, `callers`, `branches` names and rules out of scope": four rows
# of two tables of BDL-083's RFC, one name per row, so the finding read as if four axes ruled
# where two did.
#
# The rule is the entry's Expected: each axis is named once, in the order first met, beside the
# number of tables that ruled the node out. A node ruled out by one row reads as before apart
# from that count.

@bead:beadloom-jbbi @node:scope-check
Feature: a ruled-out finding names each axis once

  Scenario: a node two tables rule out names each axis once and counts the tables
    Given a work item whose two Axes tables each rule one node out by the same two axes
    When a commit staging a path that node owns is judged against them
    Then the finding names the axes `callers`, `branches` once each, in 2 table(s)
    And the remediation names the 4 rows that ruled the node out

  Scenario: a node one row rules out reads as before beside the count
    Given a work item whose one Axes row rules one node out
    When a commit staging a path that node owns is judged against them
    Then the finding names the axis `co-writers` in 1 table(s)
    And the remediation names the one row that ruled the node out
