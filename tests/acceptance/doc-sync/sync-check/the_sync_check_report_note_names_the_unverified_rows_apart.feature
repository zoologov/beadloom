# BDL-083 S4, BDL-UX #465 with #461's variant B, `beadloom-x1dl`.
#
# Found by `beadloom-d5i5` pass 3 at 6b62889c and measured by this bead at 0a5324a8 over the
# every-verdict project: the `sync-check --report` note under the status table read
# `the other verdicts count the 8 row(s) the check read: 7 judged, 1 exempt by declaration.`
# while the table held the row `[not verified] unsure: unsure.md <-> src/unsure/unsure.py
# (not checked: no baseline ...)`, and `--report --ref unsure` read
# `the other verdicts count the 1 row(s) the check judged.` over that one row. A row the check
# itself calls not checked was counted as judged.
#
# The owner's ruling of 2026-10-26 (option a): 'judged' covers every row the check reached a
# verdict on — ok, stale, missing, incomplete, doc_changed — and an unverified row and an exempt
# row are named apart, never counted as judged. The owner's ruling of 2026-10-27 (question 6):
# the note says `the N row(s) the check read` over every population, so 'read' is the
# population and 'judged' the rows with a verdict.

@bead:beadloom-x1dl @node:sync-check
Feature: the sync-check report note names the unverified rows apart from the judged ones

  Scenario: the whole-project report over every verdict names its unverified row apart in its note
    Given a project of one node in each verdict, outside git, for the not-verified note
    When the not-verified report is printed over the whole project
    Then the report exits 2 with the read-rows note "the other verdicts count the 8 row(s) the check read: 6 judged, 1 not verified, 1 exempt by declaration."
    And no line of the report counts the unverified row as judged

  Scenario: a report narrowed to an unverified ref counts no judged row in its note and closes with no sentence
    Given a project of one node in each verdict, outside git, for the not-verified note
    When the not-verified report is printed with --ref unsure
    Then the report exits 0 with the read-rows note "the other verdicts count the 1 row(s) the check read: 0 judged, 1 not verified."
    And no line of the report counts the unverified row as judged
    And no sentence closes the report over its unverified row

  Scenario Outline: a whole-project report over unverified rows names them apart from the judged and the exempt ones
    Given a project of the nodes <verdicts>, outside git, for the not-verified note
    When the not-verified report is printed over the whole project
    Then the report exits 0 with the read-rows note "<note>"
    And no line of the report counts the unverified row as judged
    And no sentence closes the report over its unverified row

    Examples:
      | verdicts               | note                                                                                                     |
      | unverified             | the other verdicts count the 1 row(s) the check read: 0 judged, 1 not verified.                          |
      | ok, unverified         | the other verdicts count the 2 row(s) the check read: 1 judged, 1 not verified.                          |
      | ok, unverified, exempt | the other verdicts count the 3 row(s) the check read: 1 judged, 1 not verified, 1 exempt by declaration. |

  Scenario: a report whose every row was judged counts the rows the check read and adds no part
    Given a project of the nodes ok, outside git, for the not-verified note
    When the not-verified report is printed over the whole project
    Then the report exits 0 with the read-rows note "the other verdicts count the 1 row(s) the check read."
    And no line of the report says the check judged a count of rows
