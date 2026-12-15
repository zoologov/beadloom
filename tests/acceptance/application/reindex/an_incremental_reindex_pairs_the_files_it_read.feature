# BDL-083 S4, BDL-UX #348, `beadloom-js85`.
#
# Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the monorepo fixture: a new spec
# file under the metric entity read `untracked_files` on both of the node's pairs after an
# incremental `reindex`, the remedy named an annotation or a track marker, `sync-update
# --pair` left both pairs stale, and only `reindex --full` cleared them. The incremental
# path rebuilt the pairs before it recorded the files this run read, so any new file under
# a node's source was paired one run late; the spec file itself pairs with no document
# since #349.
#
# The rule is the first half of the entry's Expected: an incremental reindex pairs the files
# it read, as a fresh index does. The second half, the remedy for a file the index has not
# read, is `doc-sync/sync-check/an_untracked_file_the_index_has_not_read.feature`.

@bead:beadloom-js85
Feature: an incremental reindex pairs the files it read

  @node:reindex
  Scenario: a module added under a node's source is paired by an incremental reindex
    Given the monorepo fixture indexed and committed
    When a module is added to the metric entity, its document names it, and the index is rebuilt
    Then sync-check exits 0
    And a pair of the metric entity's document holds the new module

  @node:reindex
  Scenario: a spec file added beside the code is the node's test after an incremental reindex
    Given the monorepo fixture indexed and committed
    When a spec file is added beside the metric entity's model and the index is rebuilt
    Then sync-check exits 0
    And no pair and no untracked file of the metric entity names the spec file
    And the spec file is bound to the metric entity as its test
