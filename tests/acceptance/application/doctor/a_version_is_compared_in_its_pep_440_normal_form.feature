# BDL-083 S4, BDL-UX #503, `beadloom-uhbd`.
#
# Measured on 2026-10-28 at `e4f26e35` with hatchling 1.32.4, setuptools 84.2.1 and
# poetry-core 2.5.0 running their own PEP 517 metadata hooks beside Beadloom: under a hatch
# `path` holding `__version__ = "1.0.0-rc1"` hatch names the wheel `1.0.0rc1`, and with
# `**Current version:** 1.0.0rc1` in CLAUDE.md doctor read
# `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 1.0.0-rc1`, the claim read
# only as far as `1.0.0` and the version as written. Over `__version__ = """1.0.0"""` hatch's
# default pattern reads `"` and the build fails, and `setup-rules --refresh` wrote
# `- **Current version:** "`. A static `[project] version = "1.0.0-"` was reported as `1.0.0-`,
# which hatch and setuptools refuse to build. Every version read from a pyproject.toml is now its
# PEP 440 normal form through `packaging.version.Version`, the code the backends build with, and
# a text PEP 440 does not accept is named and never written into CLAUDE.md.

@bead:beadloom-uhbd @node:doctor
Feature: a version read from a pyproject.toml is compared in its PEP 440 normal form

  Scenario: a hatch module's hyphenated pre-release matches a claim of its normal form
    Given a project whose hatch path module holds the dunder version "1.0.0-rc1", with CLAUDE.md claiming the PEP 440 version 1.0.0rc1, indexed
    When beadloom doctor runs over the PEP 440 version claim
    Then the PEP 440 version row reads "[ok] Version claim matches: 1.0.0rc1"

  Scenario: a triple-quoted hatch literal hatch reads as a quote is named and not compared
    Given a project whose hatch path module holds a triple-quoted dunder version "1.0.0", with CLAUDE.md claiming the PEP 440 version 1.0.0, indexed
    When beadloom doctor runs over the PEP 440 version claim
    Then the PEP 440 version row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (the version `"` read from src/app/__init__.py is not a PEP 440 version) — not verified."

  Scenario: a static project version PEP 440 does not accept names the manifest as not read
    Given a project whose pyproject.toml declares the static version "1.0.0-", with CLAUDE.md claiming the PEP 440 version 1.0.0, indexed
    When beadloom doctor runs over the PEP 440 version claim
    Then the PEP 440 version row reads "[info] CLAUDE.md claims version 1.0.0; Beadloom could not read pyproject.toml (the version `1.0.0-` in [project] is not a PEP 440 version) — not verified."

  Scenario: a claim in another spelling of the declared PEP 440 version matches it
    Given a project whose pyproject.toml declares the static version "1.0.0rc1", with CLAUDE.md claiming the PEP 440 version 1.0.0-rc1, indexed
    When beadloom doctor runs over the PEP 440 version claim
    Then the PEP 440 version row reads "[ok] Version claim matches: 1.0.0rc1"

  @node:agent-prime
  Scenario: the CLAUDE.md version line is written in the PEP 440 normal form
    Given a project whose hatch path module holds the dunder version "1.0.0-rc1", with a project-info region claiming the PEP 440 version 1.0.0
    When the CLAUDE.md regions are refreshed over the PEP 440 version
    Then the PEP 440 project-info region holds the line "- **Current version:** 1.0.0rc1"

  @node:agent-prime
  Scenario: a triple-quoted hatch literal writes no version line into CLAUDE.md
    Given a project whose hatch path module holds a triple-quoted dunder version "1.0.0", with a project-info region claiming the PEP 440 version 1.0.0
    When the CLAUDE.md regions are refreshed over the PEP 440 version
    Then the PEP 440 project-info region holds no current version line
