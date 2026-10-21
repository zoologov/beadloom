# BDL-083 S4, BDL-UX #375, `beadloom-m9b6`.
#
# Measured on 2026-10-21 on Beadloom 9.0.0 over a copy of the monorepo fixture: a committed
# `format.ts` under the metric entity's source and a `render/plain.py` in a subdirectory of
# the digest's source read rc 0 with no reindex, and neither file was in any row. The
# untracked-file check listed the `*.py` directly in a node's source directory and nothing
# else, so a file of another language or at a deeper level waited for a reindex to be seen.
#
# The owner's ruling of 2026-10-21: the check reads every file the index would read, every
# extension the index reads, at any depth under a node's source; the owner rule of #347
# decides whose file it is, and the test rules of #349 and #366 exclude tests. The details
# and the population line state what it read.

@bead:beadloom-m9b6 @node:sync-check
Feature: the untracked-file check reads every file the index would read

  Scenario: a TypeScript file under a node's source is untracked before a reindex
    Given the monorepo fixture indexed and committed
    When a TypeScript file is committed under the metric entity's model folder with no reindex
    Then sync-check exits 2 with the metric entity's pairs untracked for format.ts
    And the untracked details state the 3 file(s) read under the metric entity's source

  Scenario: a Python module in a subdirectory of a node's source is untracked before a reindex
    Given the monorepo fixture indexed and committed
    When a Python module is committed in a subdirectory of the digest with no reindex
    Then sync-check exits 2 with the digest's pairs untracked for plain.py

  Scenario: a test added beside the code is no untracked file before a reindex
    Given the monorepo fixture indexed and committed
    When a test is committed beside the metric entity's model with no reindex
    Then sync-check exits 0

  Scenario: the check reads the same files before and after a reindex
    Given the monorepo fixture indexed and committed
    When a TypeScript file is committed under the metric entity's model folder with no reindex
    And a Python module is committed in a subdirectory of the digest with no reindex
    Then the population line states the 23 file(s) the untracked check read
    And after beadloom reindex --full both files are paired and sync-check exits 0
    And the population line states the 23 file(s) the untracked check read
