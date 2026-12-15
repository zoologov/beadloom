# BDL-083 S4, BDL-UX #392, `beadloom-597t`.
#
# Observed on 2026-10-24 twice, independently: by `beadloom-n2io` over this monorepo fixture,
# and by `beadloom-3tnn` over the 21 pairs of `docs/domains/doc-sync/README.md` after an edit
# to that document alone. On the released 9.0.0 and on the branch at 924ee84d, `beadloom
# sync-check` after an edit to a document, its code untouched, read every pair of the document
# `stale (hash_changed)` and exited 2 until a reindex or a re-attestation recorded the new
# hash. The fact was true and the word was false: `stale` says the code moved after the
# document was last brought current, and here the document moved after the code.
#
# The rule is the owner's of 2026-10-24: such a pair is not stale. Its row reads
# `doc_changed` and names the reindex, the closing line counts it in a bucket of its own, and
# it alone leaves the exit code at 0, since the reindex reads the pair ok. The code edited
# alone, or with the document, is still stale.

@bead:beadloom-597t @node:sync-check
Feature: a document edited after the index, over code that did not move, is not stale

  Scenario: the document edited alone
    Given the monorepo fixture indexed, committed and checked once
    When the digest's document is edited
    Then every pair of the digest's document reads doc_changed and names the reindex
    And the closing line counts the digest's pairs as doc_changed
    And sync-check exits 0

  Scenario: the code edited alone
    Given the monorepo fixture indexed, committed and checked once
    When the digest's sections module is edited
    Then the digest's sections pair reads stale (hash_changed)
    And sync-check exits 2

  Scenario: the document and its code edited together
    Given the monorepo fixture indexed, committed and checked once
    When the digest's document and its sections module are edited together
    Then the digest's sections pair reads stale (hash_changed)
    And the digest's other pairs read doc_changed
    And sync-check exits 2

  Scenario: the document edited alone, then reindexed
    Given the monorepo fixture indexed, committed and checked once
    When the digest's document is edited
    And the fixture is reindexed
    Then the digest's pairs read ok
    And sync-check exits 0
