@bead:beadloom-sa7s.3 @node:ci-gate
Feature: Protected integration requires evidence for the final candidate

  Scenario: Integration checks the final bytes after a successful review
    Given the trusted writer submitted a verified candidate to the protected verifier
    And review and CI passed for that candidate
    When the base changes before the authorised integration
    Then the target update is refused until the new candidate is verified
    And the old success cannot be used for completion

  Scenario: Skipping the local workflow cannot produce an accepted candidate
    Given the protected project requires a workflow decision
    And a candidate was produced without any Beadloom commands or Git hooks
    When the candidate reaches the protected integration boundary
    Then missing workflow evidence stops integration
    And a neutral or skipped job cannot replace an explicit passing decision

  Scenario: A late claim cannot certify changes made before the process began
    Given the first inspection finds an existing patch inside the requested scope
    And the project requires a failing test recorded before implementation
    When the executor claims the task after the edit and submits a passing test
    Then the existing patch remains attributed to its original state
    And acceptance is refused for missing prior evidence
    And no unrelated local edit is changed

  Scenario Outline: The Gate evaluates evidence independently of the client
    Given the workflow step is mandatory for this project
    And <condition>
    When a clean CI runner evaluates the proposed candidate without the local tracker
    Then the workflow step reports "<outcome>" and the reason
    And the Gate exits <code>
    And no required remote job depends on its own final result

    Examples:
      | condition                                                      | outcome | code |
      | the verified evidence covers all current workflow obligations   | PASS    | 0    |
      | the candidate contains a file outside the approved scope        | FAIL    | 1    |
      | the only review refers to an earlier revision                   | FAIL    | 1    |
      | the PR deletes the mandatory policy without approval            | FAIL    | 1    |
      | only an untrusted evidence file from the PR exists              | ERROR   | 1    |
      | the trusted evidence provider is unavailable                    | ERROR   | 1    |
      | sealed workspace evidence is missing                            | ERROR   | 1    |
      | the isolation record refers to a different candidate            | FAIL    | 1    |

  Scenario: Local Gate success does not close an item
    Given the local Gate passed and the suite is a separate required job
    When an agent asks to complete the item before that job reports
    Then the item stays open and the missing check is named
    And a successful check from an earlier head cannot satisfy it

  Scenario: An unconverted project cannot run an older workflow in the new release
    Given the trusted binding requires a project-wide conversion
    When a caller attempts a workflow mutation in the new release
    Then the result is unavailable with reason "migration_required"
    And inspection and migration diagnostics remain available
    And no old tool, fallback writer or passing workflow result is available
