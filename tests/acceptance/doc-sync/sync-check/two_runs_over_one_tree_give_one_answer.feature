# BDL-083 S4, BDL-UX #361, `beadloom-zl7e`.
#
# Measured on 2026-10-21 over a copy of the monorepo fixture with the entry's own Command,
# `beadloom reindex && beadloom sync-check && beadloom sync-check`. On the S3 version (`main`
# at 68e8aa8d), with the digest's document and its sections module edited together, the first
# run printed the sections pair `stale (hash_changed)` and the second printed it `ok`. On the
# branch at e844bac7 that case reads `ok` twice, because #348 rebuilt the pairs after
# `file_index`; with the module edited after the reindex that read the document's edit, the
# first run still read `stale (hash_changed)` and the second `ok`. A run that sees a document
# edited records the edit, and before the fix it judged the code against the baseline it was
# about to replace.
#
# The rule is the entry's Expected: one run judges after it records the document edit, so
# two consecutive runs over one tree give one answer.
#
# `beadloom-5lnh`, S4R Major 1, the owner's ruling of 2026-10-21: the one answer of the second
# scenario is stale, not ok. The reindex recorded the edited document beside the code it was
# observed with, so the module edited after it moved against that baseline, which is what the
# same module edit reads without the document edit. Measured on the branch at ec45810c, before
# the fix: `ok` in both runs.

@bead:beadloom-zl7e @node:sync-check
Feature: two sync-check runs over one tree give one answer

  Scenario: a document and its code edited together, then one reindex
    Given the monorepo fixture indexed, committed and checked once
    When the digest's document and its sections module are edited together
    And the fixture is reindexed
    Then two sync-check runs give one answer
    And the digest's pairs read ok in both runs

  Scenario: the code edited after the reindex that read the document's edit
    Given the monorepo fixture indexed, committed and checked once
    When the digest's document is edited
    And the fixture is reindexed
    And the digest's sections module is edited
    Then two sync-check runs give one answer
    And the digest's sections pair reads stale (hash_changed) in both runs
    And the digest's other pairs read ok in both runs
