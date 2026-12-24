@bead:beadloom-sa7s.3 @node:work-flow
Feature: Admission precedes any action-specific approval

  Scenario Outline: All three controls are necessary for the first managed write
    Given a project configured for managed work with an authorised planner
    And transitions are <transitions>, integration is <integration> and isolation is <isolation>
    When the planner requests admission to submit a first scope draft
    Then the authority reports "<admission>" before any planning or tracker effect
    And only an eligible request may proceed to action-specific checks
    And diagnostics and authorised template previews remain available

    Examples:
      | transitions | integration | isolation | admission |
      | PASS        | PASS        | PASS      | eligible  |
      | PASS        | PASS        | FAIL      | blocked   |
      | PASS        | FAIL        | PASS      | blocked   |
      | PASS        | FAIL        | FAIL      | blocked   |
      | FAIL        | PASS        | PASS      | blocked   |
      | FAIL        | PASS        | FAIL      | blocked   |
      | FAIL        | FAIL        | PASS      | blocked   |
      | FAIL        | FAIL        | FAIL      | blocked   |

  Scenario Outline: Unproven protection cannot authorise work
    Given a configured project where <gap>
    When a client attempts to submit a plan or claim an assignment through CLI or MCP
    Then the authority names the gap and issues no writable action
    And no draft, claim, tracker record or project file is changed

    Examples:
      | gap                                                               |
      | a required transition guard is skipped                             |
      | the protected verifier is disabled                                 |
      | Git is missing in v1                                               |
      | a linked worktree shares the writer's unrestricted privileges      |
      | the executor holds publication credentials                         |
      | the client supplies its own isolation confirmation                 |
      | a required host proof is stale                                     |
      | the provider cannot verify revocation                              |

  Scenario: Three controls do not replace stage-specific approvals
    Given all three controls pass and the owner has not approved the plan
    When the caller submits a direct creation request
    Then the authority refuses allocation and names the missing decision
    And no tracker assignment exists
