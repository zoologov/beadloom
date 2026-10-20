# BDL-083 S4, BDL-UX #348, `beadloom-js85`.
#
# Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the monorepo fixture: a new file
# under a node's source read `untracked_files`, and the remedy named an annotation or a
# track marker and nothing else, while a reindex was all the file needed. The coverage
# backstop reads the `*.py` directly in a node's source from the disk, so a module added
# since the last reindex is untracked before any reindex has read it.
#
# The rule is the second half of the entry's Expected: where the index has not read an
# untracked file, the remedy names `beadloom reindex --full` as its first outcome. The first
# half is `application/reindex/an_incremental_reindex_pairs_the_files_it_read.feature`.

@bead:beadloom-js85 @node:sync-check
Feature: an untracked file the index has not read is told to reindex first

  Scenario: a module the index has not read is told to reindex first
    Given the monorepo fixture indexed and committed
    When a module is added to the digest with no reindex
    Then sync-check exits 2 over the digest's pairs for untracked_files
    And the report tells the reader to run beadloom reindex --full before anything else
    And after beadloom reindex --full sync-check exits 0
