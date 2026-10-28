"""The project-info sentence for a section with no fact line names what Beadloom read (#487).

``beadloom-y06r``. When the ``project-info`` region has no line, it holds one sentence. Until
BDL-UX #487 that sentence was always ``Beadloom found no `pyproject.toml`, `package.json` or
`Cargo.toml`, and no `.beadloom/flow.yml` declaring a stack.``, measured on 2026-10-28 at
``3cb37481`` over a ``pyproject.toml`` declaring only ``click`` that the renderer had just read,
over a ``package.json`` that does not parse, over a ``pyproject.toml`` declaring a dynamic
version Beadloom does not follow, over a ``go.mod`` and over a ``flow.yml`` the loader refuses
that lists ``stack: [python]``. The sentence now names the manifests read and what they lack,
each file present that was not read and why, a version declaration Beadloom did not follow,
and why no stack was read; "found no" is left for a project with no manifest at all.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner import render_auto_regions

if TYPE_CHECKING:
    from pathlib import Path

_REGION_START = "<!-- beadloom:auto-start project-info -->\n"
_REGION_END = "<!-- beadloom:auto-end -->"

_CLICK = '[project]\nname = "app"\ndependencies = ["click"]\n'
_JSONC = '{\n  // the web client\n  "name": "app",\n  "version": "1.0.0"\n}\n'
_JSONC_REASON = "not JSON: Expecting property name enclosed in double quotes at line 2, column 3"
_HATCH_PATH = (
    '[build-system]\nrequires = ["hatchling"]\nbuild-backend = "hatchling.build"\n\n'
    '[project]\nname = "app"\ndynamic = ["version"]\ndependencies = ["click"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)
_PYTHON_FLOW = "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\n"
#: A flow.yml listing a stack that the loader refuses, because it names no tool.
_REFUSED_FLOW = "architecture:\n- ddd\nstack:\n- python\n"

_NO_FLOW = "The project has no `.beadloom/flow.yml` file to declare a stack."
_FLOW_REFUSED = (
    "`.beadloom/flow.yml` is not a valid flow configuration, so no stack was read from it."
)
_NO_MANIFEST = (
    "Beadloom found no `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, "
    "`build.gradle` or `pom.xml`."
)
_PYPROJECT_READ = (
    "Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff, "
    "no mypy and no version."
)
_PYPROJECT_READ_NO_VERSION_CLAIM = (
    "Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff "
    "and no mypy."
)


def _write(root: Path, files: dict[str, str | bytes]) -> None:
    for name, body in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(body, bytes):
            path.write_bytes(body)
        else:
            path.write_text(body, encoding="utf-8")


def _region(root: Path) -> str:
    text, _ = render_auto_regions(f"# Instructions\n\n{_REGION_START}{_REGION_END}\n", root)
    start = text.index(_REGION_START) + len(_REGION_START)
    return text[start : text.index(_REGION_END, start)]


def _listed(*sentences: str) -> str:
    return f"- _No project facts listed: {' '.join(sentences)}_\n"


def _read(*sentences: str) -> str:
    return f"- _No project facts read: {' '.join(sentences)}_\n"


#: Each project as its files, and the region the renderer writes for it.
_CASES: dict[str, tuple[dict[str, str | bytes], str]] = {
    "the measured pyproject declaring only click": (
        {"pyproject.toml": _CLICK},
        _listed(_PYPROJECT_READ, _NO_FLOW),
    ),
    "a pyproject declaring pytest-cov, a plugin, and no framework": (
        {"pyproject.toml": '[project]\nname = "app"\ndependencies = ["pytest-cov"]\n'},
        _listed(_PYPROJECT_READ, _NO_FLOW),
    ),
    "a hatch path pyproject declaring a dynamic version": (
        {"pyproject.toml": _HATCH_PATH},
        _listed(
            _PYPROJECT_READ_NO_VERSION_CLAIM,
            "`pyproject.toml` declares a dynamic version Beadloom did not follow "
            "(src/app/__init__.py does not exist).",
            _NO_FLOW,
        ),
    ),
    "a pyproject whose version is not a string": (
        {"pyproject.toml": '[project]\nname = "app"\nversion = 1\ndependencies = ["click"]\n'},
        _listed(
            _PYPROJECT_READ_NO_VERSION_CLAIM,
            "Beadloom read no version from `pyproject.toml` (version is not a string).",
            _NO_FLOW,
        ),
    ),
    "a dynamic version module that is not UTF-8": (
        {
            "pyproject.toml": '[project]\nname = "app"\ndynamic = ["version"]\n\n'
            '[tool.hatch.version]\npath = "src/app/__init__.py"\n',
            "src/app/__init__.py": b'__version__ = "1.0\xff"\n',
        },
        _listed(
            _PYPROJECT_READ_NO_VERSION_CLAIM,
            "Beadloom could not read `src/app/__init__.py` (not UTF-8 text).",
            _NO_FLOW,
        ),
    ),
    "a go.mod, which is no version manifest": (
        {"go.mod": "module example.com/app\n\ngo 1.22\n\nrequire example.com/real v1.0.0\n"},
        _listed(
            "Beadloom read `go.mod`, which declares no test framework Beadloom knows, no ruff "
            "and no mypy.",
            _NO_FLOW,
        ),
    ),
    "a pyproject and a go.mod, both read": (
        {"pyproject.toml": _CLICK, "go.mod": "module example.com/app\n"},
        _listed(
            "Beadloom read `pyproject.toml` and `go.mod`, which declare no test framework "
            "Beadloom knows, no ruff and no mypy.",
            _NO_FLOW,
        ),
    ),
    "a pyproject and a package.json, both read and declaring no version": (
        {"pyproject.toml": _CLICK, "package.json": '{"name": "web"}\n'},
        _listed(
            "Beadloom read `pyproject.toml` and `package.json`, which declare no test framework "
            "Beadloom knows, no ruff, no mypy and no version.",
            _NO_FLOW,
        ),
    ),
    "a Cargo.toml inheriting a workspace version not found": (
        {"Cargo.toml": '[package]\nname = "app"\nversion.workspace = true\n'},
        _listed(
            "Beadloom read `Cargo.toml`, which declares no test framework Beadloom knows, no "
            "ruff and no mypy.",
            "`Cargo.toml` inherits its version from the workspace, which Beadloom did not find "
            "(no [workspace.package] table in Cargo.toml, and Beadloom reads no Cargo.toml above "
            "the project root).",
            _NO_FLOW,
        ),
    ),
    "a package.json that does not parse": (
        {"package.json": _JSONC},
        _read(f"Beadloom could not read `package.json` ({_JSONC_REASON}).", _NO_FLOW),
    ),
    "a pyproject that is not UTF-8": (
        {"pyproject.toml": b'[project]\nname = "app\xff"\n'},
        _read("Beadloom could not read `pyproject.toml` (not UTF-8 text).", _NO_FLOW),
    ),
    "a package.json that does not parse beside a Cargo.toml declaring a version": (
        {"package.json": _JSONC, "Cargo.toml": '[package]\nname = "app"\nversion = "2.0.0"\n'},
        _listed(
            "Beadloom read `Cargo.toml`, which declares no test framework Beadloom knows, no "
            "ruff and no mypy.",
            f"Beadloom could not read `package.json` ({_JSONC_REASON}).",
            _NO_FLOW,
        ),
    ),
    "no manifest and no flow.yml": ({}, _read(_NO_MANIFEST, _NO_FLOW)),
    "no manifest and a flow.yml the loader refuses": (
        {".beadloom/flow.yml": _REFUSED_FLOW},
        _read(_NO_MANIFEST, _FLOW_REFUSED),
    ),
    "the measured pyproject and a flow.yml the loader refuses": (
        {"pyproject.toml": _CLICK, ".beadloom/flow.yml": _REFUSED_FLOW},
        _listed(_PYPROJECT_READ, _FLOW_REFUSED),
    ),
}


@pytest.mark.parametrize("case", list(_CASES))
def test_the_sentence_names_what_was_read_and_what_it_yielded(tmp_path: Path, case: str) -> None:
    files, expected = _CASES[case]
    _write(tmp_path, files)

    assert _region(tmp_path) == expected


@pytest.mark.parametrize(
    "case", [case for case, (_, expected) in _CASES.items() if "facts listed" in expected]
)
def test_a_project_with_a_read_manifest_never_says_found_no(tmp_path: Path, case: str) -> None:
    files, _ = _CASES[case]
    _write(tmp_path, files)

    assert "found no" not in _region(tmp_path)


def test_a_flow_yml_declaring_a_stack_keeps_its_stack_line_over_a_manifest_with_no_fact(
    tmp_path: Path,
) -> None:
    _write(tmp_path, {"pyproject.toml": _CLICK, ".beadloom/flow.yml": _PYTHON_FLOW})

    assert _region(tmp_path) == "- **Stack:** Python — click\n"


def test_a_flow_yml_declaring_a_stack_keeps_its_stack_line_with_no_manifest(
    tmp_path: Path,
) -> None:
    _write(tmp_path, {".beadloom/flow.yml": _PYTHON_FLOW})

    assert _region(tmp_path) == "- **Stack:** Python\n"


def test_a_read_manifest_with_a_fact_line_gets_no_sentence(tmp_path: Path) -> None:
    _write(tmp_path, {"pyproject.toml": '[project]\nname = "app"\nversion = "1.0.0"\n'})

    assert _region(tmp_path) == "- **Current version:** 1.0.0\n"
