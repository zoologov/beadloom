# BDL-083 S4, BDL-UX #425, `beadloom-rrx9`.
#
# Found by `beadloom-qi3l` on 2026-10-25 from the code, and measured by this bead at 35ad654d
# over a project with one ok pair and two reference documents, `docs/overview.md` watching
# `graph` and `docs/commands.md` watching `cli`, after a node was added to the graph. The plain
# `sync-check` printed `[ok] docs/commands.md (watches=cli)` and `[warn] docs/overview.md
# (surface drift: watches=graph; ...)`, and `--json` counted `surface_drift: 1`. The `--report`
# printed the pair table, `ok 1` and the rest 0, and closed `All documentation is up to date.`:
# no reference row appeared anywhere in it.
#
# The rule is #419's extended to the second population the plain run prints: the report counts
# the project's reference documents beside its pair table, names each drifted one in the line
# `sync-check` prints for it, and says 'up to date' only when every reference row is ok too.
# The reference rows are the project's under every narrowing; #421 decides whether they narrow.
#
# Since BDL-UX #442 (`beadloom-i72n`) the reference rows decide the whole-project sentence only:
# the narrowed report kept the project's drift in its labelled table and withheld its own
# sentence over it, although steady's one row was ok.

@bead:beadloom-rrx9 @node:sync-check
Feature: the sync-check report carries the reference documents the plain run prints

  Scenario: the sync-check report counts the project's reference documents beside its pair table
    Given a project with an ok pair, a reference document whose watched surface drifted and one whose surface did not
    When the sync-check report is printed over that project
    Then the report counts 2 of the project's reference documents, in this order:
      | verdict       | count |
      | surface_drift | 1     |
      | ok            | 1     |

  Scenario: the sync-check report names a drifted reference document as the plain sync-check prints it
    Given a project with an ok pair, a reference document whose watched surface drifted and one whose surface did not
    When the sync-check report is printed over that project
    Then the report names the drifted reference document under surface_drift, as the plain sync-check prints its row
    And the report names no reference document whose surface did not drift

  Scenario: the sync-check report does not say up to date beside a drifted reference document
    Given a project with an ok pair, a reference document whose watched surface drifted and one whose surface did not
    When the sync-check report is printed over that project
    Then the report does not say that all documentation is up to date

  Scenario: the sync-check report says up to date when every reference document is clean
    Given a project with an ok pair and a reference document whose watched surface did not drift
    When the sync-check report is printed over that project
    Then the report counts 1 of the project's reference documents, in this order:
      | verdict       | count |
      | surface_drift | 0     |
      | ok            | 1     |
    And the report says that all documentation is up to date

  Scenario: a sync-check report narrowed to one ref still counts the project's reference documents
    Given a project with an ok pair, a reference document whose watched surface drifted and one whose surface did not
    When the sync-check report is printed with --ref steady
    Then the report counts 2 of the project's reference documents, in this order:
      | verdict       | count |
      | surface_drift | 1     |
      | ok            | 1     |
    And the report says "All documentation of steady is up to date."
