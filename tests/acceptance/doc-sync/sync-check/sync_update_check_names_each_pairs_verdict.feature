# BDL-083 S4, BDL-UX #394, `beadloom-9r6o`.
#
# Found by `beadloom-597t` on 2026-10-24 and measured on HEAD 6cd53c60 over a project holding
# one node in each verdict `sync-check` prints: `beadloom sync-update <ref> --check` printed
# `[ok]` for a pair the check read missing, unverified or exempt, because it chose its marker
# from two words, and it printed no row for a document the check reads incomplete, because it
# passed the check no section requirements. A pair that blocks the Gate read ok in the one
# command that exists to show a ref's state.
#
# The rule is the family's standing rule: a surface names the pair's own verdict, one reader
# for every surface. `--check` prints each row through the formatter `sync-check` prints it
# with, and closes with a line that counts the ref's rows by verdict.

@bead:beadloom-9r6o @node:sync-check
Feature: sync-update --check names each pair's own verdict, in the words sync-check prints

  Scenario Outline: a ref's rows under --check are the rows sync-check prints for it
    Given a project holding one node in each verdict sync-check prints
    When sync-update --check is run over the node in <verdict>
    Then its rows are the rows sync-check prints for that node
    And a row is marked <marker>
    And its closing line counts 1 <verdict>

    Examples:
      | verdict     | marker         |
      | ok          | [ok]           |
      | stale       | [stale]        |
      | missing     | [missing]      |
      | unverified  | [not verified] |
      | exempt      | [exempt]       |
      | incomplete  | [warn]         |
      | doc_changed | [doc changed]  |

  Scenario: a pair the check does not read ok is not printed ok
    Given a project holding one node in each verdict sync-check prints
    When sync-update --check is run over the node in missing
    Then no row is marked [ok]
