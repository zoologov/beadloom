# BDL-083 S4, BDL-UX #395 and #399, `beadloom-pnpr`.
#
# Found by `beadloom-9r6o` on 2026-10-24 and measured on f990f5f3 over a project holding one
# node in each verdict `sync-check` prints. The modes of `beadloom sync-update` that attest
# judged a ref by `stale` alone: the interactive run printed 'All docs for <ref> are up to
# date.' over a missing, unverified, exempt, incomplete or doc_changed pair; `--yes`, `--pair`
# and `--code` over a pair whose code file is gone crashed with an IntegrityError, exit code 1
# and nothing on stdout; and `--all --yes` never reached a ref whose only bad pair was missing,
# then closed with 'no pair is still stale' while that pair still blocked the Gate.
#
# The rule is the owner's of 2026-10-24. Every mode reads its pairs through the one reader,
# with the section requirements `sync-check` passes, and prints each row through the formatter
# `sync-check` prints it with. It attests only what an attestation can bring current, a stale
# or an unverified pair, and names every other row with what clears it, and leaves it. The
# closing line counts the rows by verdict and states what was attested and what was named.

@bead:beadloom-pnpr @node:sync-check
Feature: sync-update attests only what an attestation can bring current, and names the rest

  Scenario Outline: an attesting run prints the ref's rows as sync-check prints them
    Given a project holding one node in each verdict sync-check prints
    When sync-update <mode> is run over the node in <verdict>
    Then the run exits 0
    And its rows are the rows sync-check printed for that node before the run
    And its closing line counts the node's rows by verdict after the run

    Examples:
      | mode        | verdict     |
      | interactive | missing     |
      | interactive | unverified  |
      | --yes       | missing     |
      | --yes       | incomplete  |
      | --pair      | doc_changed |
      | --code      | exempt      |

  Scenario Outline: a stale or unverified pair is attested and reads ok after the run
    Given a project holding one node in each verdict sync-check prints
    When sync-update <mode> is run over the node in <verdict>
    Then the run exits 0
    And the run names the pair as attested
    And sync-check reads every row of that node ok

    Examples:
      | mode        | verdict    |
      | interactive | stale      |
      | interactive | unverified |
      | --yes       | stale      |
      | --yes       | unverified |
      | --pair      | unverified |
      | --code      | stale      |

  Scenario Outline: a row an attestation cannot bring current is named and left as it was
    Given a project holding one node in each verdict sync-check prints
    When sync-update <mode> is run over the node in <verdict>
    Then the run exits 0
    And the run attests no pair
    And the run names the row with <remedy>
    And sync-check still reads the node <verdict>

    Examples:
      | mode        | verdict     | remedy                          |
      | --yes       | missing     | `beadloom reindex`              |
      | --pair      | missing     | `beadloom reindex`              |
      | --code      | missing     | `beadloom reindex`              |
      | --pair      | doc_changed | `beadloom reindex`              |
      | --code      | exempt      | exempt from freshness           |
      | --pair      | incomplete  | add the section(s) Features     |
      | interactive | missing     | `beadloom reindex`              |

  Scenario: the interactive run does not call a ref up to date while a pair is not ok
    Given a project holding one node in each verdict sync-check prints
    When sync-update interactive is run over the node in missing
    Then the run does not say the node's documents are up to date

  Scenario: --all reaches a ref whose only bad pair is missing, and its closing line counts it
    Given a project holding one node in each verdict sync-check prints
    When sync-update --all --yes is run
    Then the run exits 0
    And the run names the missing node's pair with `beadloom reindex`
    And the run does not say that no pair is still stale
    And its closing line counts 1 missing after the run
