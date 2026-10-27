"""The doc-language region names where the language it states came from (BDL-UX #489).

``beadloom-byad``. The region ended ``set by `language: en` in `.beadloom/flow.yml`.`` whenever
the renderer fell back to the default: over a ``flow.yml`` with no ``language:`` key, over a
project with no ``flow.yml``, and over a ``flow.yml`` that does not load. Measured on 2026-10-27
at ``0b30d7f9`` by ``beadloom-b0jl`` and again at ``fe90aed5``; this repository's own
``flow.yml`` carries no ``language:`` key and its CLAUDE.md held the sentence. The region now
names the key when ``flow.yml`` sets one, and names Beadloom's default and the reason when it
does not.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.agentic_flow_setup import templates_root
from beadloom.onboarding.scanner import render_auto_regions

if TYPE_CHECKING:
    from pathlib import Path

_REGION_START = "<!-- beadloom:auto-start doc-language -->\n"
_REGION_END = "<!-- beadloom:auto-end -->"

_RULE = "**Document language:** ALL documents (PRD, RFC, CONTEXT, PLAN, ACTIVE, BRIEF) MUST be"

#: The sentence over a ``flow.yml`` that sets the tag, for a tag and the name it renders as.
_SET = _RULE + " written in {name} — set by `language: {tag}` in `.beadloom/flow.yml`."
_NO_TAG = (
    _RULE + " written in English — Beadloom's default: `.beadloom/flow.yml` sets no "
    "`language:` tag."
)
_NO_FILE = (
    _RULE + " written in English — Beadloom's default: the project has no "
    "`.beadloom/flow.yml` file."
)
_NOT_VALID = (
    _RULE + " written in English — Beadloom's default: `.beadloom/flow.yml` is not a valid "
    "flow configuration, so no language was read from it."
)

#: This repository's ``flow.yml`` as measured, its first four keys: no ``language:`` key.
_MEASURED = (
    "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\nquality:\n- clean-code\n- tdd\n"
)
_VALID = "tools: [claude]\narchitecture: [ddd]\nstack: [python]\n"


def _region(root: Path, flow: str | bytes | None) -> str:
    """The doc-language region rendered over *root* holding *flow* as its ``flow.yml``."""
    (root / ".beadloom").mkdir()
    path = root / ".beadloom" / "flow.yml"
    if isinstance(flow, bytes):
        path.write_bytes(flow)
    elif flow is not None:
        path.write_text(flow, encoding="utf-8")
    text, _changed = render_auto_regions(f"# X\n\n{_REGION_START}{_REGION_END}\n", root)
    start = text.index(_REGION_START) + len(_REGION_START)
    return text[start : text.index(_REGION_END, start)].rstrip("\n")


def test_the_measured_flow_yml_names_the_default_and_not_a_key(tmp_path: Path) -> None:
    """The red case: this repository's ``flow.yml`` sets no ``language:``."""
    assert _region(tmp_path, _MEASURED) == _NO_TAG


def test_a_project_with_no_flow_yml_names_the_default_and_the_missing_file(
    tmp_path: Path,
) -> None:
    assert _region(tmp_path, None) == _NO_FILE


def test_a_flow_yml_path_that_is_a_directory_reads_as_no_file(tmp_path: Path) -> None:
    (tmp_path / ".beadloom" / "flow.yml").mkdir(parents=True)
    text, _changed = render_auto_regions(f"# X\n\n{_REGION_START}{_REGION_END}\n", tmp_path)
    assert _NO_FILE in text


@pytest.mark.parametrize(
    "line",
    ["", "language:\n", "language: ~\n", "language: null\n"],
    ids=["no key", "a key with no value", "a key holding ~", "a key holding null"],
)
def test_a_flow_yml_setting_no_tag_names_the_default(tmp_path: Path, line: str) -> None:
    assert _region(tmp_path, _VALID + line) == _NO_TAG


@pytest.mark.parametrize(
    ("tag", "name"),
    [
        ("en", "English"),
        ("ru", "Russian"),
        ("pt-BR", "Portuguese"),
        ("xx", "xx"),
    ],
)
def test_a_flow_yml_setting_a_tag_names_the_key(tmp_path: Path, tag: str, name: str) -> None:
    """Unchanged since BDL-UX #136: the sentence a project that sets the key has always read."""
    assert _region(tmp_path, f"{_VALID}language: {tag}\n") == _SET.format(name=name, tag=tag)


@pytest.mark.parametrize(
    "flow",
    [
        _VALID + 'language: ""\n',
        _VALID + "language: EN\n",
        _VALID + "language: 42\n",
        _VALID + "language: [en]\n",
        "tools: [claude]\narchitecture: [ddd]\nstack: [cobol]\nlanguage: ru\n",
        "tools: [claude\n",
        "- en\n",
        "",
        b"\xff\xfe",
    ],
    ids=[
        "an empty tag",
        "an upper-case tag",
        "a number",
        "a list",
        "ru beside an unknown stack",
        "not YAML",
        "not a mapping",
        "empty",
        "not UTF-8",
    ],
)
def test_a_flow_yml_that_does_not_load_names_the_default_and_why(
    tmp_path: Path, flow: str | bytes
) -> None:
    assert _region(tmp_path, flow) == _NOT_VALID


@pytest.mark.parametrize(
    "flow",
    [None, _MEASURED, _VALID + "language:\n", _VALID + "language: EN\n", "- en\n"],
    ids=["no flow.yml", "the measured flow.yml", "an empty key", "a refused tag", "refused"],
)
def test_no_default_names_a_key_the_file_does_not_carry(tmp_path: Path, flow: str | None) -> None:
    """The defect's shape, stated over the rendered region rather than over this file's text."""
    region = _region(tmp_path, flow)
    assert "Beadloom's default: " in region
    assert "set by `language:" not in region


def test_the_shipped_core_names_no_language_setting_before_it_is_rendered() -> None:
    """The template's body is a placeholder, worded like the ``project-info`` one beside it.

    It held the rendered sentence of a ``language: en`` key, the defect in the shipped text.
    """
    core = (templates_root() / "CLAUDE.md.txt").read_text(encoding="utf-8")
    start = core.index(_REGION_START) + len(_REGION_START)
    body = core[start : core.index(_REGION_END, start)]
    assert body == (
        "_Generated from THIS project on the next `beadloom setup-agentic-flow` or "
        "`config-check --fix`._\n"
    )
