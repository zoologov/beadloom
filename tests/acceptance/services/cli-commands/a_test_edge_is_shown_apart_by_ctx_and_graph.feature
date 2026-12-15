# BDL-083 S4, BDL-UX #338 (the third clause), `beadloom-ba9w.31`.
#
# Measured on 2026-10-21 at a202c0e1 over a copy of the monorepo fixture after
# `reindex --full`: the edge `app-styles -> entities-metric` is derived from
# `base.spec.ts` alone and the index records it from tests, yet `ctx app-styles` listed it
# under `### Edges` beside the code edges and `beadloom graph` drew it as
# `app_styles -->|depends_on| entities_metric`, the line every code import is drawn as.
#
# The owner's ruling of 2026-10-21, item (5): every reader shows a test edge apart from a
# code edge. `ctx` lists it under a heading of its own; the Mermaid graph marks it.

@bead:beadloom-ba9w.31 @node:cli-commands
Feature: ctx and graph show a test edge apart from a code edge

  Background:
    Given the monorepo fixture indexed in full

  Scenario: ctx lists a test edge under a heading of its own
    When ctx is read for app-styles
    Then the edge from app-styles to entities-metric is listed under "### Test edges"
    And the edge from app-styles to entities-metric is not listed under "### Edges"
    And the edge from widgets-kpi-panel to entities-metric is listed under "### Edges"

  Scenario: the Mermaid graph draws a test edge dotted and says it comes from tests
    When the graph is drawn as Mermaid
    Then the line from app-styles to entities-metric reads "app_styles -.->|depends_on, from tests| entities_metric"
    And the line from widgets-kpi-panel to entities-metric reads "widgets_kpi_panel -->|depends_on| entities_metric"
