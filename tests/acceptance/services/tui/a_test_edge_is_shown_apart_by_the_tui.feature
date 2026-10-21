# BDL-083 S4, BDL-UX #371, `beadloom-1mpi`.
#
# Measured on 2026-10-21 at 14a68de7 (the code at c20ef172) over a copy of the monorepo
# fixture after `reindex --full`, through a Textual pilot over the terminal dashboard: the
# Explorer's upstream tree of app-styles listed `entities-metric (component) [depends_on]`
# exactly as a code dependency is listed, though only `base.spec.ts` imports the metric
# entity; the node detail counted the edge among `→ 2 outgoing: depends_on(1), part_of(1)`;
# the status bar read `20 edges` and the graph tree `app-styles [2 edges]`, neither saying
# that one of them comes from tests.
#
# The owner's ruling of 2026-10-21 on entry 338, item (5): every reader shows a test edge
# apart from a code edge, and the TUI is a reader. A list holds a test edge under a heading
# of its own, only when one exists; a count of edges says how many of them come from tests.

@bead:beadloom-1mpi @node:tui
Feature: the terminal dashboard shows a test edge apart from a code edge and counts it

  Background:
    Given the monorepo fixture indexed in full

  Scenario: the upstream tree marks a test edge, lists it under a heading of its own and counts it
    When the terminal dashboard explores app-styles
    Then the upstream tree line of entities-metric reads its edge as "[depends_on, from tests]"
    And "app-styles —[depends_on]→ entities-metric" is listed under the upstream tree's "Test edges"
    And the upstream summary counts 1 test edge

  Scenario: the downstream tree marks the same edge from its other end
    When the terminal dashboard explores entities-metric
    Then the downstream tree line of app-styles reads its edge as "[depends_on, from tests]"
    And "app-styles —[depends_on]→ entities-metric" is listed under the downstream tree's "Test edges"
    And the downstream summary counts 1 test edge

  Scenario: the node detail lists a test edge under a group of its own
    When the terminal dashboard explores app-styles
    Then the node detail's connections read "→ 1 outgoing: part_of(1)"
    And "app-styles —[depends_on]→ entities-metric" is listed under the node detail's "Test edges (1)"

  Scenario: the status bar and the graph tree count the edges from tests
    When the terminal dashboard explores app-styles
    Then the status bar reads "20 edges, 1 from tests"
    And the graph tree labels app-styles "[2 edges, 1 from tests]"
    And the graph tree labels widgets-kpi-panel "[4 edges]"

  Scenario: a node reached through code edges only counts zero test edges and has no such heading
    When the terminal dashboard explores widgets-kpi-panel
    Then the upstream tree has no "Test edges" heading
    And the upstream summary counts 0 test edges
    And the node detail has no "Test edges" heading
