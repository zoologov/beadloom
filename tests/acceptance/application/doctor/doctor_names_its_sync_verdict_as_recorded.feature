# BDL-083 S4, `beadloom-r9t5` (BDL-UX #362), the owner's ruling of 2026-10-20.
#
# On one state of the monorepo fixture `doctor` printed `[ok] No stale sync entries.`
# while `sync-check` reported two stale pairs: `doctor` reads the status the index
# holds, which the last `sync-check` wrote and a full reindex resets, and `sync-check`
# computes the reasons now. Four populations were all called "stale docs". Each surface
# now prints the population it counts by name, and a number read from the index carries
# the word `recorded`.

@bead:beadloom-r9t5 @node:doctor
Feature: doctor names its sync verdict as the one the index holds

  Scenario: doctor before any sync-check says no pair is recorded and names the command that computes
    Given a git repository whose package document does not name one of its modules
    When beadloom doctor is run before sync-check
    Then doctor says no pair is recorded stale or missing in the index
    And doctor says that beadloom sync-check computes the current verdict
    And sync-check reports stale pairs that doctor's verdict did not hold

  Scenario: doctor after sync-check lists each pair as recorded stale
    Given a git repository whose package document does not name one of its modules
    When beadloom doctor is run after sync-check
    Then doctor lists every stale pair sync-check reports as recorded stale
