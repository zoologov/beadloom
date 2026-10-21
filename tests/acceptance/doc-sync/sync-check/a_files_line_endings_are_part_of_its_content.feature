# BDL-083 S4, BDL-UX #370, `beadloom-tvap`.
#
# Measured on 2026-10-21 over a copy of the monorepo fixture with the entry's own Command, by
# `.venv/bin/beadloom` at 9caa52f3: `backend/src/digest/sections.py` converted to CRLF and
# committed, `beadloom reindex --full`, then `beadloom sync-check` twice. Both runs printed the
# pair `stale (hash_changed)` and exited 2, with nothing changed between the reindex and the
# checks. The index stored the sha256 of the file's bytes, and the check hashed the text
# `read_text()` returns after newline translation, so the two hashes of one unchanged CRLF
# file never agreed.
#
# The rule is the owner's ruling of 2026-10-21: the index and the freshness check hash the same
# content, the file's bytes as stored, reached from one function. A line-ending conversion is a
# content change, as it is for git, and a freshly indexed tree reads ok whatever its line
# endings.

@bead:beadloom-tvap @node:sync-check
Feature: a file's line endings are part of the content the index and sync-check hash

  Scenario Outline: a freshly indexed tree reads ok whatever a file's line endings
    Given the monorepo fixture with <file> written with CRLF line endings and committed
    When the fixture is indexed in full
    Then every pair of the digest reads ok in two runs, and each run exits 0

    Examples:
      | file                         |
      | the digest's sections module |
      | the digest's document        |

  Scenario Outline: a change to a CRLF code file reads stale whether or not it was reindexed
    Given the monorepo fixture with the digest's sections module written with CRLF line endings and committed
    And the fixture is indexed in full
    When <change> and the fixture is <reindexed>
    Then the digest's sections pair reads stale (hash_changed) in two runs

    Examples:
      | change                                                     | reindexed     |
      | the digest's sections module is edited                     | not reindexed |
      | the digest's sections module is edited                     | reindexed     |
      | the digest's sections module is converted to LF line endings | not reindexed |
      | the digest's sections module is converted to LF line endings | reindexed     |
