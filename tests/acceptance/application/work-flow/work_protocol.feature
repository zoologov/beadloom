@bead:beadloom-3zhx @node:work-flow
Feature: CLI and MCP share one workflow authority

  Scenario: A new client recovers an interrupted activation
    Given an approved order plan with no assigned tasks
    When the CLI loses the reply after the tracker allocates the graph
    And the MCP client inspects one allocated task and resumes the pending request
    Then the CLI returns the original four task IDs on replay
    And the tracker allocated only one graph

  Scenario: A client cannot escalate a read into an unauthorised transition
    Given a scoped developer with a ready order task
    When the CLI submits a claim under the checkpoint command
    Then the request is invalid and has no effects
    When the MCP client adds an actor to that same claim
    Then the request is invalid and has no effects
    When the CLI submits the valid claim to the coordinator
    Then a fresh MCP call returns the same committed receipt
