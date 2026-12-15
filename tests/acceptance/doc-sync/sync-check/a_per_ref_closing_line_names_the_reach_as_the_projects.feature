# BDL-083 S4, BDL-UX #410, `beadloom-3z7d`.
#
# Found by the `d5i5` review on 2026-10-24 and measured on 71f2c0a7 (code 9d5110f4) over a
# project holding one node in each verdict `sync-check` prints. A closing line of
# `sync-update <ref>` counted one ref's rows and then stated the untracked check's reach over
# the whole project in the same sentence, unlabelled:
# `Sync check of gone: 1 row(s): ...; untracked check read: 6 file(s) under 7 source(s), ...`.
# A reader takes the 6 files under 7 sources as the ref's.
#
# The rule is the standing wording rule (#181, #187): a line states the population it ran
# over. On a line that counts one ref's rows, the reach clause says in words that it is the
# project's. A line that counts the project's rows, `sync-check`'s and `sync-update --all`'s,
# states one population and keeps its words.

@bead:beadloom-3z7d @node:sync-check
Feature: a per-ref closing line names the untracked check's reach as the project's

  Scenario Outline: a closing line that counts one ref's rows names the reach as the project's
    Given a project holding one node in each verdict, its reach read by sync-check
    When sync-update is run over the node whose code file is gone with <arguments>
    Then the closing line counts the 1 row of that node
    And it states the reach sync-check read as the project's

    Examples:
      | arguments |
      | --check   |
      | --yes     |

  Scenario Outline: a closing line that counts the project's rows states the reach unlabelled
    Given a project holding one node in each verdict, its reach read by sync-check
    When <command> is run over the whole project
    Then the closing line counts the project's 8 rows
    And it states the reach sync-check read with no label

    Examples:
      | command                 |
      | sync-check              |
      | sync-update --all --yes |
