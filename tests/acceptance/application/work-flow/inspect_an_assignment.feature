@bead:beadloom-ct2e @node:work-flow
Feature: Read an assignment without transferring its ownership
  Scenario: A reviewer with one ID can locate work without the author's account
    Given a project with an order review blocked by a test
    When a fresh caller inspects the review by ID
    Then the caller sees both declared references, the specification and the open blocker
    And the inspection reveals no author conclusions or write capability
