@bead:beadloom-ie37 @node:work-flow
Feature: Prepare the dedicated Linux WorkHost without enrolling a writer

  Scenario: The operator can account for missing deployment inputs
    Given the project WorkHost template with no site or private operator values
    When the operator checks those bytes against an independent digest
    Then the check lists the missing bindings and leaves every control unverified

  Scenario: A proposed policy cannot replace an approved input
    Given the project WorkHost template with no site or private operator values
    When the operator checks different bytes against the original digest
    Then the check refuses the input before interpreting its contents
