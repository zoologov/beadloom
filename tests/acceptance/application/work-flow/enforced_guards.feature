@bead:beadloom-sa7s.3 @node:work-flow
Feature: The writer checks every transition and reconciles interrupted effects

  Scenario Outline: Mandatory guards run inside the transition without an editor
    Given the caller has no hooks or client plugin
    And <condition>
    When the caller requests the next managed transition
    Then the result is <result>
    And the report names the rule, coverage and enforcement point

    Examples:
      | condition                                                       | result                         |
      | the task belongs to another writer                              | a claim conflict               |
      | a direct edit lies outside approved scope                       | refused on candidate comparison |
      | mandatory pre-write isolation is unavailable                    | write role unavailable         |
      | the caller reports an unverified test success                   | missing verified evidence      |
      | a required project check has no configured provider             | blocked with missing capability |
      | a mandatory guard raises or times out                           | an error with no advancement   |
      | the caller submits a review via the checkpoint command          | rejected before any write      |

  Scenario: An interrupted mandatory hook resumes without duplicating effects
    Given a tracker comment was persisted and the required ACTIVE hook failed
    When the operator restarts the coordinator and retries the same request
    Then the writer reconciles the recorded comment before projecting ACTIVE
    And one checkpoint is confirmed and the next role becomes eligible only once

  Scenario Outline: Losing a control during work freezes the operation
    Given an enrolled assignment with a confirmed comment and a pending ACTIVE update
    When the authority loses <control> before writing ACTIVE
    Then the operation stays partial and further work is frozen
    And the authority preserves the comment and revokes existing write access
    When all three controls are restored and the operator reconciles the recorded effects
    Then fresh inspection and authorisation allow only the missing effect to run
    And exactly one checkpoint is confirmed

    Examples:
      | control              |
      | transition authority |
      | protected integration |
      | isolation            |
