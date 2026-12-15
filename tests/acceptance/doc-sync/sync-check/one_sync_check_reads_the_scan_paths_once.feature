# BDL-083 S4, the pbi2 verdict on BDL-UX #375 (Minor 3, Nitpick 4), `beadloom-j93v`.
#
# Measured on 2026-10-22 at a5a81ed8, counting the calls of the one walk the untracked-file
# check reads, `scan_code_files`: one `sync-check` walked the scan paths twice, once for the
# verdict and once more for the population it states, and `beadloom ci` twice, once in its
# sync-check step and once in its doctor step. Over a synthetic tree of 50,402 files with a
# `node_modules` folder one walk took 1.24-1.26 s. On a node with two pairs and an untracked
# file, the sentence that says what the check read printed on both pair lines, after the
# `untracked:` label, as though the files read were the files untracked.
#
# The ruling: one run walks once, and the population comes from the reads the verdict was
# taken from; the sentence prints once per node, outside the `untracked:` label.

@bead:beadloom-j93v @node:sync-check
Feature: one sync-check reads the scan paths once and says what it read once per node

  Scenario: a sync-check walks the scan paths once
    Given a node with two pairs indexed and committed
    When sync-check runs
    Then the scan paths were walked 1 time(s)

  @node:ci-gate
  Scenario: the Gate's doctor step reuses what its sync-check step read
    Given a node with two pairs indexed and committed
    When beadloom ci runs with no reindex
    Then the scan paths were walked 1 time(s)

  Scenario: the sentence on what was read prints once per node
    Given a node with two pairs indexed and committed
    When a TypeScript file is written under the node's source with no reindex
    And sync-check runs
    Then each of the node's 2 pair lines reads "(untracked: panel.ts (owned by widgets))"
    And "read 3 file(s) under src/widgets/" prints on 1 line(s)
