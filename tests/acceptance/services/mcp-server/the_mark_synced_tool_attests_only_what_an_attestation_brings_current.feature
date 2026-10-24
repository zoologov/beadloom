# BDL-083 S4, BDL-UX #403, `beadloom-9xb1`.
#
# Found by `beadloom-pnpr` on 2026-10-24 and measured on 28a45c20 over a project holding one
# node in each verdict `sync-check` prints. The MCP `mark_synced` tool attested every pair of
# the ref it was given: over a pair whose code file is gone it raised `sqlite3.IntegrityError`
# (NOT NULL `sync_state.code_hash_at_sync`), and it recorded the exempt and doc_changed pairs as
# current, so the doc_changed pair read ok without the reindex that records it.
#
# The rule is the owner's #395 ruling, applied to the MCP surface: one reader and one
# attesting function for every surface. The tool reads the ref through the reader
# `sync-update` reads it through, attests only a stale or an unverified pair, names every
# other row with what clears it and leaves it, and closes with the line `sync-update` closes
# with.

@bead:beadloom-9xb1 @node:mcp-server
Feature: the mark_synced tool attests only what an attestation can bring current

  Scenario Outline: the tool attests a stale or unverified pair and it reads ok after the call
    Given a project holding one node in each verdict sync-check prints
    When the mark_synced tool is called for the node in <verdict>
    Then the tool names the pair as attested
    And sync-check reads every row of that node ok

    Examples:
      | verdict    |
      | stale      |
      | unverified |

  Scenario Outline: a row the tool cannot bring current is named and left as it was
    Given a project holding one node in each verdict sync-check prints
    When the mark_synced tool is called for the node in <verdict>
    Then the tool attests no pair
    And the tool names the row with <remedy>
    And no sync_state row of that node was written
    And sync-check still reads the node <verdict>

    Examples:
      | verdict     | remedy                      |
      | missing     | `beadloom reindex`          |
      | exempt      | exempt from freshness       |
      | doc_changed | `beadloom reindex`          |
      | incomplete  | add the section(s) Features |

  Scenario: a node whose pairs are ok is left alone
    Given a project holding one node in each verdict sync-check prints
    When the mark_synced tool is called for the node in ok
    Then the tool attests no pair
    And the tool names no row
    And no sync_state row of that node was written

  Scenario Outline: the tool closes with the line sync-update closes with
    Given a project holding one node in each verdict sync-check prints
    When the mark_synced tool is called for the node in <verdict>
    Then the tool's summary is the closing line sync-update --yes prints for that node
    And the tool's counts are the node's rows after the call, by verdict

    Examples:
      | verdict |
      | missing |
      | stale   |
