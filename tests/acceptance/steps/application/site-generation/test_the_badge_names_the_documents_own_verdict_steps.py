"""Steps for `application/site-generation/the_badge_names_the_documents_own_verdict.feature`.

BDL-083 S4, BDL-UX #390, ``beadloom-ky4s``. Every step runs the real commands through the CLI
— ``docs site`` and ``sync-check`` — over :mod:`tests.support.every_verdict_project`, where
each verdict is produced the way an adopter produces it, and reads the badge from the page the
portal publishes.
"""

from __future__ import annotations

import json
import re
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/site-generation/the_badge_names_the_documents_own_verdict.feature")

#: The owner's order of 2026-10-24, worst first, as this scenario states it: the code under
#: test holds its own copy, and the two must agree. ``unchecked`` (BDL-UX #409) is a row of
#: ``find_unchecked_doc_nodes``, never of the pairs this scenario reads.
_WORST_FIRST = (
    "missing",
    "stale",
    "incomplete",
    "unchecked",
    "unverified",
    "doc_changed",
    "exempt",
    "ok",
)

#: The word a badge names each verdict by.
_BADGE_WORD = {
    "missing": "missing",
    "stale": "stale",
    "incomplete": "incomplete",
    "unverified": "not verified",
    "doc_changed": "doc changed",
    "exempt": "exempt",
    "ok": "fresh",
}

_GUIDE = "guide.md"

_HEAD = re.compile(r"^> \S+ \*\*([^*]+)\*\*")


def _cli(root: Path, *args: str) -> Any:
    return CliRunner().invoke(main, [*args, "--project", str(root)])


@pytest.fixture()
def world(tmp_path: Path) -> dict[str, Any]:
    """One mutable bag the steps share, kept explicit rather than global."""
    return {"workdir": tmp_path}


@given("a project holding one node in each verdict sync-check prints")
def _the_project(world: dict[str, Any]) -> None:
    world["root"] = project.build(world["workdir"] / "proj")


@given("the project holds a guide no node declares")
def _a_guide(world: dict[str, Any]) -> None:
    root: Path = world["root"]
    (root / "docs" / _GUIDE).write_text("# Guide\n\nAn overview.\n", encoding="utf-8")


@when("the project's portal is generated")
def _generate(world: dict[str, Any]) -> None:
    site: Path = world["workdir"] / "site"
    result = _cli(world["root"], "docs", "site", "--out", str(site))
    assert result.exit_code == 0, result.output
    world["site"] = site


def _badge(world: dict[str, Any], doc_path: str) -> str:
    """The badge region of the published copy of *doc_path* (relative to ``docs/``)."""
    text = (world["site"] / "docs" / doc_path).read_text(encoding="utf-8")
    start, end = "<!-- beadloom:badge-start -->", "<!-- beadloom:badge-end -->"
    assert start in text, text
    return text.split(start, 1)[1].split(end, 1)[0].strip()


def _badge_word(world: dict[str, Any], doc_path: str) -> str:
    head = _badge(world, doc_path).splitlines()[0]
    match = _HEAD.match(head)
    assert match is not None, head
    return match.group(1)


def _published(world: dict[str, Any]) -> list[str]:
    docs: Path = world["site"] / "docs"
    return sorted(
        path.relative_to(docs).as_posix()
        for path in docs.rglob("*.md")
        if path.relative_to(docs).as_posix() != "index.md"
    )


@then(parsers.parse('the published document of the node in {verdict} is badged "{word}"'))
def _badged(world: dict[str, Any], verdict: str, word: str) -> None:
    doc_path = project.doc_path(project.REFS[verdict])
    assert _badge_word(world, doc_path) == word, _badge(world, doc_path)


@then("the badge of the node in doc_changed carries the sentence sync-check prints for its pair")
def _the_reindex_sentence(world: dict[str, Any]) -> None:
    ref_id = project.REFS["doc_changed"]
    rows = [
        line
        for line in _cli(world["root"], "sync-check").output.splitlines()
        if line.startswith("  [doc changed] ") and f"] {ref_id}: " in line
    ]
    assert len(rows) == 1, rows
    sentence = rows[0].rsplit(" (", 1)[1].removesuffix(")")
    assert "beadloom reindex" in sentence
    assert sentence in _badge(world, project.doc_path(ref_id))


@then(parsers.parse('the guide is badged "{word}"'))
def _the_guide(world: dict[str, Any], word: str) -> None:
    assert _badge_word(world, _GUIDE) == word, _badge(world, _GUIDE)


@then(parsers.parse('no other published document is badged "{word}"'))
def _no_other(world: dict[str, Any], word: str) -> None:
    others = [doc for doc in _published(world) if doc != _GUIDE]
    assert others
    assert [doc for doc in others if _badge_word(world, doc) == word] == []


@then("each published document's badge names the worst verdict of its sync-check rows")
def _the_worst_verdict(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "sync-check", "--json")
    statuses: dict[str, list[str]] = {}
    for row in json.loads(result.stdout)["pairs"]:
        statuses.setdefault(str(row["doc_path"]), []).append(str(row["status"]))
    for doc_path in _published(world):
        worst = min(statuses[doc_path], key=_WORST_FIRST.index)
        assert _badge_word(world, doc_path) == _BADGE_WORD[worst], (doc_path, statuses[doc_path])
