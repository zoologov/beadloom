"""Step implementations for `onboarding/agent-prime/init_scans_the_files_the_index_reads.feature`.

BDL-083 S4, BDL-UX #376 (`beadloom-gzla`). The real `beadloom init --yes` and `beadloom
reindex` run through the CLI on projects written to disk. What init writes is read back from
its `config.yml`, which is what an adopter commits; what the index reads is read from its
`file_index`. Nothing is patched.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../onboarding/agent-prime/init_scans_the_files_the_index_reads.feature")

#: A one-line body each language's grammar parses, by extension.
_BODY: dict[str, str] = {
    ".py": "def run():\n    return 1\n",
    ".mjs": "export function build() { return 1; }\n",
    ".c": "int add(int a, int b) { return a + b; }\n",
    ".rb": "def tool; end\n",
    ".swift": "struct Bridge {}\n",
}


@pytest.fixture
def state() -> dict[str, Any]:
    return {}


def _listed(text: str) -> list[str]:
    return sorted(part.strip().strip('"') for part in text.split(","))


@given(parsers.parse("a project with the files {paths}"))
def _project(tmp_path: Path, state: dict[str, Any], paths: str) -> None:
    root = tmp_path / "project"
    for rel in _listed(paths):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_BODY[path.suffix], encoding="utf-8")
    state["root"] = root


def _run(state: dict[str, Any], *args: str) -> str:
    result = CliRunner().invoke(main, [*args, "--project", str(state["root"])])
    assert result.exit_code == 0, result.output
    return result.output


@when("beadloom init is run without prompts")
def _init(state: dict[str, Any]) -> None:
    state["output"] = _run(state, "init", "--yes")


@when("beadloom reindex is run")
def _reindex(state: dict[str, Any]) -> None:
    _run(state, "reindex")


def _config(root: Path) -> dict[str, Any]:
    loaded: dict[str, Any] = yaml.safe_load(
        (root / ".beadloom" / "config.yml").read_text(encoding="utf-8")
    )
    return loaded


@then(parsers.parse("the scan paths init writes are exactly {paths}"))
def _scan_paths(state: dict[str, Any], paths: str) -> None:
    assert sorted(_config(state["root"])["scan_paths"]) == _listed(paths)


@then(parsers.parse("the languages init writes include {languages}"))
def _languages(state: dict[str, Any], languages: str) -> None:
    written = set(_config(state["root"])["languages"])
    assert set(_listed(languages)) <= written, sorted(written)
    assert ".rb" not in written


@then(parsers.parse("the index reads the code files {paths}"))
def _indexed(state: dict[str, Any], paths: str) -> None:
    with sqlite3.connect(state["root"] / ".beadloom" / "beadloom.db") as conn:
        rows = conn.execute("SELECT path FROM file_index WHERE kind = 'code'").fetchall()
    read = sorted(str(path) for (path,) in rows if not str(path).startswith("__"))
    assert read == _listed(paths)


@then(parsers.parse("init says it did not read {count:d} .swift file"))
def _says_unread(state: dict[str, Any], count: int) -> None:
    assert f"Not read: {count} .swift file outside any Package.swift target" in state["output"]
