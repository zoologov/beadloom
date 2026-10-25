# BDL-083 S4, BDL-UX #419, `beadloom-qi3l`.
#
# Found by `beadloom-vb4b` on 2026-10-24 and measured by the coordinator at 4c78afcc over a
# project holding one node in each verdict `sync-check` prints. Over the whole project's eight
# rows (2 ok, 1 stale, 1 missing, 1 unverified, 1 exempt, 1 incomplete, 1 doc_changed) the
# `--report` status table counted OK 2, Stale 1 and `Document changed after the index` 1, so
# four rows were invisible. `--report --ref gone`, one missing pair, counted OK 0 and Stale 0
# and closed `All documentation is up to date.` with exit code 2. The heading
# `## Beadloom Doc Sync Report` named neither the ref nor the staging.
#
# The rule is the #395 ruling applied to the report, with the standing wording rule (#181,
# #187): the table carries every verdict the run can give, worst first, zero included; a row
# that needs attention is named under its verdict in the words `sync-check` prints it in; 'up
# to date' is said only when every row is ok or exempt; the heading names the rows it counts
# with the words of `sync-check`'s own lead (#412). Since BDL-UX #442 (`beadloom-i72n`) a
# narrowed report's up-to-date sentence names its rows in the same words: before, `--ref steady`
# closed `All documentation is up to date.` while the whole project exited 2. Since BDL-UX #450
# (`beadloom-tek4`, the owner's ruling of 2026-10-25) 'up to date' is said of ok rows only: an
# exempt row is one the check did not judge, and the sentence names it as such.

@bead:beadloom-qi3l @node:sync-check
Feature: the sync-check report counts every verdict, worst first, and names the rows it counts

  Scenario: the whole-project sync-check report counts every verdict worst first, zero included
    Given a project holding one node in each verdict, kept outside git
    When the sync-check report is printed over the whole project
    Then its status table counts, in this order:
      | verdict     | count |
      | missing     | 1     |
      | stale       | 1     |
      | incomplete  | 1     |
      | unchecked   | 0     |
      | unverified  | 1     |
      | doc_changed | 1     |
      | exempt      | 1     |
      | ok          | 2     |
    And it does not say that all documentation is up to date

  Scenario: each row of the sync-check report that needs attention is named under its verdict in sync-check's words
    Given a project holding one node in each verdict, kept outside git
    When the sync-check report is printed over the whole project
    Then the report names each missing, incomplete, unverified and doc_changed row under its verdict, as sync-check prints the row
    And the report names no ok or exempt row outside its status table

  Scenario: the whole-project sync-check report keeps its heading and its stale-pair section
    Given a project holding one node in each verdict, kept outside git
    When the sync-check report is printed over the whole project
    Then the report opens with the heading it opened with before the verdicts were counted
    And its stale-pair section reads as it read before the verdicts were counted

  Scenario Outline: a narrowed sync-check report names its rows in its heading and in its closing sentence, up to date only over ok rows
    Given a project holding one node in each verdict, committed to git with the moved node's document staged
    When the sync-check report is printed with <arguments>
    Then the report opens with the heading "<heading>"
    And its status table counts <count> <verdict> row(s) and no other row
    And its closing sentence is <sentence>

    Examples:
      | arguments            | heading                                                    | verdict | count | sentence                                                                  |
      | --ref gone           | ## Beadloom Doc Sync Report of gone                        | missing | 1     | none                                                                      |
      | --ref steady         | ## Beadloom Doc Sync Report of steady                      | ok      | 1     | "All documentation of steady is up to date."                              |
      | --ref excused        | ## Beadloom Doc Sync Report of excused                     | exempt  | 1     | "No pair judged of excused; 1 row(s) exempt by declaration, not judged."  |
      | --staged             | ## Beadloom Doc Sync Report of the staged pairs            | stale   | 1     | none                                                                      |
      | --ref moved --staged | ## Beadloom Doc Sync Report of the staged pairs of moved   | stale   | 1     | none                                                                      |

  Scenario: the sync-check report against a git ref counts only the verdicts that mode gives
    Given a project holding one node in each verdict, committed to git with the moved node's document staged
    When the sync-check report is printed with --since HEAD
    Then its status table counts the verdicts stale and ok and no other
