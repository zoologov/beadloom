@bead:beadloom-2no4 @node:work-host
Feature: A host reply belongs to the request that produced it

  @bead:beadloom-ogwt
  Scenario: An idle stream accepts a command and its matching reply
    Given a connected host socket
    When a response for the same exchange arrives
    Then the client accepts the acknowledgement

  @bead:beadloom-ogwt
  Scenario: Pending bytes prevent a new command
    Given a connected host socket
    When the host sends data before the request
    Then the client refuses the command before dispatch

  @bead:beadloom-ogwt
  Scenario: An end of stream prevents a new command
    Given a connected host socket
    When the host closes its sending side
    Then the client refuses the command before dispatch

  Scenario: The client times out before a reply arrives
    Given a connected host socket
    When the client times out after sending its first command
    And the host replies late
    Then a second command cannot consume that reply

  Scenario: Another exchange's acknowledgement cannot confirm an operation
    Given a connected host socket
    When a response for the wrong exchange arrives
    Then the client refuses the mismatched response
