# BDL-083 S4, BDL-UX #500, `beadloom-9uia`.
#
# Measured on 2026-10-27 on `fe5868d4`'s src over a pyproject.toml declaring
# `dynamic = ["version"]` with `[tool.hatch.version]` `path = "src/app/__init__.py"`: over a
# module holding `VERSION = "1.0.0"` then `__version__ = "9.9.9"`, with
# `**Current version:** 1.0.0` in CLAUDE.md, doctor read
# `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9` and
# `setup-rules --refresh` rewrote the line to `- **Current version:** 9.9.9`, while hatchling
# 1.32.4 builds `1.0.0`. Over `__version__ = "v1.0.0"` doctor reported `v1.0.0`, and over an
# annotated `__version__: str = "1.0.0"`, which hatch's default pattern matches nowhere, it read
# `[ok] Version claim matches: 1.0.0`. The module is now read as hatch's default pattern reads it.

@bead:beadloom-9uia @node:doctor
Feature: a hatch path version is read by hatch's default pattern

  Scenario: a hatch module assigning VERSION before the dunder version is compared with VERSION
    Given a project whose hatch path module holds VERSION 1.0.0 and then the dunder version 9.9.9, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the hatch path claim
    Then the hatch path version row reads "[ok] Version claim matches: 1.0.0"

  Scenario: a v prefix on a hatch module's dunder version is not part of the version
    Given a project whose hatch path module holds the dunder version "v1.0.0", with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the hatch path claim
    Then the hatch path version row reads "[ok] Version claim matches: 1.0.0"

  Scenario: an annotated dunder version hatch's default pattern does not match is named
    Given a project whose hatch path module holds only an annotated dunder version 1.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the hatch path claim
    Then the hatch path version row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (no line of src/app/__init__.py matches hatch's default version pattern) — not verified."

  @node:agent-prime
  Scenario: the CLAUDE.md version line is written from the version hatch's default pattern reads
    Given a project whose hatch path module holds VERSION 1.0.0 and then the dunder version 9.9.9, with a project-info region claiming version 9.9.9
    When the CLAUDE.md regions are refreshed over the hatch path version
    Then the hatch project-info region holds the line "- **Current version:** 1.0.0"
