# BDL-083 S4, `beadloom-mgux` (the S4R re-run's Minor 2 over 68630f88).
#
# Measured on 2026-10-23 at 68630f88: doctor's symbol-drift and recorded-verdict checks caught
# every exception around their read of `sync_state`. Over a locked index both printed an `[ok]`
# row, "symbols_hash column not present — skipping drift check." and "sync_state not available
# — skipping.", and the closing line counted them among the checks that ran.
#
# The rule ruled with `evgb` and `vc0c`: only an index older than a table is the empty index
# it is; every other database error is a check that did not run, named in its row and in the
# closing line. A lock cannot be taken from this scenario, because `doctor` opens the index
# in WAL mode, where an exclusive writer blocks no reader; an index whose pair table is older
# than its symbol-surface column is the same class of error and reaches doctor through the CLI.

@bead:beadloom-mgux @node:doctor
Feature: doctor names a check it could not run

  Background:
    Given the monorepo fixture indexed

  Scenario: an index whose pair table predates the symbol surface reads the drift check as not run
    Given its pair table rewritten without the symbols_hash column, as an older version wrote it
    When doctor runs
    Then the drift row is marked not run and names "no such column: symbols_hash"
    And the closing line names "1 check(s) not run (symbol_drift)"
    And doctor exits 0

  Scenario: an index without the pair table reads as the empty index
    Given its pair table dropped, as an index built before the table existed
    When doctor runs
    Then the drift row reads "[ok] No sync entries with symbols_hash to check."
    And the recorded-verdict row reads "[ok] No pair is recorded stale or missing in the index"
    And the closing line names no check not run
    And doctor exits 0
