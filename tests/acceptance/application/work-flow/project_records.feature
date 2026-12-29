@bead:beadloom-sa7s.5 @node:work-flow
Feature: Reconcile all mandatory project records on each route

  Scenario Outline: The same project records are mandatory on each route
    Given a new <project> project using the <route> route without client files
    When trusted setup provisions the project and the operator starts planning
    Then the project has ROADMAP.md, Issues.md and a bound Issues directory
    And the templates include ROADMAP, ISSUES and ISSUE without local product names
    And the planner must link the work to an approved outcome before activation
    And the project may start with an empty index and no observations

    Examples:
      | project          | route |
      | order service    | full  |
      | library          | BRIEF |
      | documentation    | BRIEF |

  Scenario: An observation can precede implementation approval
    Given a planner finds a missing requirement before an assignment exists
    When the planner records the observation in the scope submission
    Then the writer records the issue with its project key and evidence
    And no implementation task, priority change or approval is implied

  Scenario: A checkpoint with no new observations still reconciles both records
    Given an assigned task has no change to strategy, status, blockers or known findings
    When the caller submits a checkpoint with an explicit empty issues list
    Then the authority verifies both project records and names the versions checked
    And neither record is rewritten and no issue number is allocated
    And omitting the issues field is rejected

  Scenario: A new client inherits the problem and the approved goal
    Given an independent review of ORD-17 reports a refunded order counted as zero at B
    When the authority records the finding and a replacement executor inspects the task
    Then it resolves the approved outcome and one issue with the expected count of one
    And retrying the same request creates no additional record
    And a verified correction at C keeps the same number and original evidence
    And the roadmap cannot claim a merge or release on test evidence alone

  Scenario: A failed index write cannot silently lose an observation
    Given a numbered issue was written but its index update failed
    When the sender attempts to offer the checkpoint
    Then the authority blocks the transfer and identifies the partial effect
    When the original request resumes after repair
    Then one record and one matching index entry exist for the original number

  Scenario Outline: Mandatory project reconciliation blocks an invalid result
    Given all required code checks pass and <problem>
    When a caller requests completion through the CLI or generic bridge
    Then the workflow Gate identifies the missing or contradictory evidence
    And the item stays open

    Examples:
      | problem                                                          |
      | the roadmap is missing                                           |
      | the approved outcome has been silently reprioritised              |
      | a roadmap milestone contradicts the verified delivery state       |
      | the Issues collection was removed from configuration              |
      | a numbered record has no matching index entry                     |
      | a claimed fix has no current evidence                             |
      | a required finding was omitted by an empty checkpoint list        |
      | an acceptance blocker was deferred without an authorised decision |

  Scenario: An unrelated issue does not block delivery
    Given all required evidence for an item is verified
    And an issue owned by an unrelated outcome is still open
    When the coordinator reconciles both records
    Then the unrelated issue stays open without blocking the current item
