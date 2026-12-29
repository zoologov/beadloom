@bead:beadloom-zv7s @node:work-flow
Feature: Every control is required before the first workflow change
  Scenario Outline: Admission requires all three current control observations
    Given a planning assignment with a bound host
    And observations for transitions <transitions>, integration <integration> and isolation <isolation>
    When the authority evaluates the host prerequisites
    Then preflight is <decision> and no project file is created

    Examples:
      | transitions | integration | isolation | decision |
      | yes         | yes         | yes       | eligible |
      | yes         | yes         | no        | blocked  |
      | yes         | no          | yes       | blocked  |
      | yes         | no          | no        | blocked  |
      | no          | yes         | yes       | blocked  |
      | no          | yes         | no        | blocked  |
      | no          | no          | yes       | blocked  |
      | no          | no          | no        | blocked  |
