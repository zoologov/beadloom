# BDL-083 S4, `beadloom-8rc9` (the `vc0c` follow-up, S4R Minor 6).
#
# Measured on 2026-10-22 at d40077c6 through the TUI's sync provider over an index another
# connection held locked (the lock shape of tests/support/locked_index.py): the check raised
# `database is locked`, the provider caught it with `(OSError, ValueError, OperationalError)`
# and kept no result, and the status bar read `0 stale pair(s)`, the doc-status header
# `0 node(s) with a stale pair`, a count of pairs nobody read.
#
# The rule ruled with `evgb` and `vc0c`: only an index older than the sync table is the empty
# index it is; every other database error is shown in its own words where the count stood.

@bead:beadloom-8rc9 @node:tui
Feature: the terminal dashboard says when it could not read the sync state

  Scenario: a locked index is shown as not read, not as zero stale pairs
    Given a project whose index the dashboard's sync check finds held locked by another connection
    When sync-check is run from the terminal dashboard and its screens are read
    Then the notification reads "Sync: stale pairs not read: database is locked"
    And the status bar reads "stale pairs not read: database is locked"
    And the doc-status header reads "nodes with a stale pair not read: database is locked"
    And no surface reads a stale count

  Scenario: an index older than the sync table reads as the empty index it is
    Given a project whose index holds no sync table
    When sync-check is run from the terminal dashboard and its screens are read
    Then the notification reads "Sync: 0 stale pair(s)"
    And the status bar reads "0 stale pair(s)"
    And the doc-status header reads "0 node(s) with a stale pair"
