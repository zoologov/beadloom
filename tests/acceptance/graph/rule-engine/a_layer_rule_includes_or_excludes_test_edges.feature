# BDL-083 S4, BDL-UX #338, `beadloom-rq15`.
#
# Measured on 2026-10-20 on Beadloom 9.0.0 over copies of the monorepo fixture: `fsd-layers`
# judged 7 of 9 edges, one of them derived from `base.spec.ts` alone; and when the KPI panel's
# spec file imported the app styles, the rule found against `widgets-kpi-panel -> app-styles`
# and `lint --strict` exited 1. The adopter's only remedy was to hide the import from the
# graph, after which the graph saw no dependency at all.
#
# The owner's ruling of 2026-10-21: a layer rule takes `test_edges: include | exclude`, any
# other value a load error; absent, it includes them, so the second case stays a finding;
# the population line names the edges from tests only and the edges excluded whenever the
# rule runs, zero included.

@bead:beadloom-rq15 @node:rule-engine
Feature: a layer rule includes or excludes test edges explicitly

  Scenario: by default a layer rule judges a test edge and says how many it judged
    Given the monorepo fixture indexed and committed
    When the project is linted
    Then fsd-layers judged 7 of 9 live depends_on edges, 1 from tests only, 0 excluded
    And backend-layers judged 2 of 9 live depends_on edges, 1 from tests only, 0 excluded

  Scenario: test_edges exclude leaves the test edge out of the rule and in the graph
    Given the monorepo fixture indexed and committed
    And fsd-layers declares test_edges exclude
    When the project is linted
    Then fsd-layers judged 6 of 8 live depends_on edges, 0 from tests only, 1 excluded
    And the edge from app-styles to entities-metric is still in the graph

  Scenario: a layer violation in a test is a finding unless the rule excludes test edges
    Given the monorepo fixture indexed and committed
    And the KPI panel's spec file imports the app styles
    When the project is linted
    Then lint exits 1 with fsd-layers finding against widgets-kpi-panel to app-styles
    When fsd-layers declares test_edges exclude
    And the project is linted
    Then lint exits 0
    And the edge from widgets-kpi-panel to app-styles is still in the graph

  Scenario: any other value of test_edges is a load error naming the rule
    Given the monorepo fixture indexed and committed
    And fsd-layers declares test_edges sometimes
    When the project is linted
    Then lint fails naming fsd-layers and the values include and exclude
