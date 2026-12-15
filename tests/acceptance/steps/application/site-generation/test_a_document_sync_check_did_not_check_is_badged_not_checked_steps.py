"""Steps for the feature that badges a document sync-check did not check in its words.

The feature file is
`application/site-generation/a_document_sync_check_did_not_check_is_badged_not_checked.feature`.

BDL-083 S4, BDL-UX #409, ``beadloom-ndzb``. Every step runs the real commands through the CLI
— ``reindex``, ``docs site`` and ``sync-check`` — over :mod:`tests.support.every_verdict_project`,
and the badge is read from the page the portal publishes and held against the row
``sync-check`` prints for the same document.
"""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

import pytest
import yaml
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.services.cli import main
from tests.support import every_verdict_project as project

if TYPE_CHECKING:
    from pathlib import Path

scenarios(
    "../../../application/site-generation/"
    "a_document_sync_check_did_not_check_is_badged_not_checked.feature"
)

#: The node that declares no source, and the page it documents.
_SOURCELESS = "sourceless"
_SOURCELESS_DOC = f"{_SOURCELESS}.md"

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


@given("a node that declares no source documents a page of its own")
def _a_sourceless_node(world: dict[str, Any]) -> None:
    root: Path = world["root"]
    graph = root / ".beadloom" / "_graph" / "graph.yml"
    data = yaml.safe_load(graph.read_text(encoding="utf-8"))
    data["nodes"].append(
        {
            "ref_id": _SOURCELESS,
            "kind": "domain",
            "summary": _SOURCELESS,
            "docs": [_SOURCELESS_DOC],
        }
    )
    graph.write_text(yaml.dump(data), encoding="utf-8")
    # The sections its peers carry, so no shape row names the page: its only row is the
    # not-checked one, and the badge is decided by that row alone.
    sections = "\n\n".join(
        f"## {name}\n\nNone." for name in ("Source", "Dependencies", project.LOST_SECTION)
    )
    (root / "docs" / _SOURCELESS_DOC).write_text(
        f"# {_SOURCELESS}\n\nA node of no code.\n\n{sections}\n", encoding="utf-8"
    )


@given("the project is reindexed, as the missing pair's remedy says")
def _reindexed(world: dict[str, Any]) -> None:
    result = _cli(world["root"], "reindex")
    assert result.exit_code == 0, result.output


@when("the project's portal is generated")
def _generate(world: dict[str, Any]) -> None:
    site: Path = world["workdir"] / "site"
    result = _cli(world["root"], "docs", "site", "--out", str(site))
    assert result.exit_code == 0, result.output
    world["site"] = site


def _badge_head(world: dict[str, Any], doc_path: str) -> str:
    """The first line of the badge on the published copy of *doc_path* (relative to ``docs/``)."""
    text = (world["site"] / "docs" / doc_path).read_text(encoding="utf-8")
    start, end = "<!-- beadloom:badge-start -->", "<!-- beadloom:badge-end -->"
    assert start in text, text
    return text.split(start, 1)[1].split(end, 1)[0].strip().splitlines()[0]


def _not_checked_reason(world: dict[str, Any], ref_id: str, doc_path: str) -> str:
    """The reason ``sync-check``'s one ``(not checked: …)`` row for *doc_path* prints."""
    prefix = f"  [warn] {ref_id}: {doc_path} (not checked: "
    rows = [
        line
        for line in _cli(world["root"], "sync-check").output.splitlines()
        if line.startswith(prefix)
    ]
    assert len(rows) == 1, rows
    return rows[0].removeprefix(prefix).removesuffix(")")


@then("the badge of the node in missing names the reason of sync-check's not-checked row for it")
def _the_not_checked_badge(world: dict[str, Any]) -> None:
    ref_id = project.REFS["missing"]
    doc_path = project.doc_path(ref_id)
    reason = _not_checked_reason(world, ref_id, doc_path)
    assert f"'src/{ref_id}/'" in reason, reason
    head = _badge_head(world, doc_path)
    match = _HEAD.match(head)
    assert match is not None, head
    assert match.group(1) == "not checked", head
    assert head.endswith(f"**not checked** — {reason}"), (head, reason)


@then("sync-check names the sourceless node's document as not checked for declaring no source")
def _sync_check_names_it(world: dict[str, Any]) -> None:
    reason = _not_checked_reason(world, _SOURCELESS, _SOURCELESS_DOC)
    assert "declares no source" in reason, reason


@then(parsers.parse('the sourceless node\'s document is badged "{word}"'))
def _the_sourceless_badge(world: dict[str, Any], word: str) -> None:
    head = _badge_head(world, _SOURCELESS_DOC)
    match = _HEAD.match(head)
    assert match is not None, head
    assert match.group(1) == word, head
