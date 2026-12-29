"""The versioned workflow is transport neutral and has no fallback to a legacy writer."""

from __future__ import annotations

import json

import pytest

from tests.support.work_protocol import catalog, cli, mcp


@pytest.fixture
def declared(tmp_path):
    folder = tmp_path / ".beadloom"
    folder.mkdir()
    (folder / "config.yml").write_text("work: {version: 1, project_id: shop}\n", encoding="utf-8")
    return tmp_path


def test_managed_mcp_catalog_is_the_approved_contract(declared):
    from tests.support.repository_root import REPO_ROOT

    root = REPO_ROOT / ".claude/development/docs/features/BDL-085"
    tools = {t.name: t for t in catalog(declared)}
    for operation in ("inspect", "apply"):
        expected = json.loads(
            (root / f"work-{operation}.v1.schema.json").read_text(encoding="utf-8")
        )
        assert tools["work_" + operation].input_schema == expected
    assert "get_context" in tools
    assert not set(tools) & {"task_init", "bead_context", "checkpoint", "complete_bead"}


@pytest.mark.parametrize(
    "request_data",
    [
        {"entry": "start"},
        {"entry": "coordinator"},
        {"entry": "checkpoint"},
        {"entry": "task-init", "key": "ORD-17", "target": "src/shop.py"},
        {"entry": "templates", "document": "ISSUE"},
    ],
)
def test_unbound_reads_have_parity_and_do_not_create_an_index(declared, request_data):
    assert cli(declared, request_data) == mcp(declared, request_data)
    assert not (declared / ".beadloom/beadloom.db").exists()


@pytest.mark.parametrize("name", ["task_init", "bead_context", "checkpoint", "complete_bead"])
def test_direct_legacy_calls_are_denied_before_the_index_opens(declared, name):
    report = mcp(declared, {"key": "ORD-17", "type": "feature"}, name=name)
    assert report["outcome"] == "refused"
    assert not (declared / ".beadloom/beadloom.db").exists()
    assert not (declared / "development").exists()


def test_generated_agent_guide_and_readme_use_the_registered_managed_names(declared):
    from beadloom.onboarding.doc_generator import _generate_beadloom_readme
    from beadloom.onboarding.scanner.agents_md import generate_agents_md

    instructions = generate_agents_md(declared).read_text(encoding="utf-8")
    quickstart = _generate_beadloom_readme(declared, "shop").read_text(encoding="utf-8")
    for doc in (instructions, quickstart):
        assert all(f"`{t.name}`" in doc for t in catalog(declared))
        assert "`task_init`" not in doc and "`complete_bead`" not in doc


def test_empty_request_is_invalid_even_before_activation(declared):
    denied = cli(declared, {}, write=True, entry="coordinator")
    assert denied == mcp(declared, {}, write=True)
    assert denied["outcome"] == "invalid"
    assert not (declared / ".beadloom/beadloom.db").exists()
