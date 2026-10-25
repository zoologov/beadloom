@bead:beadloom-dgaq @node:wave-plan
Feature: A bead serialised against running work does not start beside it

  # BDL-UX #453. Measured by the coordinator on 2026-10-25: at 2f99ca11, with
  # beadloom-m0eg in progress, `beadloom waves beadloom-3x0f beadloom-tek4` printed
  # `2 against 1 running bead(s)` and `Wave 1: beadloom-3x0f`, and 3x0f was launched
  # beside m0eg. At f89629e9 the same pair named in one plan serialised as
  # `beadloom-3x0f | beadloom-m0eg — shared_node: axes-section`. The pair had been
  # compared both times, with one derivation and one comparison; the running
  # conflict was printed at the foot of the plan and moved no bead out of wave 1.

  Background:
    Given the project and the three beads BDL-UX 453 was measured on

  Scenario: A planned bead that shares a node with a running bead is placed after the wave the running bead holds
    Given the bead "beadloom-m0eg" is in progress
    When the plan is asked about the measured beads "beadloom-3x0f" and "beadloom-tek4"
    Then the plan's first line begins "3 wave(s) for 2 bead(s), 1 serialisation(s), 2 against 1 running bead(s)"
    And wave 1 holds no bead of the plan and names "beadloom-m0eg" as in progress
    And "beadloom-3x0f" is placed in wave 2 and "beadloom-tek4" in wave 3
    And the serialisations against running work follow the plan's own, in the plan's words

  Scenario: The same pair named in one plan serialises over the same node
    When the plan is asked about the measured beads "beadloom-m0eg" and "beadloom-3x0f"
    Then the plan's first line begins "2 wave(s) for 2 bead(s), 1 serialisation(s), 0 against 0 running bead(s)"
    And "beadloom-3x0f" is placed in wave 1 and "beadloom-m0eg" in wave 2
    And the plan serialises "beadloom-3x0f | beadloom-m0eg — shared_node: axes-section"
