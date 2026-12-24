@bead:beadloom-kc5g @node:work-flow
Feature: The authority verifies every role before completion

  Scenario: Review returns a candidate to its original assignments
    Given the implementation and test roles finished on revision B
    When an independent reviewer requests changes for R1
    And the coordinator resumes and returns the work
    Then the original developer task is ready and Test is still blocked
    When the same assignments verify revision C and resolve R1
    Then both rounds survive and the approved revision is C

  Scenario: The local workflow check has no circular dependency on hosted checks
    Given the implementation and test roles finished on revision B
    When review and documentation finish without changing B
    Then the detached workflow check passes before the remote suite reports
    And a skipped remote suite prevents completion
    When all protected checks pass and the maintainer submits completion twice
    Then exactly one work receipt exists for the original assignments
