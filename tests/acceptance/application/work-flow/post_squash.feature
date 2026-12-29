@bead:beadloom-jcu6 @node:work-flow
Feature: Complete a protected squash and recover the work by ID

  Scenario: A lost reply leaves one squash and one completion
    Given the coordinator has a completion request for an open protected pull request
    When the merge writer squashes the approved candidate and loses its reply
    Then the coordinator can complete and replay the same request exactly once
    And a fresh authenticated session sees the completed task by ID
