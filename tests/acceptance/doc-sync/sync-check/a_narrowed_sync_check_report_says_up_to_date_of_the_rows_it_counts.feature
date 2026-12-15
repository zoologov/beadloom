# BDL-083 S4, BDL-UX #442, `beadloom-i72n`.
#
# Found by the review `beadloom-d5i5` (pass 2, Major 1) and measured by the coordinator at
# 3ea05391 and by this bead at cd214c6d over a project holding one node in each verdict,
# committed to git. `sync-check --report --ref steady` was headed
# `## Beadloom Doc Sync Report of steady`, counted `ok` 1 and closed
# `All documentation is up to date.` with exit code 0, while `sync-check` over the whole project
# exited 2 over a missing and a stale pair. `--staged` and `--ref steady --staged` over the
# staged steady pair printed the same bare sentence. Over a project whose reference document
# drifted, the same `--ref steady` report withheld the sentence although steady's one row was
# ok: one sentence was decided by the ref's pairs and the project's reference rows, and named
# neither.
#
# The rule: the sentence names the rows it is about with `CheckPopulation.of_clause`, the words
# the heading already carries, and a narrowed sentence is judged over the narrowed pair rows
# alone. The project's reference rows stay in the narrowed report under the line that calls
# them the project's, and they decide the whole-project sentence only.

@bead:beadloom-i72n @node:sync-check
Feature: a narrowed sync-check report says up to date of the rows it counts, in their own words

  Scenario Outline: a narrowed sync-check report over ok rows names those rows in its up-to-date sentence while the project stays red
    Given a project holding one node in each verdict, committed to git with the steady node's document staged
    When the sync-check report is printed with <arguments>
    Then the report exits 0 and its last line before the instrument is "<sentence>"
    And no line of the report says the bare sentence "All documentation is up to date."
    And the plain sync-check over the whole project still exits 2

    Examples:
      | arguments             | sentence                                                       |
      | --ref steady          | All documentation of steady is up to date.                     |
      | --staged              | All documentation of the staged pairs is up to date.           |
      | --ref steady --staged | All documentation of the staged pairs of steady is up to date. |

  Scenario: a sync-check report narrowed to an ok ref says up to date of that ref beside the project's drifted reference document
    Given a project with an ok pair, a reference document whose watched surface drifted and one whose surface did not
    When the sync-check report is printed with --ref steady
    Then the report exits 0 and its last line before the instrument is "All documentation of steady is up to date."
    And the report names the drifted reference document under surface_drift
