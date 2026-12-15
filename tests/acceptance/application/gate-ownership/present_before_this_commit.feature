# BDL-083 S4, beadloom-5hp4 (BDL-UX #400, with #457 folded in); the owner's rule of
# 2026-10-25, given again on 2026-10-27 (question 2, variant (a)).
#
# Measured twice on 9.0.0. `beadloom-ky4s` over 29c19f79: the lint warning
# `features-have-bound-tests` on `doc-shape` was attributed to the bead because its commit
# edited the node's SPEC, while the warning stood on the base too (62 warnings before and
# after). `beadloom-3x0f` over 8d46c1de: `owned by beadloom-3x0f: 1 finding(s), by the files
# its commits changed` over `missing_sections: Features` on the infrastructure README, a
# heading absent at the base a14872c2 and at 8d46c1de alike.

@bead:beadloom-5hp4 @node:gate-ownership
Feature: a finding that holds at the base is present before the commit, and owned by no bead

  The ownership report names the bead whose commits changed a finding's files. A finding
  that already held at the commit the branch's work starts from was not introduced by that
  work, and calling the bead its owner is a false word. So the report runs the same steps
  over that commit and names a finding that holds there too `present before this commit`,
  apart from the bead's own, with both counts on the bead's line and in its JSON claim.

  Scenario: a lint warning that stood on the base when the bead edited its node's SPEC is present before this commit
    Given a project whose base carries a lint warning on a feature node and a README without a heading its peers carry
    And bead bd-1's commit adds a caller to that feature node's SPEC
    And bead bd-1 is claimed
    When the gate reports on the branch
    Then the lint warning on the feature node is present before this commit
    And the report says bd-1 owns no finding: 0 introduced, 1 present before this commit
    And the JSON claim for bd-1 counts 0 introduced and 1 present before this commit

  Scenario: a missing heading that stood on the base when the bead added two lines to the README is present before this commit
    Given a project whose base carries a lint warning on a feature node and a README without a heading its peers carry
    And bead bd-1's commit adds two lines to the README without the heading
    And bead bd-1 is claimed
    When the gate reports on the branch
    Then the missing heading on that README is present before this commit
    And the report says bd-1 owns no finding: 0 introduced, 1 present before this commit
    And the JSON claim for bd-1 counts 0 introduced and 1 present before this commit

  Scenario: a finding the bead's commit introduces stays owned by the bead
    Given a project whose base carries a lint warning on a feature node and a README without a heading its peers carry
    And bead bd-1's commit drops the heading from a README that carried it
    And bead bd-1's commit adds two lines to the README without the heading
    And bead bd-1 is claimed
    When the gate reports on the branch
    Then the missing heading on the README it dropped is owned by bd-1
    And the missing heading on the README that lacked it already is present before this commit
    And the report says bd-1 owns 1 finding introduced and 1 present before this commit
    And the JSON claim for bd-1 counts 1 introduced and 1 present before this commit

  Scenario: a base the gate cannot read is named, and no finding on the bead's files is called owned
    Given a project whose base carries a lint warning on a feature node and a README without a heading its peers carry
    And bead bd-1's commit drops the heading from a README that carried it
    And the branch is cloned with a depth of one commit
    And bead bd-1 is claimed
    When the gate reports on the shallow clone
    Then no finding is owned by bd-1 and every one on its files is not compared
    And the report names why the base was not compared
