@bead:beadloom-csyd @node:work-flow
Feature: Transfer ORD-17 without a chat transcript

  Scenario: ORD-17 goes from Claude Code to Codex to Cursor and closes in a terminal
    Given a shop with a failing count of 3 instead of 2 at checkpoint 12
      | id | status    |
      |  7 | paid      |
      |  7 | pending   |
      |  9 | cancelled |
    And the task IDs resolve to these original assignments
      | role        | task     | waits for |
      | Dev         | shop-93c |           |
      | Test        | shop-7nl | shop-93c  |
      | Review      | shop-s3t | shop-7nl  |
      | Tech Writer | shop-d0g | shop-s3t  |
    When the incoming developer resumes from the assignment ID
    Then the former writer cannot save another checkpoint
    When a paid-or-pending fix passes the original regression
    Then an independent refunded order returns 0 and the reviewer asks for R1
    When the same assignments return with only cancelled rows excluded
    Then the reviewer verifies the four counts and approves the new revision
      | input                                  | count |
      | paid 7, pending 7, cancelled 9          |     2 |
      | refunded 7                             |     1 |
      | cancelled 9                            |     0 |
      | empty list                             |     0 |
    And completion waits for protected checks and records one result on replay
