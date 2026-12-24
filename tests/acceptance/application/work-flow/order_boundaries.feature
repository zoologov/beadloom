@bead:beadloom-sa7s.5 @node:work-flow
Feature: Refuse unresolved facts and stale evidence on either transport

  Scenario Outline: An unresolved fact blocks editing
    Given the next session has only the repository and a task ID
    And <problem>
    When the session requests permission to resume
    Then the result identifies <missing> and how to recover it
    And no claim, working file or tracker status changes
    Examples:
      | problem                                                | missing                 |
      | the task belongs to another project                     | the correct project     |
      | the approved scope lists a missing graph node           | the unresolved ref      |
      | both the legacy and configured roots hold a live record | the authoritative root  |
      | only an exported copy of the tracker is reachable       | current ownership       |
      | the sender's uncommitted patch is absent in this clone  | the missing change set  |
      | local changes overlap the incoming patch                | a safe reconciliation   |
      | the client cannot read the required contract version    | a compatible reader     |

  Scenario Outline: Missing authority or stale evidence cannot close ORD-17
    Given revision C is ready for a final decision except that <problem>
    When an executor requests completion
    Then completion is refused with <reason>
    And ORD-17 remains open and the outstanding evidence is named
    Examples:
      | problem                                            | reason                  |
      | the reviewer is the Dev actor using a new client   | independent review due  |
      | only revision B was approved                        | review is stale         |
      | the branch advanced after the last passing run     | checks are stale        |
      | a required check failed                            | named failure           |
      | a required test suite was skipped                  | missing test evidence   |
      | a mandatory check has no reachable runner          | unavailable capability  |
      | the project changed its rules after verification   | policy changed          |

  Scenario: The transport cannot change the decision
    Given the same authorised actor, role, checkpoint, project rules and candidate
    When the actor inspects the task through CLI and MCP in separate sessions
    Then both show the same required facts, missing evidence and next permitted action
    And a client without hooks or subagents can complete its permitted steps sequentially
    And neither interface may waive a required independent review
