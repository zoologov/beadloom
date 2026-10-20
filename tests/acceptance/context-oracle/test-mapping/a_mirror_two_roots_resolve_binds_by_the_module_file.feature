# BDL-083 S4, `beadloom-5xrz` (BDL-UX #339).
#
# A test's mirror is resolved under each scan path and each package directly beneath one.
# On the first outside adopter's backend both `src/` and `src/application/` are such roots,
# and `tests/unit/digest/test_sections.py` names a path under each. The S3 version let the
# deeper root win whenever its `digest/` folder held code, whether or not it held
# `sections.py`, and no line said a second root had resolved. The owner's rule of
# 2026-10-20: the module file must exist, or the resolutions are reported and none is bound.

@bead:beadloom-5xrz @node:test-mapping
Feature: A mirror that two code roots resolve binds only where the module file exists

  Scenario: the shallower root binds when only it holds the module file
    Given a backend whose domain digest holds the sections module
    And whose application digest folder holds code but no sections module
    And a unit test laid out under the mirror digest/test_sections.py
    When the index is rebuilt and the contexts of both digest nodes are read
    Then the domain digest names the test and the application digest names none

  Scenario: the module file under both roots binds to neither and the rebuild names both
    Given a backend whose domain digest holds the sections module
    And whose application digest folder holds a sections module as well
    And a unit test laid out under the mirror digest/test_sections.py
    When the index is rebuilt and the contexts of both digest nodes are read
    Then neither digest node names the test
    And the rebuild names both sections modules the test resolved to
