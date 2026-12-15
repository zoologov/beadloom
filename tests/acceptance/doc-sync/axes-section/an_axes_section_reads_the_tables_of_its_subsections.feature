# BDL-083 S4, BDL-UX #316, `beadloom-zuby`.
#
# Measured on 2026-10-21 at ff7f4bcd with the entry's own Command. BDL-083's RFC holds its
# `## Axes` tables under seventeen `###` subsections; the reader ended the section at the first
# of them, so `beadloom waves` read `approved = []` with an empty seed, `scope-check --base
# origin/main` called 29 of 29 owned paths outside, and `docs quality` reported
# `empty-section: 0 finding(s)`. BDL-082's RFC, five tables under `### (a)` to `### (e)`, read
# the same way.
#
# The rule is the entry's Expected: the section reads the tables of its `###` subsections, each
# subsection keeping its own derivation block, and a section that reads as zero rows is an
# `empty-section` finding.

@bead:beadloom-zuby @node:axes-section
Feature: an Axes section reads the tables of its subsections

  Scenario: the tables under the subsections are read, each under its own derivation block
    Given a work item whose Axes tables sit under two subsections
    When the Axes section is read back
    Then every row of both tables is read
    And each subsection keeps the seed its own block names

  Scenario: a subsection table without the axes' columns is not read as axes
    Given a work item whose Axes subsection also lists changes in a table of its own
    When the Axes section is read back
    Then only the rows of the axes table are read

  Scenario: a flat Axes section reads as it did
    Given a work item whose Axes section is one table and no subsection
    When the Axes section is read back
    Then every row of the table is read

  Scenario: a section that reads as zero rows is an empty-section finding
    Given a work item whose Axes section carries prose and no table
    When the Axes section is checked
    Then the document is reported as an empty Axes section
