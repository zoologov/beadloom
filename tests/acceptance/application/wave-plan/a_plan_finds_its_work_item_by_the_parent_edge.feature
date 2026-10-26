@bead:beadloom-btyv @node:wave-plan
Feature: A wave plan finds its work item by the parent-child edge

  # BDL-UX #458. Measured by the coordinator on 2026-10-26 at cd553f2a and
  # re-measured at 01270602 on bd 1.0.4: `beadloom waves gy2n flt2` printed
  # `no work item in this census contains every bead the plan was asked about` and
  # `running work not compared`, although beadloom-ba9w holds both beads one
  # parent-child edge away; the plan kept the short id while `bd show` resolved it.
  # `beadloom waves beadloom-btyv` printed `every ready bead under beadloom-d5i5 is
  # in this plan`, and beadloom-d5i5 is a review bead with no child.

  Background:
    Given the tracker BDL-UX 458 was measured on

  Scenario: Two sibling beads typed by their short ids are held against their epic and its running work
    When the plan is asked about the beads "gy2n" and "flt2"
    Then the plan's population is held against "beadloom-ba9w"
    And the plan is compared against the running beads "beadloom-btyv, beadloom-d5i5"
    And the plan names its beads "beadloom-flt2, beadloom-gy2n"

  Scenario: A bead a childless review bead blocks on is held against its epic and not the review bead
    When the plan is asked about the beads "beadloom-btyv"
    Then the plan's population is held against "beadloom-ba9w"
    And no line of the plan speaks of a bead under "beadloom-d5i5"
