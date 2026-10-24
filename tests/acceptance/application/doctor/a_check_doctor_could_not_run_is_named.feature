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

  # BDL-UX #380, `beadloom-vvxy`. Measured on 2026-10-23 at 4db202e8: over a pair table without
  # its code-path column the source-coverage row read "[ok] Source coverage check failed —
  # skipping.", and over a code-import table without its path column doctor raised and exited
  # 1 with no row at all. The two shapes stand for the lock the CLI cannot take (WAL).

  @bead:beadloom-vvxy
  Scenario: an index whose pair table predates its code-path column reads source coverage as not run
    Given its pair table rewritten without the code_path column
    When doctor runs
    Then the source-coverage row is marked not run and names "no such column: code_path"
    And the closing line reads "8 check(s) clean; 2 check(s) not run (source_coverage, stale_sync)"
    And doctor exits 0

  # BDL-UX #393, `beadloom-2w8u`. Measured on 2026-10-24 at db7fbe54: the scenario below closed
  # on "9 check(s) clean; 1 check(s) not run (index_separator)". The check had read three of its
  # four tables clean and left no row for them, so by the rule of #387, which reads a check's
  # rows, it was a check not run. The rule derived from #387: a check that read something states
  # what it read, so the tables read clean are named in an ok row beside the row not run.

  @bead:beadloom-vvxy @bead:beadloom-2w8u
  Scenario: an index whose code-import table predates its path column reads the separator check as partly run
    Given its code-import table rewritten without the file_path column
    When doctor runs
    Then the separator rows are an ok row for tables "'file_index', 'code_symbols', 'docs'" and a row not run for table "code_imports"
    And the not-run separator row names "no such column: file_path"
    And the closing line reads "10 check(s) clean; 1 check(s) partly run (index_separator)"
    And doctor exits 0

  # BDL-UX #384, `beadloom-zw6d`. Measured on 2026-10-24 at 5129ab73: when a later table could
  # not be read, the separator check returned the one row not run and dropped the backslash
  # finding it had already counted for an earlier table, so the closing line called the run
  # clean but for the check not run.

  @bead:beadloom-zw6d @bead:beadloom-2hd2 @bead:beadloom-2w8u
  Scenario: the separator check keeps the finding of a table it read beside the table it could not read
    Given its file index holding one path written with a backslash
    And its code-import table rewritten without the file_path column
    When doctor runs
    Then the separator rows are a warning for table "file_index", an ok row for tables "'code_symbols', 'docs'" and a row not run for table "code_imports"
    And the closing line reads "10 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) partly run (index_separator)"
    And doctor exits 0

  # BDL-UX #387, `beadloom-2hd2`. Measured on 2026-10-24 at 50de4970: the scenario above closed
  # on "9 check(s): 0 error(s), 1 warning(s), 0 info; 1 check(s) not run (index_separator)", a
  # check with a finding left out of the count while its warning stayed in it. The owner's rule
  # of 2026-10-24: a check whose rows are all not run is not run; a check with both kinds of
  # row is counted among the checks that ran and named partly run, after the checks not run.

  @bead:beadloom-2hd2
  Scenario: a check not run and a check partly run are named in two clauses of one closing line
    Given its file index holding one path written with a backslash
    And its code-import table rewritten without the file_path column
    And its pair table rewritten without the code_path column
    When doctor runs
    Then the separator rows are a warning for table "file_index", an ok row for tables "'code_symbols', 'docs'" and a row not run for table "code_imports"
    And the closing line reads "8 check(s): 0 error(s), 1 warning(s), 0 info; 2 check(s) not run (source_coverage, stale_sync); 1 check(s) partly run (index_separator)"
    And doctor exits 0
