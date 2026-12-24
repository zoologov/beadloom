@bead:beadloom-sa7s.10 @node:ci-gate
Feature: The Gate recommends a repair that preserves the project's workflow

  Scenario: The owner corrects an incomplete flow declaration
    Given a legacy flow file with no architecture
    When the Gate reports the configuration error
    Then the finding calls for a manual correction and a read-only recheck
    And supplying the project's architecture clears the error without accepting the workflow

  Scenario: The operator owns an interrupted conversion
    Given a declared workflow with a remaining client manifest
    When the Gate reports the configuration error
    Then the finding directs the operator to recover the conversion and preserves the manifest
