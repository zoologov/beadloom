# BDL-083 S4, BDL-UX #390, `beadloom-ky4s`.
#
# Found by `beadloom-3tnn` on 2026-10-24 and measured on HEAD f990f5f3 over a project holding
# one node in each verdict `sync-check` prints: the portal's published-docs badge called a
# document whose pair is missing, unverified, exempt or changed after the index
# `reference — overview/guide, not tied to a code symbol`, and called a document lacking a
# required section `fresh`, because it read the check without the section requirements the
# command passes. A pair that blocks the Gate read as a guide on the page.
#
# The owner's rule of 2026-10-24, amended after #392: the badge names the document's worst
# recorded verdict, in the order missing > stale > incomplete > unverified > doc_changed > ok;
# `exempt` is named as exempt; `reference` is only for a document tied to no code; the badge
# reads the check with the section requirements `sync-check` passes, so the two are one path.

@bead:beadloom-ky4s @node:site-generation
Feature: the portal's published-docs badge names the document's own verdict

  Scenario Outline: a document's badge names the verdict sync-check gives its pair
    Given a project holding one node in each verdict sync-check prints
    When the project's portal is generated
    Then the published document of the node in <verdict> is badged "<badge>"

    Examples:
      | verdict     | badge        |
      | ok          | fresh        |
      | stale       | stale        |
      | missing     | missing      |
      | unverified  | not verified |
      | exempt      | exempt       |
      | incomplete  | incomplete   |
      | doc_changed | doc changed  |

  Scenario: a document changed after the index names the reindex in sync-check's words
    Given a project holding one node in each verdict sync-check prints
    When the project's portal is generated
    Then the badge of the node in doc_changed carries the sentence sync-check prints for its pair

  Scenario: only a document tied to no code is badged reference
    Given a project holding one node in each verdict sync-check prints
    And the project holds a guide no node declares
    When the project's portal is generated
    Then the guide is badged "reference"
    And no other published document is badged "reference"

  Scenario: every document's badge is the worst verdict sync-check gives it
    Given a project holding one node in each verdict sync-check prints
    When the project's portal is generated
    Then each published document's badge names the worst verdict of its sync-check rows
