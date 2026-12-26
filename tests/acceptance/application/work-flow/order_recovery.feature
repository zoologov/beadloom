@bead:beadloom-sa7s.5 @node:work-flow
Feature: Recover an order assignment after a lost response or transfer

  Scenario: A lost creation response does not fork the task graph
    Given the tracker committed all four assignments before the first response was lost
    When a new session repeats the same creation request for ORD-17
    Then it receives the four original IDs, their dependencies and the original document paths
    And a changed goal under the same creation key returns a conflict without overwriting the first

  Scenario: An unavailable tracker leaves no partial project
    Given no assignment or document for ORD-17 exists
    And the tracker is unavailable before creation
    When an executor attempts to create ORD-17
    Then creation fails with the missing prerequisite and no new documents or assignments
    And the existing architecture remains readable

  Scenario: Creation recovers after the tracker commits but document binding fails
    Given the four tracker IDs exist and the first attempt failed while linking ACTIVE
    When a different session retries with the original creation key and intent
    Then it reconnects the original IDs and repairs the missing document binding
    And it preserves the existing BRIEF and all four assignments
    And reopening the Dev task returns its graph refs, decision D1 and both documents

  Scenario: A checkpoint comment alone does not complete a hand-off
    Given the comment for checkpoint 12 was stored but the required ACTIVE update failed
    When a fresh client requests the current task
    Then it sees checkpoint 11 as the last complete version and 12 as partially written
    And it can inspect the comment but cannot accept the incomplete hand-off
    When the designated writer retries the original request after the document is accessible
    Then checkpoint 12 becomes transferable with one comment, one note and one correct task row

  Scenario: Two recipients compete for the same offer
    Given two authorised recipients read checkpoint 12 under the same claim
    When they attempt to accept the offer concurrently
    Then one acceptance succeeds and the other returns the current owner and a conflict
    And a later write with the old claim changes neither the task nor the documents

  @bead:beadloom-04av
  Scenario: Confirm a lost closure after the checkpoint deadline
    Given the tracker closed Dev and lost its reply before the checkpoint deadline
    When the same Dev resumes the reserved closure with fresh controls after thirty minutes
    Then Test is ready and the tracker has closed Dev only once
