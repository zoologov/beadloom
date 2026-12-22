@node:work-flow
Feature: Bound the forge reads needed to recover an integrated task

  @bead:beadloom-aro7
  Scenario: A replacement coordinator verifies a settled completion by ID
    Given the tracker saved the completion marker but its acknowledgement was lost
    When the replacement coordinator inspects, resumes and reads the completed task
    Then each inspection uses two independent observations of the protected result
    And recovery checks each journal boundary within fourteen observations
    And the original merge and marker remain unique after a fresh session reads by ID

  @bead:beadloom-u4nc
  Scenario: Project records have a separate control channel for the same provider
    Given the tracker saved the completion marker but its acknowledgement was lost
    And the records channel independently verifies the same protected result
    When the replacement coordinator inspects, resumes and reads the completed task
    Then both channels independently check each recovery decision within 25 observations
