# BDL-083 S4, BDL-UX #461, `beadloom-b4ql`.
#
# Measured at 064aba91 by this bead over a project of one ok and one exempt row: the
# `sync-check --report` note under the status table read
# `` `unchecked` counts the nodes that declare a document and contribute no pair; the other
# verdicts count the 2 row(s) the check judged. `` and the sentence two lines below read
# `All judged documentation is up to date; 1 row(s) exempt by declaration, not judged.`. One page
# said 'judged' of two rows and 'not judged' of one of them.
#
# The owner's ruling of 2026-10-25: 'judged' is said of the ok rows only, never of an exempt row.
# The note counts what the check read and, when exempt rows are among them, names the judged and
# the exempt ones apart, in the closing sentence's words. Where no row is exempt the note kept
# its bytes until the owner's ruling of 2026-10-27 (question 6), landed by `beadloom-x1dl`:
# the note counts the rows the check read over every population. What 'judged' covers was ruled
# on 2026-10-26 (BDL-UX #465): every row the check reached a verdict on, so an unverified row
# is named apart as well.

@bead:beadloom-b4ql @node:sync-check
Feature: the sync-check report note counts the rows the check read and names the exempt ones apart

  Scenario: a whole-project report over ok and exempt rows counts the read rows in its note and keeps its sentence
    Given a project of one ok node and one exempt node, outside git, for the read-rows note
    When the read-rows report is printed over the whole project
    Then the report exits 0 with the note "the other verdicts count the 2 row(s) the check read: 1 judged, 1 exempt by declaration."
    And it closes with "All judged documentation is up to date; 1 row(s) exempt by declaration, not judged."
    And no line of the report says that an exempt row was judged

  Scenario: a staged report over ok and exempt rows counts the read rows in its note and keeps its sentence
    Given a project of one ok node and one exempt node, committed with both documents staged, for the read-rows note
    When the read-rows report is printed with --staged
    Then the report exits 0 with the note "the other verdicts count the 2 row(s) the check read: 1 judged, 1 exempt by declaration."
    And it closes with "All judged documentation of the staged pairs is up to date; 1 row(s) exempt by declaration, not judged."
    And no line of the report says that an exempt row was judged

  Scenario: a report narrowed to an exempt ref counts no judged row in its note
    Given a project of one node in each verdict, outside git, for the read-rows note
    When the read-rows report is printed with --ref excused
    Then the report exits 0 with the note "the other verdicts count the 1 row(s) the check read: 0 judged, 1 exempt by declaration."
    And it closes with "No pair judged of excused; 1 row(s) exempt by declaration, not judged."
    And no line of the report says that an exempt row was judged

  Scenario: the whole-project report over every verdict counts its exempt row apart in its note
    Given a project of one node in each verdict, outside git, for the read-rows note
    When the read-rows report is printed over the whole project
    Then the report exits 2 with the note "the other verdicts count the 8 row(s) the check read: 6 judged, 1 not verified, 1 exempt by declaration."
    And no line of the report says that an exempt row was judged

  Scenario Outline: a report over no exempt row counts the rows the check read in its note
    Given <project>
    When the read-rows report is printed <arguments>
    Then the report exits 0 with the note "<note>"

    Examples:
      | project                                                         | arguments           | note                                                     |
      | a project of one ok node alone, outside git, for the read-rows note | over the whole project | the other verdicts count the 1 row(s) the check read. |
      | a project of one node in each verdict, outside git, for the read-rows note | with --ref steady   | the other verdicts count the 1 row(s) the check read. |
      | a project of one node in each verdict, outside git, for the read-rows note | with --ref NOPE     | the other verdicts count the 0 row(s) the check read. |

  Scenario: the plain, porcelain and JSON sync-check over ok and exempt rows carry no report note
    Given a project of one ok node and one exempt node, outside git, for the read-rows note
    When the plain, porcelain and JSON sync-check are run over that project
    Then each exits 0 and no line of any carries the report's note under its status table
