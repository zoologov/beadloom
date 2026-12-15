# BDL-083 S4, BDL-UX #338, `beadloom-rq15`.
#
# Measured on 2026-10-20 on Beadloom 9.0.0 over a copy of the monorepo fixture: the edge
# `app-styles -> entities-metric` was derived from `base.spec.ts` alone, its `extra` read
# `{"derived": "imports"}`, and nothing in the index, the export or any reader told it apart
# from an edge the code itself makes.
#
# The owner's ruling of 2026-10-21: an edge whose importers are all recorded test files
# carries `from_tests` as an attribute of the edge itself, in the index and in the
# federation export, written after the test index in both reindex paths. One importer that
# is not a test makes it a code edge. `ctx`, `why` and `graph` read it from the index.

@bead:beadloom-rq15 @node:import-resolver
Feature: an edge only tests import through is a test edge

  Scenario: an edge derived from a spec file alone is recorded as from tests
    Given the monorepo fixture indexed and committed
    Then the edge from app-styles to entities-metric is recorded as from tests
    And the edge from widgets-kpi-panel to entities-metric is recorded as from code

  Scenario: one importer that is not a test makes it a code edge
    Given the monorepo fixture indexed and committed
    When the app styles' code imports the metric entity too and the index is updated
    Then the edge from app-styles to entities-metric is recorded as from code

  Scenario: a new spec file's edge is a test edge after an incremental reindex as after a full one
    Given the monorepo fixture indexed and committed
    When a new spec file beside the KPI panel imports the app styles and the index is updated
    Then the edge from widgets-kpi-panel to app-styles is recorded as from tests
    And a full reindex of the same tree records the same edges from tests

  Scenario: the export and the readers carry the attribute
    Given the monorepo fixture indexed and committed
    Then the export's edge from app-styles to entities-metric carries from_tests true
    And the export's edge from widgets-kpi-panel to entities-metric carries no from_tests
    And ctx, why and graph each mark the edge from app-styles to entities-metric as from tests
