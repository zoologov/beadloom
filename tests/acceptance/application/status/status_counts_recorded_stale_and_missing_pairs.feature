# BDL-083 S4, `beadloom-r9t5` (BDL-UX #362), the owner's ruling of 2026-10-20.
#
# On one state of the monorepo fixture `doctor` printed `[ok] No stale sync entries.`
# while `sync-check` reported two stale pairs: `doctor` reads the status the index
# holds, which the last `sync-check` wrote and a full reindex resets, and `sync-check`
# computes the reasons now. Four populations were all called "stale docs". Each surface
# now prints the population it counts by name, and a number read from the index carries
# the word `recorded`.
# The health row `Stale docs` counted stale and missing pairs beside a trend arrow over
# stale pairs alone; it is two rows now (decision (a)).

@bead:beadloom-r9t5 @node:status
Feature: status prints recorded stale pairs and recorded missing pairs apart

  Scenario: status counts recorded stale pairs as many as sync-check reports
    Given a git repository whose package document does not name one of its modules
    When beadloom status is run after sync-check
    Then status prints recorded stale pairs and recorded missing pairs on two rows
    And status --json counts as many stale pairs as sync-check reports in JSON
