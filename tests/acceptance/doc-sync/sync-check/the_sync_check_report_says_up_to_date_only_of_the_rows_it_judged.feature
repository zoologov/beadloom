# BDL-083 S4, BDL-UX #450 with #440 folded in, `beadloom-tek4`.
#
# Measured at 2f99ca11 by the coordinator and at ee6b229c by this bead over the every-verdict
# fixture: `sync-check --ref excused` prints the excused row as `[exempt] ... (not checked: ...)`,
# and `sync-check --report --ref excused` counts `exempt | 1`, `ok | 0` and closes
# `All documentation of excused is up to date.` with exit code 0. A whole project holding one ok
# and one exempt row closed `All documentation is up to date.`. A report over no pair row at all
# (`--ref` of a node with no pair, an empty `--staged`) ended with its zero-count table and said
# nothing in place of the sentence it withheld.
#
# The owner's ruling of 2026-10-25: 'up to date' is said only of what was judged — ok rows — and
# never of exempt rows; the report states what it did not judge; one rule across
# `sync-check --report` and `sync-update`. A report over judged rows and exempt rows says 'up to
# date' of the judged ones and counts the exempt ones; a report over exempt rows alone says no
# pair was judged; a report over no pair row says no pair was read.

@bead:beadloom-tek4 @node:sync-check
Feature: the sync-check report says up to date only of the rows it judged, and names what it did not judge

  Scenario: a report narrowed to an exempt ref says no pair was judged and does not call it up to date
    Given a project holding one node in each verdict, kept outside git for the judged-rows rule
    When the judged-rows report is printed with --ref excused
    Then the report exits 0 and closes with "No pair judged of excused; 1 row(s) exempt by declaration, not judged."
    And no line of the report says that documentation is up to date

  Scenario: a whole-project report over ok and exempt rows says up to date of the judged rows and counts the exempt ones
    Given a project holding one ok node and one exempt node, kept outside git
    When the judged-rows report is printed over the whole project
    Then the report exits 0 and closes with "All judged documentation is up to date; 1 row(s) exempt by declaration, not judged."

  Scenario: a report over the staged pairs, one ok and one exempt, says up to date of the judged pair alone
    Given a project holding one ok node and one exempt node, committed to git with both documents staged
    When the judged-rows report is printed with --staged
    Then the report exits 0 and closes with "All judged documentation of the staged pairs is up to date; 1 row(s) exempt by declaration, not judged."

  Scenario: a report narrowed to an ok ref keeps its up-to-date sentence word for word
    Given a project holding one node in each verdict, kept outside git for the judged-rows rule
    When the judged-rows report is printed with --ref steady
    Then the report exits 0 and closes with "All documentation of steady is up to date."

  Scenario Outline: a report over no pair row says that no pair was read and nothing judged
    Given <project>
    When the judged-rows report is printed with <arguments>
    Then the report exits 0 and closes with "<sentence>"
    And no line of the report says that documentation is up to date

    Examples:
      | project                                                                                  | arguments | sentence                                              |
      | a project holding one node in each verdict, reindexed after the gone node's code went     | --ref gone | No pair read of gone; nothing judged.                 |
      | a project holding one node in each verdict, kept outside git for the judged-rows rule     | --ref NOPE | No pair read of NOPE; nothing judged.                 |
      | a project holding one ok node and one exempt node, committed to git with nothing staged   | --staged   | No pair read of the staged pairs; nothing judged.     |

  Scenario: sync-update over an exempt ref names the row it left and does not call the ref up to date
    Given a project holding one node in each verdict, kept outside git for the judged-rows rule
    When sync-update is run over excused with no answer to give
    Then it names the excused row as exempt by declaration
    And no line it prints says that the docs of excused are up to date

  Scenario: the plain, porcelain and JSON sync-check over an exempt ref carry none of the report's closing sentences
    Given a project holding one node in each verdict, kept outside git for the judged-rows rule
    When the plain, porcelain and JSON sync-check are run with --ref excused
    Then each exits 0 and no line of any says that documentation is up to date or that a pair was not judged or not read
