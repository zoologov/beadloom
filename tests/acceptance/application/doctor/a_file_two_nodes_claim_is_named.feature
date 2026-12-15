# BDL-083 S4, BDL-UX #342, `beadloom-kela`.
#
# Measured on 2026-10-16 on an adopter's monorepo and on 2026-10-20 on the monorepo fixture:
# a module annotated to one node inside another node's source directory, and `doctor` named
# neither node. The annotation now decides the owner; the two declarations still disagree,
# and only their author can say which one is wrong.

@bead:beadloom-kela @node:doctor
Feature: doctor names a file two nodes claim

  Scenario: the row names the file, both nodes and the owner, and doctor still exits 0
    Given the monorepo fixture with entries.py annotated to fh-auth, indexed
    When beadloom doctor runs
    Then it exits 0
    And a warning names entries.py, fh-auth and file-history, and says fh-auth owns it
