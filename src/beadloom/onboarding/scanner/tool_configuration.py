"""How the project configures a tool it declares: the words a CLAUDE.md tool line may add.

The project-info region names ``ruff`` and ``mypy`` when the project declares them. Until
BDL-UX #488 (``beadloom-b0jl``) it added ``(lint + format)`` and ``--strict`` to every such
line: Beadloom's own toolchain, written as the adopter's. Each word is now read here, from
the configuration the tool itself reads or from a ``.pre-commit-config.yaml`` hook, and the
renderer drops a word this module does not find.

Two sources are read, and a third is not:

* **The tool's configuration file, in the tool's own lookup order.** mypy takes the first of
  ``mypy.ini``, ``.mypy.ini``, ``pyproject.toml`` holding ``[tool.mypy]`` and ``setup.cfg``
  holding ``[mypy]``; ruff the first of ``.ruff.toml``, ``ruff.toml`` and ``pyproject.toml``
  holding ``[tool.ruff]``. A later file is not read once an earlier one is the tool's, because
  the tool does not read it either.
* **A pre-commit hook**: its ``id`` (``ruff``, ``ruff-check``, ``ruff-format``, ``mypy``) and
  its ``args``. The file is structured data and states how the tool runs on every commit.
* **Not read: a command line in a script** — a Makefile, ``tox.ini``, a CI workflow. Finding
  ``mypy --strict`` there means reading a command as text, the substring reading BDL-UX #476
  removed: a target that never runs and a line in a heredoc read the same as one that does.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

import configparser
import re
from typing import TYPE_CHECKING

import yaml

from beadloom.onboarding.scanner.manifest_comments import toml_without_comments
from beadloom.onboarding.scanner.project_facts import _read, _toml_headers, _toml_tables

if TYPE_CHECKING:
    from pathlib import Path

#: The two modes of ruff a linter line can name, in the order the line names them.
LINT = "lint"
FORMAT = "format"
_RUFF_MODES: tuple[str, ...] = (LINT, FORMAT)

_PYPROJECT = "pyproject.toml"
_PRE_COMMIT = ".pre-commit-config.yaml"

#: ruff's own configuration files, read before a ``pyproject.toml`` in this order.
_RUFF_FILES: tuple[str, ...] = (".ruff.toml", "ruff.toml")
_RUFF_TABLE = "tool.ruff"

#: Settings ruff still reads as lint configuration at the top level, from before its
#: ``[lint]`` section (ruff 0.2), as a key or as a table.
_LEGACY_LINT_SETTINGS = frozenset(
    {
        "select",
        "extend-select",
        "ignore",
        "extend-ignore",
        "per-file-ignores",
        "extend-per-file-ignores",
    }
)

#: The hooks ``astral-sh/ruff-pre-commit`` publishes, by the mode each runs.
_RUFF_HOOKS: dict[str, str] = {"ruff": LINT, "ruff-check": LINT, "ruff-format": FORMAT}
_MYPY_HOOK = "mypy"
_STRICT_FLAG = "--strict"

#: mypy's own configuration files, read before a ``pyproject.toml`` in this order.
_MYPY_INI_FILES: tuple[str, ...] = ("mypy.ini", ".mypy.ini")
_SETUP_CFG = "setup.cfg"
_MYPY_SECTION = "mypy"
_MYPY_TABLE = "tool.mypy"
_STRICT = "strict"

#: ``key = value`` on one line of a comment-free TOML body: the key and the value's text.
_TOML_SETTING_RE = re.compile(
    r"^[ \t]*([A-Za-z0-9_][\w.-]*)[ \t]*=[ \t]*(.*?)[ \t]*$", re.MULTILINE
)

#: The quotes a TOML string value is written between.
_QUOTES = "\"'"


# ---------------------------------------------------------------------------
# ruff
# ---------------------------------------------------------------------------


def configured_ruff_modes(project_root: Path) -> tuple[str, ...]:
    """The modes of ruff the project configures or runs as a hook: ``lint``, ``format``, in order.

    Empty when neither its configuration nor a hook names a mode, and the linter line then
    names ruff alone: declaring ruff says the project uses it, not which of the two.
    """
    found = _modes_in_configuration(project_root) | {
        _RUFF_HOOKS[hook] for hook, _args in _pre_commit_hooks(project_root) if hook in _RUFF_HOOKS
    }
    return tuple(mode for mode in _RUFF_MODES if mode in found)


def _modes_in_configuration(project_root: Path) -> set[str]:
    sections = _ruff_sections(project_root)
    if sections is None:
        return set()
    root, tables = sections
    keys = {key for key, _value in _TOML_SETTING_RE.findall(root)}
    found = {mode for mode in _RUFF_MODES if _names_mode(keys | tables, mode)}
    if (keys | tables) & _LEGACY_LINT_SETTINGS:
        found.add(LINT)
    return found


def _names_mode(names: set[str], mode: str) -> bool:
    """Whether a key or a table name is the mode's section or a setting inside it."""
    return any(name == mode or name.startswith(f"{mode}.") for name in names)


def _ruff_sections(project_root: Path) -> tuple[str, set[str]] | None:
    """The file ruff reads: its top-level body and its table names below ruff's own, or ``None``.

    A ruff file that is present and cannot be read is still the one ruff takes, so it answers
    with nothing rather than handing the question to the next file.
    """
    for name in _RUFF_FILES:
        path = project_root / name
        if path.is_file():
            text = _read(path)
            if text is None:
                return "", set()
            return _toml_preamble(text), {header for header, _body in _toml_tables(text)}
    text = _read(project_root / _PYPROJECT)
    if text is None:
        return None
    tables = dict(_toml_tables(text))
    below = {
        header.removeprefix(f"{_RUFF_TABLE}.")
        for header in tables
        if header.startswith(f"{_RUFF_TABLE}.")
    }
    if _RUFF_TABLE not in tables and not below:
        return None
    return tables.get(_RUFF_TABLE, ""), below


def _toml_preamble(text: str) -> str:
    """The comment-free text before a TOML document's first table: its top-level settings."""
    text = toml_without_comments(text)
    headers = _toml_headers(text)
    return text[: headers[0].start()] if headers else text


# ---------------------------------------------------------------------------
# mypy
# ---------------------------------------------------------------------------


def configures_mypy_strict(project_root: Path) -> bool:
    """Whether the configuration mypy reads sets ``strict``, or a mypy hook passes ``--strict``."""
    return _strict_in_configuration(project_root) or any(
        hook == _MYPY_HOOK and _STRICT_FLAG in args
        for hook, args in _pre_commit_hooks(project_root)
    )


def _strict_in_configuration(project_root: Path) -> bool:
    """``strict`` in the first configuration file mypy takes, as mypy reads a boolean.

    mypy passes over a file that does not parse, a ``pyproject.toml`` without ``[tool.mypy]``
    and a ``setup.cfg`` without ``[mypy]``; an ``.ini`` file of its own is taken even without
    the section. ``strict`` is a global setting, so only the global section is read.
    """
    for name in _MYPY_INI_FILES:
        parser = _ini(project_root / name)
        if parser is not None:
            return _ini_strict(parser)
    text = _read(project_root / _PYPROJECT)
    if text is not None and _holds_mypy_table(text):
        body = dict(_toml_tables(text)).get(_MYPY_TABLE, "")
        return any(
            key == _STRICT and _is_true(value) for key, value in _TOML_SETTING_RE.findall(body)
        )
    parser = _ini(project_root / _SETUP_CFG)
    return parser is not None and parser.has_section(_MYPY_SECTION) and _ini_strict(parser)


def _holds_mypy_table(text: str) -> bool:
    """Whether a ``pyproject.toml`` holds ``[tool.mypy]``, a table below it or its overrides."""
    for header in _toml_headers(toml_without_comments(text)):
        name = (header.group("name") or header.group("array") or "").strip()
        if name == _MYPY_TABLE or name.startswith(f"{_MYPY_TABLE}."):
            return True
    return False


def _ini(path: Path) -> configparser.RawConfigParser | None:
    """The INI file at *path*, parsed as mypy parses it, or ``None`` when absent or unparsed."""
    text = _read(path)
    if text is None:
        return None
    parser = configparser.RawConfigParser()
    try:
        parser.read_string(text)
    except configparser.Error:
        return None
    return parser


def _ini_strict(parser: configparser.RawConfigParser) -> bool:
    if not parser.has_option(_MYPY_SECTION, _STRICT):
        return False
    return _is_true(parser.get(_MYPY_SECTION, _STRICT))


def _is_true(value: str) -> bool:
    """A boolean as mypy converts one: a TOML string's quotes dropped, then INI's words."""
    word = value.strip()
    if len(word) >= 2 and word[0] == word[-1] and word[0] in _QUOTES:
        word = word[1:-1]
    return configparser.RawConfigParser.BOOLEAN_STATES.get(word.lower(), False)


# ---------------------------------------------------------------------------
# pre-commit
# ---------------------------------------------------------------------------


def _pre_commit_hooks(project_root: Path) -> list[tuple[str, tuple[str, ...]]]:
    """Each hook of ``.pre-commit-config.yaml`` as ``(id, args)``; none when it is not read."""
    text = _read(project_root / _PRE_COMMIT)
    if text is None:
        return []
    try:
        data = yaml.safe_load(text)
    except yaml.YAMLError:
        return []
    if not isinstance(data, dict):
        return []
    hooks: list[tuple[str, tuple[str, ...]]] = []
    for repo in _mappings(data.get("repos")):
        for hook in _mappings(repo.get("hooks")):
            hook_id, args = hook.get("id"), hook.get("args")
            if isinstance(hook_id, str):
                listed = args if isinstance(args, list) else []
                hooks.append((hook_id, tuple(arg for arg in listed if isinstance(arg, str))))
    return hooks


def _mappings(value: object) -> list[dict[str, object]]:
    """The mappings of a YAML list, anything else in it or around it left out."""
    if not isinstance(value, list):
        return []
    return [item for item in value if isinstance(item, dict)]
