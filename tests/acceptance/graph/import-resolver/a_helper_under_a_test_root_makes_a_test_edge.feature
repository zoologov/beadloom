# BDL-083 S4R, BDL-UX #338 and #366, `beadloom-evgb`.
#
# Measured on 2026-10-21 at `bceeb704` over a copy of the monorepo fixture with
# `backend/src/file_history/checks` declared a test root, a helper `checks/support.py` that
# imports `digest.sections` and a test `checks/test_make.py` that imports the helper. The
# helper and the test left the file history's pairs, because the pairing counts every file
# under a recorded test root. The edge `file-history -> digest`, whose only importer is the
# helper, read `from_tests = 0`, because the edge flag counted only the rows of
# `test_files`. With `test_edges: exclude` on `backend-layers` the rule still judged it, as a
# peer edge between two domains, and `lint --strict` exited 1.
#
# The rule, ruled with #338 and #366: one reader answers whether a file is a test, for pairs,
# coverage and edges alike (`repository.read_recorded_tests`).

@bead:beadloom-evgb @node:import-resolver
Feature: a helper under a test root makes a test edge

  Scenario: the helper's edge is a test edge as the helper is a test for the pairs
    Given the monorepo fixture with a test root inside the file history's source
    And a helper under that root imports the digest and a test under it imports the helper
    When the index is rebuilt in full
    Then no pair of the file history names a file under the test root
    And the edge from file-history to digest is recorded as from tests

  Scenario: a layer rule that excludes test edges leaves the helper's edge out and counts it
    Given the monorepo fixture with a test root inside the file history's source
    And a helper under that root imports the digest and a test under it imports the helper
    And backend-layers declares test_edges exclude
    When the index is rebuilt in full
    And the project is linted
    Then lint exits 0
    And backend-layers judged 2 of 8 live depends_on edges, 0 from tests only, 2 excluded

  Scenario: by default a layer rule judges the helper's edge and counts it as from tests
    Given the monorepo fixture with a test root inside the file history's source
    And a helper under that root imports the digest and a test under it imports the helper
    When the index is rebuilt in full
    And the project is linted
    Then lint exits 1 with backend-layers finding against file-history to digest
    And backend-layers judged 3 of 10 live depends_on edges, 2 from tests only, 0 excluded

  Scenario: a helper added after the first index makes a test edge on an incremental reindex
    Given the monorepo fixture with a test root inside the file history's source
    And the index is rebuilt in full
    When a helper under that root imports the digest and a test under it imports the helper
    And the index is updated
    Then the edge from file-history to digest is recorded as from tests
