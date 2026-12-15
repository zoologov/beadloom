# BDL-083 S4, BDL-UX #367, `beadloom-awx4`.
#
# Measured on 2026-10-21 at 0ffcb435 with the entry's own Command, `beadloom docs quality`:
# BDL-083's RFC holds its `## Axes` tables under 18 `###` subsections, and `decision-reason`
# reported all 18 (939 rows) NOT CLASSIFIED, judged by nothing; BDL-082's RFC reported its 6
# the same way. The flat table under `## Axes` is judged as an axes table, and the same rows
# one heading deeper were not, while the scope-check has read them since #316.
#
# The rule is the owner's ruling of 2026-10-21: a table under a heading inside `## Axes` is
# placed by the nearest declared heading above it, the section's own, and `decision-reason`
# judges it as that section's table. A subsection declares nothing of its own.

@bead:beadloom-awx4 @node:doc-quality
Feature: a table under a subsection is judged as a table of the section that encloses it

  Scenario: an empty reason under an Axes subsection is reported
    Given a work item whose Axes subsection table leaves one Why cell empty
    When the writing standard is checked against the declared sections
    Then "decision-reason" is reported at the row with the empty Why cell
    And no table is reported as not classified

  Scenario: every row of every subsection table is judged
    Given a work item whose Axes tables sit under two subsections
    When the writing standard is checked against the declared sections
    Then the three axis rows and the one decision row are judged

  Scenario: a table of another kind under an Axes subsection is judged as the section's own
    Given a work item whose Axes subsection also lists changes in a table of its own
    When the writing standard is checked against the declared sections
    Then the two change rows are judged with the three axis rows and the one decision row

  Scenario: a subsection under a heading that declares nothing is not classified
    Given a work item whose reason table sits under a subsection of a Notes heading
    When the writing standard is checked against the declared sections
    Then the table is reported as not classified under its own subsection
