# BDL-083 S4, BDL-UX #338 (the third clause), `beadloom-ba9w.31`.
#
# Measured on 2026-10-21 at a202c0e1 over a copy of the monorepo fixture after
# `reindex --full`: `docs polish` gave app-styles "Depends on: entities-metric" and
# entities-metric "Used by: app-styles, ...", so the document the tech-writer refreshes from
# it describes a test as a dependency of the code, the defect the entry names.
#
# The owner's ruling of 2026-10-21, item (5): the node document lists test dependencies under
# a heading of its own. `docs generate` writes declared edges only and a declared edge is never
# a test edge, so the dependencies the document is refreshed from are where they are split.

@bead:beadloom-ba9w.31 @node:doc-generator
Feature: docs polish lists a node's test dependencies apart from its code dependencies

  Background:
    Given the monorepo fixture indexed in full

  Scenario: the polish data keeps a test edge out of the code dependencies
    When the polish data is read as JSON
    Then app-styles depends on nothing in code and on entities-metric in tests
    And entities-metric is used in tests by app-styles and not in code by it
    And the instructions ask for the test dependencies under a heading of their own

  Scenario: the polish text names the test dependencies on a line of their own
    When the polish data is read as text
    Then the block of app-styles reads "Test dependencies: entities-metric"
    And the block of app-styles reads "Depends on: (none)"
