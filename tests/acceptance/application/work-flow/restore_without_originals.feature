@bead:beadloom-wrxc @node:work-flow
Feature: Recover the frozen installation after loss of its original directories

  Scenario: The verified vault survives the loss of both inputs
    Given a verified conversion with a later edit and a separately recorded inventory
    When both original directories become unavailable
    And the fenced operator restores from the surviving vault
    Then both recovered directories match the independently recorded inventory
    And neither original directory is recreated and the later edit is intact
