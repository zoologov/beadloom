@bead:beadloom-a51h @node:work-flow
Feature: Recover work across interrupted writes without the previous session

  Scenario: A known task locates the approved graph after a lost response
    Given approved order work without any tracker assignments
    When the tracker stores the graph but loses its creation reply
    And a fresh session recovers the activation by one allocated ID
    Then the original four tasks and three dependencies exist exactly once
    And the working document has one row for every actual ID

  Scenario: The new developer receives only a confirmed checkpoint
    Given approved order work without any tracker assignments
    And a developer owns the activated order task
    When the tracker stores a comment and the checkpoint acknowledgement is lost
    Then the previous checkpoint remains current and transfer is blocked
    When a new session recovers the pending request from the journal
    And the intended recipient accepts the transfer twice with the same request ID
    Then the tracker has one checkpoint comment and one reassignment
    And the former developer cannot write under the old claim
