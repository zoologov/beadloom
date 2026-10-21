# BDL-083 S4, BDL-UX #338 (the third clause), `beadloom-ba9w.31`.
#
# Measured on 2026-10-21 at a202c0e1 over a copy of the monorepo fixture after
# `reindex --full`: the portal's data file carried the edge `app-styles -> entities-metric`
# as `{"src", "dst", "kind": "depends_on", "violation": false}`, the shape of every code
# import, and the node page of app-styles listed entities-metric under "Relationships" beside
# its container, though only `base.spec.ts` imports it.
#
# The owner's ruling of 2026-10-21, item (5): the viewer draws a test edge as an edge kind of
# its own with a legend entry, and the generated node document lists test dependencies under a
# heading of its own. The viewer reads the edge from the data file this scenario reads.

@bead:beadloom-ba9w.31 @node:site-generation
Feature: the portal shows a test edge apart from a code edge

  Background:
    Given the monorepo fixture indexed in full
    And its portal generated

  Scenario: the data file marks the edge only tests import through
    Then the data file's edge from app-styles to entities-metric carries from_tests true
    And the data file's edge from widgets-kpi-panel to entities-metric carries no from_tests

  Scenario: a node page lists its test dependencies under a heading of their own
    Then the page of app-styles lists entities-metric under "## Test dependencies"
    And the page of app-styles does not list entities-metric under "## Relationships"
    And the page of entities-metric lists app-styles under "## Test dependencies"
    And the page of entities-metric does not list app-styles under "## Relationships"
