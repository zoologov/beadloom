# BDL-083 S4, BDL-UX #338 (the third clause), `beadloom-ba9w.31`.
#
# Measured on 2026-10-21 at a202c0e1 over a copy of the monorepo fixture after
# `reindex --full`: `why app-styles --format tree` listed
# `entities-metric (component) [depends_on]` under "Upstream (dependencies):" exactly as a
# code dependency is listed, though only `base.spec.ts` imports the metric entity, and its
# Impact Summary counted no edge from tests.
#
# The owner's ruling of 2026-10-21, item (5): `why` shows a test edge under a heading of its
# own. `why` prints a population block, so it counts the test edges it showed apart there,
# zero included.

@bead:beadloom-ba9w.31 @node:why
Feature: why shows a test edge apart from a code edge and counts it

  Background:
    Given the monorepo fixture indexed in full

  Scenario: the tree marks a test edge and lists it under a heading of its own
    When why is read for app-styles as a tree
    Then the tree line of entities-metric reads its edge as "[depends_on, from tests]"
    And "app-styles —[depends_on]→ entities-metric" is listed under "Test edges:"
    And the impact summary counts 1 test edge

  Scenario: a node reached through code edges only counts zero test edges and has no such heading
    When why is read for widgets-kpi-panel as a tree
    Then no "Test edges:" heading is printed
    And the impact summary counts 0 test edges
