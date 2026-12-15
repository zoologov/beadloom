# BDL-083 S4, BDL-UX #409, `beadloom-ndzb`.
#
# Found by the `beadloom-d5i5` review on 2026-10-24 and measured over a project holding one
# node in each verdict `sync-check` prints, after the `beadloom reindex` the missing pair's
# remedy names: `sync-check` printed `[warn] gone: gone.md (not checked: no indexed code under
# 'src/gone/')`, and the portal badged the same document `📘 reference — overview/guide, not
# tied to a code symbol`. The node declares `source: src/gone/`, so the document is tied to
# code the index did not find, and the badge said the opposite.
#
# The owner's #390 ruling of 2026-10-24: the badge names the document's verdict in
# `sync-check`'s words, read through one code path, and `reference` is only for a document
# tied to no code. So a document whose node declares a source with no indexed code under it is
# badged `not checked` with the reason `sync-check` prints, read from the same function, and a
# document whose node declares no source stays a reference.

@bead:beadloom-ndzb @node:site-generation
Feature: the portal badges a document sync-check did not check in sync-check's words

  Scenario: a document whose node has no indexed code is badged with sync-check's not-checked reason
    Given a project holding one node in each verdict sync-check prints
    And the project is reindexed, as the missing pair's remedy says
    When the project's portal is generated
    Then the badge of the node in missing names the reason of sync-check's not-checked row for it

  Scenario: a document whose node declares no source stays a reference on the portal
    Given a project holding one node in each verdict sync-check prints
    And a node that declares no source documents a page of its own
    And the project is reindexed, as the missing pair's remedy says
    When the project's portal is generated
    Then sync-check names the sourceless node's document as not checked for declaring no source
    And the sourceless node's document is badged "reference"
