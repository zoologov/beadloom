# BDL-083 S4, `beadloom-r9t5` (BDL-UX #362), the owner's ruling of 2026-10-20.
#
# On one state of the monorepo fixture `doctor` printed `[ok] No stale sync entries.`
# while `sync-check` reported two stale pairs: `doctor` reads the status the index
# holds, which the last `sync-check` wrote and a full reindex resets, and `sync-check`
# computes the reasons now. Four populations were all called "stale docs". Each surface
# now prints the population it counts by name, and a number read from the index carries
# the word `recorded`.
# The debt report counted nodes under a SPEC that weights each stale pair; it counts
# pairs now (decision (b)).

@bead:beadloom-r9t5 @node:debt-report
Feature: the debt report counts recorded stale pairs, as its SPEC weights them

  Scenario: the debt report counts as many recorded stale pairs as sync-check reports
    Given a git repository whose package document does not name one of its modules
    When the debt report is run after sync-check
    Then the debt report counts as many recorded stale pairs as sync-check reports in JSON
