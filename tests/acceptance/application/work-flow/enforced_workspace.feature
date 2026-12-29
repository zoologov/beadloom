@bead:beadloom-sa7s.3 @node:work-flow
Feature: The host confines workers and retires the sender

  Scenario Outline: The host blocks direct access outside the workspace
    Given a disposable fixture with protected canaries and an isolated executor
    When <actor> attempts to write the canaries outside the allowed workspace
    Then the host denies the write even with all client and Git hooks absent
    And the protected tree, shared Git refs, tracker, policy and other workspaces are unchanged
    And no writer, signing or publishing credentials are exposed

    Examples:
      | actor                      |
      | the role executor          |
      | its child process          |
      | a candidate test command   |

  Scenario: Protected state remains unchanged by an invalid submission
    Given the executor has a scratch checkout and no access to the protected writer
    When a patch includes an undeclared file
    Then the trusted writer refuses it before updating the protected tree
    And the scratch change is not described as an intercepted edit

  Scenario: A transfer retires the previous workspace
    Given Dev has a verified private workspace containing checkpoint 12
    When the sender offers it and a verified recipient accepts
    Then the original writer generation is revoked before reassignment
    And only the recipient can submit changes from the new workspace
    And the previous client's receipt cannot advance the assignment
