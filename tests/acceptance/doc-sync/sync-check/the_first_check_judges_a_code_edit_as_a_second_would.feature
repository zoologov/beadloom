# BDL-083 S4, BDL-UX #373, `beadloom-gri6`.
#
# Measured on 2026-10-21 over a copy of the monorepo fixture with the entry's own Command,
# `beadloom reindex --full`, an edit to `backend/src/digest/sections.py`, `git commit`,
# `beadloom reindex`, `beadloom sync-check`, by `.venv/bin/beadloom` at 4715d07e. With no
# check between the full reindex and the edit, the pair read `ok` and the run exited 0; left
# uncommitted, it read `stale (hash_changed_since_head)`, the git leg's reason. With one check
# between them, it read `stale (hash_changed)` either way. The rebuild of the pairs kept a
# pair's code baseline only when a check had recorded the pair's last document edit; the
# incremental path inherited that from the full path when #348 rebuilt the pairs after
# `file_index` (2cb17066), and the released 9.0.0's full path read the committed edit `ok`.
#
# The rule is the entry's Expected: the first check over a tree judges an edit made since the
# index was built exactly as a second run would.

@bead:beadloom-gri6 @node:sync-check
Feature: the first sync-check judges a code edit made since the build as a second run would

  Scenario Outline: a code edit since the build reads stale whether or not a check ran
    Given the monorepo fixture indexed in full and committed
    And <history> since the build
    When the digest's sections module is edited and <kept>
    And the fixture is reindexed
    Then the digest's sections pair reads stale (hash_changed) in two runs

    Examples:
      | history          | kept             |
      | no check run     | committed        |
      | no check run     | left uncommitted |
      | one check run    | committed        |
      | one check run    | left uncommitted |
