# BDL-083 S4, `beadloom-zw6d` (BDL-UX #384, the S4R third run's Minor 1 over 60a1f566).
#
# Measured on 2026-10-24 at 5129ab73: over the monorepo fixture with a pair table older than its
# code-path column, `beadloom doctor` closes on "8 check(s) clean; 2 check(s) not run
# (source_coverage, stale_sync)", while the dashboard data built from the same index gives the
# portal's Doctor card status `ok`, value `PASS` and detail "0 errors, 0 warnings". The card is
# the third reader of doctor's run, and it counted errors and warnings only, so it stated a
# population doctor did not measure. The review measured the same card over a code-import table
# without its path column; that shape stops the dashboard earlier, at lint, so the scenario
# takes the one that reaches the card through the data builder, and the integration test
# `test_the_doctor_card_names_a_check_not_run.py` takes the review's.
#
# The rule ruled with #316 and #374: a verdict names what it did not run. The card keeps the
# Gate's verdict and puts the Gate's word beside it, `not run`, the way `beadloom ci` prints
# its doctor step.

@bead:beadloom-zw6d @node:site-generation
Feature: the portal's Doctor card names a check doctor did not run

  Background:
    Given the monorepo fixture indexed

  Scenario: a check doctor could not run is named on the card and in the data file
    Given its pair table rewritten without the code_path column
    When the dashboard data is built from the index
    Then the doctor section counts 2 checks not run, named "source_coverage, stale_sync"
    And the doctor section counts 2 rows not run by severity
    And the Doctor card reads status "warn" and value "PASS, 2 not run"
    And the Doctor card's detail reads "0 errors, 0 warnings; 2 check(s) not run (source_coverage, stale_sync)"
    And doctor's own closing line over the same index names "2 check(s) not run (source_coverage, stale_sync)"

  Scenario: a run in which every check read the index reads PASS alone
    When the dashboard data is built from the index
    Then the doctor section counts no check not run
    And the Doctor card reads status "ok" and value "PASS"
    And the Doctor card's detail reads "0 errors, 0 warnings"
