@bead:beadloom-jrup @node:work-flow
Feature: Convert the whole project while its writers are fenced

  Scenario Outline: An interruption cannot activate a partial installation
    Given a disposable project with staged, unstaged, ignored and untracked work
    When conversion stops at the <phase> boundary
    Then no normal writer is active
    When another operator resumes the same approved operation
    Then the neutral project has exactly one published epoch
    And the old client bindings are gone and the human rules remain
    And repeating the conversion does not change any file

    Examples:
      | phase     |
      | staged    |
      | bound     |
      | published |

  Scenario: Recovery preserves a later edit
    Given a disposable project with staged, unstaged, ignored and untracked work
    When the operator verifies the conversion and edits an untracked file
    And the operator restores the verified backup into a separate directory
    Then the original repository and private recovery material are intact
    And the newer work remains available for reconciliation
    And no normal writer is active

  Scenario: A stale manifest cannot prove a client file is safe to remove
    Given a disposable project with staged, unstaged, ignored and untracked work
    When a generated role contains an unrecorded human change
    Then the preview reports the owner conflict without changing the source
    And no normal writer is active
