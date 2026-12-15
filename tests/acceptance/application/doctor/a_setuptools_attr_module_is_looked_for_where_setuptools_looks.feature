# BDL-083 S4, BDL-UX #501, `beadloom-ycv8`.
#
# Measured on 2026-10-28 at `5d55efbc` over a pyproject.toml declaring `dynamic = ["version"]`
# with `[tool.setuptools.dynamic]` `version = { attr = "VERSION" }`, a root `__init__.py`
# holding `VERSION = "1.0.0"` and `**Current version:** 1.0.0` in CLAUDE.md: doctor read
# `[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did
# not follow (neither src/VERSION/__init__.py nor VERSION/__init__.py exists) — not verified.`
# Setuptools 84.2.1 reads the root `__init__.py` for that attr and builds 1.0.0. Over
# `attr = "app.about.VERSION"` and an existing `app/about.py` the row named
# `src/app/about/__init__.py` and `app/about/__init__.py`, and setuptools reads `app/about.py`.
# The module is now looked for where setuptools looks for it, and a module that is absent is
# named by the files setuptools would read.

@bead:beadloom-ycv8 @node:doctor
Feature: a setuptools attr module is looked for where setuptools looks for it

  Scenario: a bare setuptools attr is compared with VERSION in the root init module
    Given a project whose setuptools attr names "VERSION" and whose file "__init__.py" holds VERSION 1.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the setuptools attr module
    Then the setuptools attr module row reads "[ok] Version claim matches: 1.0.0"

  Scenario: a bare setuptools attr with no init module names the two files setuptools reads
    Given a project whose setuptools attr names "VERSION" and whose file "README.md" holds VERSION 1.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the setuptools attr module
    Then the setuptools attr module row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (neither __init__.py nor __init__/__init__.py exists) — not verified."

  Scenario: a dotted setuptools attr is compared with the module file it names
    Given a project whose setuptools attr names "app.about.VERSION" and whose file "app/about.py" holds VERSION 1.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the setuptools attr module
    Then the setuptools attr module row reads "[ok] Version claim matches: 1.0.0"

  Scenario: a dotted setuptools attr with no module names the module file before the package
    Given a project whose setuptools attr names "app.about.VERSION" and whose file "app/__init__.py" holds VERSION 1.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the setuptools attr module
    Then the setuptools attr module row reads "[info] CLAUDE.md claims version 1.0.0; pyproject.toml declares a dynamic version Beadloom did not follow (neither app/about.py nor app/about/__init__.py exists) — not verified."

  Scenario: a setuptools attr under a package-dir mapping is compared with the mapped module
    Given a project whose setuptools package-dir maps "app" to "lib/app" and whose setuptools attr names "app.VERSION" and whose file "lib/app/__init__.py" holds VERSION 1.0.0, with CLAUDE.md claiming version 1.0.0, indexed
    When beadloom doctor runs over the setuptools attr module
    Then the setuptools attr module row reads "[ok] Version claim matches: 1.0.0"

  @node:agent-prime
  Scenario: the CLAUDE.md version line is written from the root init module of a bare setuptools attr
    Given a project whose setuptools attr names "VERSION" and whose file "__init__.py" holds VERSION 1.0.0, with a project-info region claiming version 9.9.9
    When the CLAUDE.md regions are refreshed over the setuptools attr module
    Then the project-info region holds the version line "- **Current version:** 1.0.0"
