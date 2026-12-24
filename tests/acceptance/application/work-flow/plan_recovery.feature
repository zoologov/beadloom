@bead:beadloom-48b3 @node:work-flow
Feature: Planning decisions survive a change of executor
  Scenario Outline: Only the final decision permits allocation
    Given an isolated <kind> planning session
    When the host approves <stages> and restarts after every decision
    Then the complete chain authorises exactly the submitted graph
    And no tracker assignment has yet been created

    Examples:
      | kind    | stages                     |
      | feature | scope,prd,rfc,context_plan |
      | task    | scope,brief                |

  Scenario: A decision replay cannot approve an edited planning document
    Given an isolated task planning session
    When the host approves scope,brief and restarts after every decision
    And the BRIEF changes after approval
    Then the old receipt remains historical and allocation needs a new decision
