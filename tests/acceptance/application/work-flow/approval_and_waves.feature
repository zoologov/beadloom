@bead:beadloom-sa7s.5 @node:work-flow
Feature: Resume planning and accountable execution from the verified state

  Scenario: A new client resumes the full approval route
    Given Explore produced a scope with two participating nodes
    And the owner approved the scope, PRD and RFC in Claude Code
    When Codex invokes task-init for the same key
    Then Codex resumes at CONTEXT and PLAN without creating assignments
    When a client tries to create the graph before both documents are approved
    Then the operation is refused without creating any assignment
    When the owner approves the exact CONTEXT and PLAN together
    And the same creation request reaches the CLI and MCP
    Then the tracker holds one parent and the approved children and edges
    And ACTIVE contains the allocated IDs exactly once

  Scenario: A small task also needs approval before allocation
    Given the selected route uses a BRIEF
    When an agent writes Approved in the BRIEF and sends create directly
    Then the authority refuses creation without an authenticated owner decision
    When the owner approves the actual BRIEF and the task scope changes
    Then the old approval cannot activate the edited task

  Scenario: Multiple assignments of one role survive coordinator restart
    Given the approved parent has Dev assignments "dev-search" and "dev-orders"
    And Test depends on both Dev assignments
    When the coordinator resumes after "dev-search" closes
    Then both Dev IDs are recovered separately and only "dev-orders" is ready among the children
    And Test becomes eligible only after "dev-orders" also closes

  Scenario: A coordinator restarts between waves
    Given a Dev assignment is already claimed and an independent assignment is ready
    And both assignments appear in the approved plan
    When a new session resumes the coordinator without native subagents
    Then it preserves the current claim and verification owner
    And it offers only permitted sequential work
    And Test cannot start before all required Dev work completes
    And Review cannot start before Test
    And the local Tech Writer can start after independent approval without the retired CI bot

  Scenario: A coordinator does not reset a repair budget on client change
    Given the initial documentation check failed
    And two of the three allowed documentation repair attempts were consumed
    When the coordinator resumes in another client and the third attempt fails
    Then the failed refs and evidence remain visible
    And no fourth automatic attempt or push is permitted

  Scenario: A checkpoint becomes due without a timer hook
    Given the project requires a checkpoint after five observable work steps or thirty minutes
    And the client cannot deliver a timer event
    When the next managed write arrives thirty-one minutes after the last checkpoint
    Then the authority requires a checkpoint before further progress
    And it reports the unobserved interval
    And a successful checkpoint opens the next permitted action once
