# BDL-083 S4, BDL-UX #497, `beadloom-acev`.
#
# Measured on 2026-10-27 on `75b6d3cd`'s src over a pyproject.toml declaring
# `dynamic = ["version"]` with `[tool.setuptools.dynamic]` `version = { attr = "app.VERSION" }`
# and `src/app/__init__.py` holding `__version__ = "9.9.9"` and `VERSION = "1.0.0"`: with
# `**Current version:** 1.0.0` in CLAUDE.md doctor read
# `[warn] Version drift: CLAUDE.md claims 1.0.0, this project declares 9.9.9`, and
# `setup-rules --refresh` rewrote the line to `- **Current version:** 9.9.9`. The manifest names
# `VERSION`; Beadloom read `__version__`. The attribute the `attr` names is now the one read,
# and a module that does not assign it is named for it.

@bead:beadloom-acev @node:doctor
Feature: a setuptools attr version is read for the attribute it names

  Scenario: a setuptools attr naming VERSION is compared with VERSION, not with the dunder version
    Given a project whose setuptools attr names "app.VERSION" in a module holding the dunder version 9.9.9 and VERSION 1.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the setuptools attr claim
    Then the setuptools attr version row reads "[ok] Version claim matches: 1.0.0"

  Scenario: a claim of the dunder version beside a setuptools attr naming VERSION is drift
    Given a project whose setuptools attr names "app.VERSION" in a module holding the dunder version 9.9.9 and VERSION 1.0.0, with CLAUDE.md claiming version 9.9.9, indexed
    When beadloom doctor runs over the setuptools attr claim
    Then the setuptools attr version row reads "[warn] Version drift: CLAUDE.md claims 9.9.9, this project declares 1.0.0"

  Scenario: a module that does not assign the attribute a setuptools attr names is named for it
    Given a project whose setuptools attr names "app.VERSION" in a module holding only the dunder version 9.9.9, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the setuptools attr claim
    Then the setuptools attr version row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (src/app/__init__.py assigns no VERSION) — not verified."

  @node:agent-prime
  Scenario: the CLAUDE.md version line is written from the attribute a setuptools attr names
    Given a project whose setuptools attr names "app.VERSION" in a module holding the dunder version 9.9.9 and VERSION 1.0.0, with a project-info region claiming version 9.9.9
    When the CLAUDE.md regions are refreshed over the setuptools attr version
    Then the project-info region holds the line "- **Current version:** 1.0.0"
