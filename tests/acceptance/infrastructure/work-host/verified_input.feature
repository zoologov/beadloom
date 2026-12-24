@bead:beadloom-zv7s @node:work-host
Feature: Transfer only the approved bytes across the worker boundary
  Scenario: A local edit survives a worker proposal
    Given the authorised source has a committed version and a different local edit
    When the host stages only the approved Git object
    Then the worker sees the committed bytes without other files or Git metadata
    When the stopped worker's proposed change is sealed
    Then the proposal binds the exact path and revision and the local edit survives

  Scenario: A worker cannot introduce an undeclared file
    Given the authorised source has a committed version and a different local edit
    When the host stages only the approved Git object
    And an unexpected file appears beside it
    Then the host refuses the entire proposal and preserves the local edit
