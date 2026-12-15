"""Steps for the feature: a mirror that two code roots resolve binds by the module file.

The feature file sits under `context-oracle/test-mapping/` beside the other mirror features.

BDL-083 S4, ``beadloom-5xrz`` (BDL-UX #339). Every step runs the real commands —
``reindex`` and ``ctx --json`` through the CLI — against the monorepo fixture's backend
shape written into a temporary directory: a domain at ``backend/src/digest/`` and a feature
at ``backend/src/application/digest/``, two siblings of one service here so each node's
test list is its own.

The project is written here rather than copied from ``tests/fixtures``: the acceptance suite
is copied out of the repository and run standalone, where neither is importable.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from click.testing import CliRunner
from pytest_bdd import given, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../context-oracle/test-mapping/a_mirror_two_roots_resolve_binds_by_the_module_file.feature"
)

TEST = "backend/tests/unit/digest/test_sections.py"
SHALLOW = "backend/src/digest/sections.py"
DEEP = "backend/src/application/digest/sections.py"
_TEST_TEXT = "from digest.sections import Section\n\n\ndef test_render() -> None:\n    pass\n"
_SECTION = "class Section:\n    pass\n"


@pytest.fixture()
def world() -> dict[str, Any]:
    return {}


def _write(root: Path, relative: str, text: str = "") -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _cli(project: Path, *args: str) -> str:
    result = CliRunner().invoke(main, [*args, "--project", str(project)])
    assert result.exit_code == 0, result.output
    return result.output


@given("a backend whose domain digest holds the sections module")
def _given_a_backend(world: dict[str, Any], tmp_path: Path) -> None:
    project = tmp_path / "desk"
    for package in ("application", "application/digest", "digest"):
        _write(project, f"backend/src/{package}/__init__.py")
    _write(project, SHALLOW, _SECTION)
    _write(
        project,
        ".beadloom/config.yml",
        "languages: [.py]\nscan_paths: [backend/src]\ntests:\n  roots: [backend/tests]\n",
    )
    nodes = [
        {"ref_id": "desk", "kind": "service", "summary": "Desk"},
        {"ref_id": "digest", "kind": "domain", "summary": "d", "source": "backend/src/digest/"},
        {
            "ref_id": "application-digest",
            "kind": "feature",
            "summary": "a",
            "source": "backend/src/application/digest/",
        },
    ]
    edges = [
        {"src": "digest", "dst": "desk", "kind": "part_of"},
        {"src": "application-digest", "dst": "desk", "kind": "part_of"},
    ]
    _write(
        project,
        ".beadloom/_graph/services.yml",
        yaml.safe_dump({"nodes": nodes, "edges": edges}, sort_keys=False),
    )
    world["project"] = project


@given("whose application digest folder holds code but no sections module")
def _given_no_deep_module(world: dict[str, Any]) -> None:
    _write(world["project"], "backend/src/application/digest/builder.py", "X = 1\n")


@given("whose application digest folder holds a sections module as well")
def _given_a_deep_module(world: dict[str, Any]) -> None:
    _write(world["project"], DEEP, _SECTION)


@given("a unit test laid out under the mirror digest/test_sections.py")
def _given_the_test(world: dict[str, Any]) -> None:
    _write(world["project"], TEST, _TEST_TEXT)


@when("the index is rebuilt and the contexts of both digest nodes are read")
def _when_rebuilt_and_read(world: dict[str, Any]) -> None:
    project = world["project"]
    world["reindex_output"] = " ".join(_cli(project, "reindex", "--full").split())
    world["named"] = {
        ref_id: json.loads(_cli(project, "ctx", ref_id, "--json"))["tests"]["test_files"]
        for ref_id in ("digest", "application-digest")
    }


@then("the domain digest names the test and the application digest names none")
def _then_the_domain_binds(world: dict[str, Any]) -> None:
    assert world["named"] == {"digest": [TEST], "application-digest": []}


@then("neither digest node names the test")
def _then_neither(world: dict[str, Any]) -> None:
    assert world["named"] == {"digest": [], "application-digest": []}


@then("the rebuild names both sections modules the test resolved to")
def _then_both_named(world: dict[str, Any]) -> None:
    assert (
        f"Test file '{TEST}' mirrors 2 code paths, one under each of 2 roots: {DEEP} and "
        f"{SHALLOW}."
    ) in world["reindex_output"], world["reindex_output"]
