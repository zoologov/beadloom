# BDL-083 S4, BDL-UX #372, `beadloom-e8ds`.
#
# Observed twice on 2026-10-21 on this repository's tree, by two beads that never touched each
# other's files: `sync-update --pair <doc> --code <file>` narrowed to one pair also turned the
# document's other pairs, stale by `symbols_changed`, to ok, and printed only the pair it was
# asked for. Reproduced on the monorepo fixture with one document paired with two stale files.
#
# The rule is the entry's Expected: the command attests exactly the pair it names, never another
# pair of the same document or code file, and its output states how many pairs it attested and
# how many of the document's pairs it left as they were, zero included.

@bead:beadloom-e8ds @node:sync-check
Feature: a narrowed attestation attests only the pair it names

  Scenario: the document's other stale pair stays stale
    Given the monorepo fixture with both pairs of the digest document stale by symbols
    When the pair of the digest document with sections.py is attested by --pair and --code
    Then the pair with sections.py is ok
    And the pair with __init__.py is still stale with symbols_changed
    And sync-check exits 2

  Scenario: the output states the document's population
    Given the monorepo fixture with both pairs of the digest document stale by symbols
    When the pair of the digest document with sections.py is attested by --pair and --code
    Then the output says 1 of the document's 2 pairs was attested and 1 left as they were
