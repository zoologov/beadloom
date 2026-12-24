# Draft requirements for BDL-085, linked to beadloom-6wn4 (UX #540).
# A, B and C stand for distinct Git revisions recorded by a future runner.
# The role IDs are example values. Bind them to the IDs returned by creation.
# Each new session starts with access to the project and one assignment ID only.

Feature: Carry an order-counting change across isolated agent sessions
  Background:
    Given the project "shop" has graph node "shop-order" and a shared tracker
    And work item "ORD-17" must count every order except those with status "cancelled"
    And decision "D1" says equal IDs represent separate rows because imports can reuse IDs
    And only the order counter and its regression tests may change
    And the public signature and stored data must stay unchanged
    And the workflow requires a reviewer distinct from the implementers

  Scenario: ORD-17 goes from Claude Code to Codex to Cursor and closes in a terminal
    Given Claude Code created ORD-17 with the following assignments
      | role        | task     | waits for |
      | Dev         | shop-93c |           |
      | Test        | shop-7nl | shop-93c  |
      | Review      | shop-s3t | shop-7nl  |
      | Tech Writer | shop-d0g | shop-s3t  |
    And the Dev owner committed a failing regression test at revision A
    And these orders produce 3 instead of the expected 2 at A
      | id | status    |
      |  7 | paid      |
      |  7 | pending   |
      |  9 | cancelled |
    When Claude Code publishes checkpoint 12 for "shop-93c" and stops editing
    And the Claude Code session ends
    And Codex opens the project in a fresh session with "shop-93c"
    Then before writing Codex recovers ORD-17, D1 and its reason, the scope and the four IDs
    And Codex verifies A, the test path, the failing result and the unrun checks
    And the next permitted action is to accept checkpoint 12 and reproduce the failure
    When the authorised Codex actor accepts it and reproduces 3 instead of 2
    Then there is exactly one Dev writer and the previous owner cannot append to checkpoint 12
    When Codex implements a paid-or-pending filter at B and the original test passes
    And Dev and Test record their results for B and offer the ready Review assignment
    And the Codex session ends
    And an independent reviewer opens Cursor with "shop-s3t" in a clean checkout
    Then Cursor resolves B, the approved requirement, D1, the diff and the required checks
    And the author's conclusions are withheld until the reviewer records a verdict
    When Cursor checks one "refunded" order and observes 0 instead of 1
    And Cursor records finding R1 against B without editing source files
    Then the work item remains open and final completion is refused
    When the coordinator returns ORD-17 to the existing Dev assignment and reopens Test
    And a fresh Codex session resumes the Dev assignment by ID
    Then Codex recovers R1, B and the original D1 without a pasted message
    When Codex adds the counterexample and excludes only "cancelled" at C
    And Test records passing results for the following inputs at C
      | input                                  | count |
      | paid 7, pending 7, cancelled 9          |     2 |
      | refunded 7                             |     1 |
      | cancelled 9                            |     0 |
      | empty list                             |     0 |
    And Cursor independently verifies C, resolves R1 and approves C
    And Tech Writer records that the existing documents match C without changing the candidate
    Then the review of B is still visible as history
    And closure still waits for the required checks on C
    When the project's required CI checks pass on C
    And an authorised maintainer requests completion in a terminal twice with the same request ID
    Then both responses identify the same completed work item and candidate C
    And the tracker records one completion and the same four assignment IDs
    And the release and merge status are unchanged by completion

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
