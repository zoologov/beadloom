"""What the TARGET project declares about itself — read from its own manifests.

Separate from :mod:`beadloom.onboarding.scanner.claude_md` on purpose. That
module's one responsibility is *rendering a marked region*; this one's is
*reading a fact out of somebody else's project*, and the two failed together
once already: the version bullet in the composed ``CLAUDE.md`` was filled from
:func:`beadloom.application.doctor.get_actual_version`, which returns
**Beadloom's** ``__version__`` — correctly, since it exists to diagnose
Beadloom's own drift (BDL-UX #92) — and rendered it inside the section
describing the *adopter's* project (BDL-UX #183).

Two rules hold everywhere in here:

* **Read the project, never ourselves.** Nothing in this module may consult
  ``beadloom.__version__``, our package layout, or anything else true of this
  repository. Every returned value comes from a file under ``project_root``.
* **Unknown is not zero.** A fact that cannot be determined is ``None`` and the
  caller renders nothing. A plausible-looking substitute is worse than a gap,
  because a gap is visibly a gap and a substitute is read as measured.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from packaging.version import InvalidVersion, Version

from beadloom.onboarding.scanner.manifest_comments import (
    TOML_STRING_PATTERN,
    groovy_without_comments,
    ruby_without_block_comments,
    toml_without_comments,
    xml_without_comments,
)
from beadloom.onboarding.scanner.setuptools_attr import setuptools_attr_lookup

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

#: ``version = "1.2.3"`` in a TOML table, captured. Deliberately a regex rather
#: than a TOML parse: ``tomllib`` is 3.11+, this package supports 3.10, and the
#: only thing needed is one scalar out of one known table.
_TOML_VERSION_RE = re.compile(r'^\s*version\s*=\s*["\']([^"\']+)["\']', re.MULTILINE)

#: Tables whose ``version`` key declares the project's own version, in the order
#: a Python project declares them. ``[tool.poetry]`` is included because Poetry
#: projects have no ``[project]`` table at all.
_PYPROJECT_TABLES: tuple[str, ...] = ("[project]", "[tool.poetry]")


def _table_body(text: str, table: str) -> str | None:
    """The body of ``table`` (written ``[name]``) in a TOML document, or ``None`` when absent.

    Read through :func:`_toml_tables`, so a header after indentation is found and a later
    indented header ends the body. Until BDL-UX #480 the header was looked for at the start
    of a line only: an indented ``[project]`` declared no version, and the ``version`` of an
    indented table after ``[project]`` was read as the project's.
    """
    name = table.removeprefix("[").removesuffix("]")
    return next((body for header, body in _toml_tables(text) if header == name), None)


#: How a manifest is decoded: UTF-8, a leading byte-order mark dropped. The mark is no text of
#: the manifest; read as text it hid a TOML manifest's first table and made a ``package.json``
#: fail to parse, so each read as declaring nothing (BDL-UX #478).
_MANIFEST_ENCODING = "utf-8-sig"


def _read(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        return path.read_text(encoding=_MANIFEST_ENCODING)
    except (OSError, UnicodeDecodeError):
        # Unreadable is unknown, not absent — but the caller's only honest
        # action is the same one either way: render nothing.
        return None


@dataclass(frozen=True)
class UnreadManifest:
    """A file a project fact is read from, present and not read by Beadloom, and why.

    The file is a manifest, or the module a ``dynamic`` version is read from, named by its
    path relative to the project root.
    """

    file: str
    reason: str


class _NotParsedError(ValueError):
    """A manifest that does not parse in its own syntax, or holds a value of the wrong type.

    The message says why, and is the reason an :class:`UnreadManifest` carries.
    """


def _manifest_text(
    path: Path, file: str, encoding: str = _MANIFEST_ENCODING
) -> str | UnreadManifest:
    """The text of the present file at ``path``, or why it was not read, naming it ``file``."""
    try:
        return path.read_text(encoding=encoding)
    except UnicodeDecodeError:
        return UnreadManifest(file, "not UTF-8 text")
    except OSError as exc:
        return UnreadManifest(file, f"cannot be opened: {exc.strerror or exc}")


def _json_object(text: str) -> dict[str, object]:
    """A ``package.json``'s top level; a file that is no JSON object does not parse.

    JSON has no comments, so a ``//`` line makes the file fail to parse, as do a trailing
    comma and an empty file (BDL-UX #478).
    """
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        reason = f"not JSON: {exc.msg} at line {exc.lineno}, column {exc.colno}"
        raise _NotParsedError(reason) from exc
    if not isinstance(data, dict):
        raise _NotParsedError("not a JSON object")
    return data


class _VersionFileNotReadError(Exception):
    """The module a ``dynamic`` version is read from is present and was not read."""

    def __init__(self, unread: UnreadManifest) -> None:
        super().__init__(unread.reason)
        self.unread = unread


#: Why a ``version`` the manifest holds is not read: its value is a number, a table or ``null``.
_NOT_A_STRING = "version is not a string"

#: A ``version`` key in a TOML table, its value up to the end of the line. A dotted key
#: (``version.workspace = true``) makes the version a table.
_TOML_VERSION_KEY_RE = re.compile(r"^\s*version\s*(?:=\s*(?P<value>.*)|\.)", re.MULTILINE)


def _toml_version(body: str) -> str | None:
    """The ``version`` string of one TOML table body, or ``None`` when it holds none.

    A ``version`` whose value is not a string does not declare one and is not read. An empty
    string declares no version.
    """
    key = _TOML_VERSION_KEY_RE.search(body)
    if key is None:
        return None
    value = key.group("value")
    if value is None or not value.startswith(('"', "'")):
        raise _NotParsedError(_NOT_A_STRING)
    match = _TOML_VERSION_RE.match(body, key.start())
    return match.group(1) if match is not None else None


def version_normal_form(text: str) -> str | None:
    """The PEP 440 normal form of ``text``, or ``None`` when PEP 440 does not accept it.

    Computed by ``packaging.version.Version``, the code hatchling, setuptools and poetry-core
    build a distribution's version with: ``1.0.0-rc1`` and ``1.0.0RC1`` give ``1.0.0rc1``, a
    leading ``v`` and surrounding whitespace are no part of the version, and ``1.0.0-`` or ``"``
    is no version, so each of those backends refuses to build it (BDL-UX #503).
    """
    try:
        return str(Version(text))
    except InvalidVersion:
        return None


def _not_a_version(text: str, where: str) -> str:
    """Why the version text read ``where`` is not followed: PEP 440 does not accept it."""
    return f"the version `{text}` {where} is not a PEP 440 version"


def _pyproject_version(text: str, project_root: Path) -> str | None:
    """The version ``pyproject.toml`` declares, in its PEP 440 normal form.

    The first table declaring a version gives it, then a ``dynamic`` version. A static text PEP
    440 does not accept is a manifest the build refuses, so the manifest is named as not read.
    Until BDL-UX #503 (``beadloom-uhbd``) the text was the version as written: ``1.0.0-rc1``
    where the build names ``1.0.0rc1``, and ``1.0.0-``, which no build accepts.
    """
    for table in _PYPROJECT_TABLES:
        body = _table_body(text, table)
        if body is None:
            continue
        version = _toml_version(body)
        if version is None:
            continue
        normal = version_normal_form(version)
        if normal is None:
            raise _NotParsedError(_not_a_version(version, f"in {table}"))
        return normal
    return _dynamic_python_version(text, project_root)


def _package_json_version(text: str, _project_root: Path) -> str | None:
    data = _json_object(text)
    if "version" not in data:
        return None
    version = data["version"]
    if not isinstance(version, str):
        raise _NotParsedError(_NOT_A_STRING)
    return version or None


#: A ``[package]`` ``version`` inherited from the workspace, as Cargo declares it: the dotted
#: key ``version.workspace = true`` or the inline table ``version = { workspace = true }``.
_CARGO_INHERITS_RE = re.compile(
    r"\s*version\s*(?:\.\s*workspace\s*=\s*true|=\s*\{\s*workspace\s*=\s*true\s*\})\s*$",
    re.MULTILINE,
)

#: Why a version inherited from the workspace was not followed: each is the clause completing
#: ``<manifest> inherits its version from the workspace, <reason>``.
_WORKSPACE_NOT_FOUND = (
    "which Beadloom did not find (no [workspace.package] table in Cargo.toml, "
    "and Beadloom reads no Cargo.toml above the project root)"
)
_WORKSPACE_DECLARES_NONE = "whose [workspace.package] table in Cargo.toml declares no version"
_WORKSPACE_NOT_A_STRING = "whose [workspace.package] version in Cargo.toml is not a string"


@dataclass(frozen=True)
class InheritedVersion:
    """A version a ``Cargo.toml`` inherits from its workspace and Beadloom did not follow.

    ``reason`` is the clause that completes ``<manifest> inherits its version from the
    workspace, <reason>``: the workspace table was not found, declares no version, or declares
    one that is not a string.
    """

    manifest: str
    reason: str


class _InheritanceNotFollowedError(Exception):
    """A ``[package]`` version inherited from the workspace was not followed.

    The message says why, and is the reason an :class:`InheritedVersion` carries.
    """


def _inherits_workspace_version(body: str) -> bool:
    """Whether the first ``version`` key of a ``[package]`` body inherits it from the workspace."""
    key = _TOML_VERSION_KEY_RE.search(body)
    return key is not None and _CARGO_INHERITS_RE.match(body, key.start()) is not None


def _workspace_version(text: str) -> str:
    """The ``[workspace.package]`` version of the manifest whose ``[package]`` inherits it.

    Cargo looks for the workspace root in the package's own directory and then above it. The
    package read here is the project root's own ``Cargo.toml``, so every directory above it is
    above the project root, which bounds the search: the same file is read and no other. Until
    BDL-UX #496 (``beadloom-ihbb``) the inheritance was a version that is not a string, and
    the file was named as not read.
    """
    workspace = _table_body(text, "[workspace.package]")
    if workspace is None:
        raise _InheritanceNotFollowedError(_WORKSPACE_NOT_FOUND)
    try:
        version = _toml_version(workspace)
    except _NotParsedError as exc:
        raise _InheritanceNotFollowedError(_WORKSPACE_NOT_A_STRING) from exc
    if version is None:
        raise _InheritanceNotFollowedError(_WORKSPACE_DECLARES_NONE)
    return version


def _cargo_version(text: str, _project_root: Path) -> str | None:
    body = _table_body(text, "[package]")
    if body is None:
        return None
    if _inherits_workspace_version(body):
        return _workspace_version(text)
    return _toml_version(body)


@dataclass(frozen=True)
class UnfollowedVersion:
    """A version a manifest declares ``dynamic`` and Beadloom did not follow, and why.

    The manifest is read and declares that its version is computed elsewhere; the reason says
    where Beadloom looked and what it found there, or which build backend computes it.
    """

    manifest: str
    reason: str


class _NotFollowedError(Exception):
    """A ``dynamic`` version is declared and was not followed; the message says why."""


class _NotAVersionError(_NotFollowedError):
    """The module a ``dynamic`` version points to gives a text PEP 440 does not accept.

    The module was found and read, so no other module or pointer is read in its place.
    """


#: An assignment to the attribute ``{name}`` in a Python module, an annotation allowed, its
#: value up to the end of the line. ``==`` is a comparison, not an assignment. ``{chain}`` is
#: where the other targets of a chained assignment may stand, or nothing.
_ASSIGNMENT_PATTERN = (
    r"^[ \t]*{chain}{name}[ \t]*(?::[^=\n]*)?=(?!=)[ \t]*{chain}(?P<value>[^\n]*)"
)

#: The other targets of a chained assignment, ``a = b = "1.0.0"``.
_CHAIN_TARGETS = r"(?:[A-Za-z_]\w*[ \t]*=(?!=)[ \t]*)*"

#: Hatch's version source when ``[tool.hatch.version]`` names none, and the only one Beadloom
#: follows: hatchling 1.32.4 reads ``source`` with this default (``HatchVersionConfig`` in
#: ``hatchling/metadata/core.py``).
_HATCH_DEFAULT_SOURCE = "regex"

#: Hatch's version source that executes the module at ``path``: hatchling 1.32.4's
#: ``CodeSource`` (``hatchling/version/source/code.py``) runs it and evaluates ``expression``,
#: ``__version__`` by default, in what it leaves.
_HATCH_CODE_SOURCE = "code"

#: Why a ``[tool.hatch.version]`` with the ``code`` source is not followed.
_HATCH_CODE_REASON = (
    '[tool.hatch.version] sets source "code", which executes the module for its version, and '
    "Beadloom does not execute project code"
)

#: Hatch's default version pattern, as hatchling 1.32.4 declares it (``DEFAULT_PATTERN`` in
#: ``hatchling/version/core.py``) and searches a ``[tool.hatch.version] path`` with it, under
#: ``MULTILINE``: the first line in file order that assigns ``__version__`` or ``VERSION``, in
#: any case, at the start of the line, a quoted string of at least one character, a leading
#: ``v`` not part of the version.
_HATCH_DEFAULT_PATTERN = re.compile(
    r"(?i)^(__version__|VERSION) *= *(['\"])v?(?P<version>.+?)\2", re.MULTILINE
)

#: The ``[tool.hatch.version]`` keys that decide how a ``path`` is read.
_HATCH_PATH_RE = re.compile(r'^\s*path\s*=\s*["\']([^"\']+)["\']', re.MULTILINE)
_HATCH_SOURCE_RE = re.compile(r'^\s*source\s*=\s*["\']([^"\'\n]*)["\']', re.MULTILINE)
_HATCH_PATTERN_RE = re.compile(r"^\s*pattern\s*=\s*(?P<value>[^\n]*)", re.MULTILINE)

#: A Python string literal at the start of an assignment's value: the text between its quotes.
_STRING_LITERAL_RE = re.compile(r"(?P<quote>\"\"\"|'''|\"|')(?P<text>.*?)(?P=quote)")


class _VersionPointer(NamedTuple):
    """Where a ``dynamic`` version points: the candidate module paths and how a module is read.

    ``read`` takes the module's text and its path relative to the project root, and returns the
    version or raises :class:`_NotFollowedError` saying why none was followed.
    """

    paths: tuple[str, ...]
    read: Callable[[str, str], str]


#: How the module a ``dynamic`` version points to is decoded: UTF-8, a leading byte-order mark
#: kept, as hatch decodes it. Each reader decides what the mark means to its backend.
_MODULE_ENCODING = "utf-8"

#: A byte-order mark, decoded.
_BYTE_ORDER_MARK = "\ufeff"


def _attribute_reader(attribute: str) -> Callable[[str, str], str]:
    """A reader of the string literal a module assigns first to ``attribute``.

    Every target of a chained assignment counts, as setuptools' static reader takes each one. A
    leading byte-order mark is no text of the module, as Python reads it.
    """

    def read(text: str, relative: str) -> str:
        return _module_version(text.removeprefix(_BYTE_ORDER_MARK), relative, attribute)

    return read


def _module_version(text: str, relative: str, attribute: str) -> str:
    """The string literal the module at ``relative`` assigns first to ``attribute``.

    Until BDL-UX #495 (``beadloom-eeje``) the first quoted string after ``__version__ =`` was
    read, so ``version("app")`` gave the version ``app``, and an annotated
    ``__version__: str = "1.0.0"`` was no assignment. A value that is no string literal (a
    number, a call, an f-string) is not followed: the module computes the version. Until
    BDL-UX #497 (``beadloom-acev``) the attribute was ``__version__`` whatever a setuptools
    ``attr`` named, so ``attr = "app.VERSION"`` gave the module's ``__version__``. A chained
    assignment is read, as setuptools reads every target. Until BDL-UX #502 (``beadloom-58j7``)
    a hatch ``source`` other than ``regex`` read ``__version__`` here too, with no chain.
    """
    pattern = re.compile(
        _ASSIGNMENT_PATTERN.format(chain=_CHAIN_TARGETS, name=re.escape(attribute)), re.MULTILINE
    )
    assignment = pattern.search(text)
    if assignment is None:
        raise _NotFollowedError(f"{relative} assigns no {attribute}")
    literal = _STRING_LITERAL_RE.match(assignment.group("value"))
    if literal is None:
        raise _NotFollowedError(f"{attribute} in {relative} is not a string literal")
    if not literal.group("text"):
        raise _NotFollowedError(f"{attribute} in {relative} is an empty string")
    return literal.group("text")


def _hatch_default_version(text: str, relative: str) -> str:
    """The version hatch's default pattern reads from the module at ``relative``.

    Until BDL-UX #500 (``beadloom-9uia``) a hatch ``path`` was read by Beadloom's own rule, the
    first ``__version__`` assignment: ``VERSION = "1.0.0"`` before ``__version__ = "9.9.9"`` gave
    ``9.9.9`` where hatch builds ``1.0.0``, a ``v`` prefix was kept, and an annotated or indented
    assignment hatch matches nowhere, so its build fails, gave a version. Hatch decodes the
    module as UTF-8 and keeps a byte-order mark, so a first line behind one matches nothing.
    """
    match = _HATCH_DEFAULT_PATTERN.search(text)
    if match is None:
        raise _NotFollowedError(f"no line of {relative} matches hatch's default version pattern")
    return match.group("version")


def _hatch_own_pattern(_text: str, _relative: str) -> str:
    """A ``[tool.hatch.version]`` with a ``pattern`` of its own is not read by the default one."""
    raise _NotFollowedError(
        "[tool.hatch.version] sets its own pattern, and Beadloom reads a hatch path only by "
        "hatch's default pattern"
    )


def _hatch_code_source(_text: str, _relative: str) -> str:
    """A module hatch's ``code`` source executes is not read: Beadloom executes no project code."""
    raise _NotFollowedError(_HATCH_CODE_REASON)


def _hatch_source_reason(source: str) -> str:
    """Why a ``[tool.hatch.version]`` naming ``source`` other than ``regex`` is not followed.

    Hatchling 1.32.4 refuses an empty ``source``; ``env`` reads an environment variable, ``vcs``
    (the hatch-vcs plugin) a tag, and a plugin whatever it reads, none of them the module.
    """
    if not source:
        return "[tool.hatch.version] sets an empty source, which hatch refuses"
    if source == _HATCH_CODE_SOURCE:
        return _HATCH_CODE_REASON
    return (
        f'[tool.hatch.version] sets source "{source}", and Beadloom follows only hatch\'s '
        f"{_HATCH_DEFAULT_SOURCE} source"
    )


class _UnfollowedSource(NamedTuple):
    """A version source a table declares and Beadloom does not follow, whatever file it names."""

    reason: str


def _hatch_pointer(body: str) -> _VersionPointer | _UnfollowedSource | None:
    """The module a ``[tool.hatch.version]`` table's ``path`` names, and how it is read.

    Under hatch's ``regex`` source, its default, the module is read by hatch's default pattern;
    a ``pattern`` other than the empty string replaces that pattern in hatch, and is named
    rather than read by the default one. Under the ``code`` source the module is named, not
    read, after the check that it exists, which hatch makes first; any other ``source`` is
    named whether a ``path`` is set or not. Until BDL-UX #502 (``beadloom-58j7``) a ``source``
    other than ``regex`` with a ``path`` read the module's first ``__version__`` literal: over
    ``__version__ = "1.0.0"`` then ``__version__ = "2.0.0"`` it gave ``1.0.0`` where hatch
    executes the module and builds ``2.0.0``.
    """
    path = _HATCH_PATH_RE.search(body)
    source = _HATCH_SOURCE_RE.search(body)
    name = _HATCH_DEFAULT_SOURCE if source is None else source.group(1)
    if name == _HATCH_CODE_SOURCE and path is not None:
        return _VersionPointer((path.group(1),), _hatch_code_source)
    if name != _HATCH_DEFAULT_SOURCE:
        return _UnfollowedSource(_hatch_source_reason(name))
    if path is None:
        return None
    paths = (path.group(1),)
    pattern = _HATCH_PATTERN_RE.search(body)
    if pattern is not None and pattern.group("value").strip() not in ('""', "''"):
        return _VersionPointer(paths, _hatch_own_pattern)
    return _VersionPointer(paths, _hatch_default_version)


def _version_modules(text: str, project_root: Path) -> list[_VersionPointer | _UnfollowedSource]:
    """The modules a ``dynamic`` version points to, one pointer per table that declares one.

    A ``[tool.hatch.version] path`` names one file, read as :func:`_hatch_pointer` says, and a
    hatch ``source`` Beadloom does not follow is named in the pointer's place. A
    ``[tool.setuptools.dynamic]`` ``attr`` names a module and an attribute, split as
    setuptools' ``read_attr`` splits them, and the module is looked for in the two files
    setuptools tries, under the package directory its configuration gives
    (:func:`~beadloom.onboarding.scanner.setuptools_attr.setuptools_attr_lookup`). Until
    BDL-UX #501 (``beadloom-ycv8``) the module was the whole dotted path before the attribute,
    looked for as ``src/<module>/__init__.py`` and then ``<module>/__init__.py``.
    """
    pointers: list[_VersionPointer | _UnfollowedSource] = []
    hatch = _table_body(text, "[tool.hatch.version]")
    if hatch is not None:
        pointer = _hatch_pointer(hatch)
        if pointer is not None:
            pointers.append(pointer)
    setuptools = _table_body(text, "[tool.setuptools.dynamic]")
    if setuptools is not None:
        match = re.search(r'attr\s*=\s*["\']([\w.]+)["\']', setuptools)
        if match is not None:
            lookup = setuptools_attr_lookup(match.group(1), _toml_tables(text), project_root)
            pointers.append(_VersionPointer(lookup.paths, _attribute_reader(lookup.attribute)))
    return pointers


def _group_version(pointer: _VersionPointer, project_root: Path) -> str:
    """The version the first present module of ``pointer`` declares, or why none was followed.

    The path is resolved **under** ``project_root`` and a traversal out of the tree is refused:
    the manifest is the target project's own text, and reading an arbitrary path it names is
    not something this module does. A module present that is not read stops the search and is
    named, since it may hold the version (BDL-UX #479). The version is the PEP 440 normal form
    of the text the module gives; a text PEP 440 does not accept stops the search and is named
    (BDL-UX #503). The first module present is the one read, and one that gives no version is
    named: setuptools reads only the first file its lookup finds. Until BDL-UX #501
    (``beadloom-ycv8``) a module present that gave no version passed the search to the next
    path, so a ``src/app/__init__.py`` assigning no ``VERSION`` let ``app/__init__.py`` give a
    version for a build setuptools fails.
    """
    paths = pointer.paths
    reasons: list[str] = []
    root = project_root.resolve()
    for relative in paths:
        target = (project_root / relative).resolve()
        if not target.is_relative_to(root):
            reasons.append(f"{relative} is outside the project")
            continue
        if not target.is_file():
            continue
        module_text = _manifest_text(target, relative, _MODULE_ENCODING)
        if isinstance(module_text, UnreadManifest):
            raise _VersionFileNotReadError(module_text)
        version = pointer.read(module_text, relative)
        normal = version_normal_form(version)
        if normal is None:
            raise _NotAVersionError(_not_a_version(version, f"read from {relative}"))
        return normal
    if reasons:
        raise _NotFollowedError(reasons[0])
    if len(paths) == 1:
        raise _NotFollowedError(f"{paths[0]} does not exist")
    raise _NotFollowedError(f"neither {' nor '.join(paths)} exists")


#: Why a ``dynamic`` version with no pointer Beadloom reads was not followed.
_FOLLOWS_ONLY = (
    "Beadloom follows only a [tool.hatch.version] path or a [tool.setuptools.dynamic] attr"
)


def _declares_dynamic_version(text: str) -> bool:
    """Whether ``[project]`` lists ``version`` in its ``dynamic`` array."""
    for table, body in _toml_tables(text):
        if table != "project":
            continue
        for array in _TOML_ARRAY_RE.finditer(body):
            if array.group(1) == "dynamic" and "version" in _array_strings(body, array.end()):
                return True
    return False


def _no_pointer_reason(text: str) -> str:
    """The build backend a ``dynamic`` version with no pointer Beadloom reads is computed by."""
    build_system = _table_body(text, "[build-system]")
    backend = None
    if build_system is not None:
        backend = re.search(
            r'^\s*build-backend\s*=\s*["\']([^"\']+)["\']', build_system, re.MULTILINE
        )
    if backend is None:
        return f"no build backend named, and {_FOLLOWS_ONLY}"
    return f"build backend {backend.group(1)}, and {_FOLLOWS_ONLY}"


def _dynamic_python_version(text: str, project_root: Path) -> str | None:
    """A ``dynamic = ["version"]`` project's version, read from where it points.

    ``[tool.hatch.version] path`` and ``[tool.setuptools.dynamic] version =
    {attr = ...}`` both keep the version in the package rather than in the
    manifest. That is a declaration, not an absence — Beadloom's own
    ``pyproject.toml`` is this shape — so treating it as unknown would make the
    common modern Python layout unreadable for no gain in honesty.

    When ``[project]`` declares ``dynamic = ["version"]`` and no pointer gives a string
    literal, the declaration is not followed and :class:`_NotFollowedError` says why: the
    module is missing, hatch's default pattern matches no line of a hatch ``path``'s module or
    the hatch table sets its own ``pattern`` or a ``source`` other than ``regex``, the attribute
    a setuptools ``attr`` names is absent or no string literal, or no pointer Beadloom reads is
    declared and the build backend is named. Until BDL-UX #495 (``beadloom-eeje``) every
    such outcome read as a project that declares no version. Without the ``dynamic``
    declaration a pointer not followed still declares none. A module that gives a text PEP 440
    does not accept is named and stops the walk, so no later pointer's version stands for it
    (BDL-UX #503).
    """
    reasons: list[str] = []
    for pointer in _version_modules(text, project_root):
        if isinstance(pointer, _UnfollowedSource):
            reasons.append(pointer.reason)
            continue
        try:
            return _group_version(pointer, project_root)
        except _NotAVersionError:
            if not _declares_dynamic_version(text):
                return None
            raise
        except _NotFollowedError as exc:
            reasons.append(str(exc))
    if not _declares_dynamic_version(text):
        return None
    raise _NotFollowedError(reasons[0] if reasons else _no_pointer_reason(text))


#: The manifests a version is read from, each with its reader, in reading order. The order is
#: the ecosystems' own precedence in a polyglot repo (a Python package that also ships a JS
#: client declares the shipped artifact's version in ``pyproject.toml``).
_VERSION_MANIFESTS: tuple[tuple[str, Callable[[str, Path], str | None]], ...] = (
    ("pyproject.toml", _pyproject_version),
    ("package.json", _package_json_version),
    ("Cargo.toml", _cargo_version),
)


class _VersionReading(NamedTuple):
    """The reading order's answer: the version, the files not read, a declaration not followed.

    ``unfollowed`` is a ``dynamic`` version, ``inherited`` a version inherited from a Cargo
    workspace; at most one of the two is set.
    """

    version: str | None
    unread: tuple[UnreadManifest, ...]
    unfollowed: UnfollowedVersion | None
    inherited: InheritedVersion | None = None


def _read_version(project_root: Path) -> _VersionReading:
    """The version the reading order declares, and the files not read on the way to it.

    The first manifest declaring a version gives it, unless a file ahead of it was present and
    not read: that file may declare the version that wins, so the version is unknown. Until
    BDL-UX #479 (``beadloom-k33s``) a file not read counted as one declaring no version, so
    the project read as declaring none, or a later manifest's version stood for it.

    A manifest declaring a ``dynamic`` version Beadloom did not follow declares the version
    too, so the walk stops there and the version is unknown (BDL-UX #495). So does a
    ``Cargo.toml`` whose ``[package]`` inherits its version from a workspace Beadloom did not
    follow (BDL-UX #496).
    """
    unread: list[UnreadManifest] = []
    for file, reader in _VERSION_MANIFESTS:
        path = project_root / file
        if not path.is_file():
            continue
        text = _manifest_text(path, file)
        if isinstance(text, UnreadManifest):
            unread.append(text)
            continue
        try:
            version = reader(text, project_root)
        except _NotParsedError as exc:
            unread.append(UnreadManifest(file, str(exc)))
        except _VersionFileNotReadError as exc:
            unread.append(exc.unread)
        except _NotFollowedError as exc:
            return _VersionReading(None, tuple(unread), UnfollowedVersion(file, str(exc)))
        except _InheritanceNotFollowedError as exc:
            return _VersionReading(None, tuple(unread), None, InheritedVersion(file, str(exc)))
        else:
            if version is not None:
                return _VersionReading(None if unread else version, tuple(unread), None)
    return _VersionReading(None, tuple(unread), None)


def detect_project_version(project_root: Path) -> str | None:
    """The version ``project_root`` declares about itself, or ``None``.

    Reads ``pyproject.toml`` (``[project]``, ``[tool.poetry]``, then a
    ``dynamic`` version through ``[tool.hatch.version]`` /
    ``[tool.setuptools.dynamic]``), ``package.json`` and ``Cargo.toml``, in that
    order. A ``Cargo.toml`` whose ``[package]`` inherits its version from the
    workspace gives the ``[workspace.package]`` version of the same file.

    A version read from ``pyproject.toml`` is its PEP 440 normal form
    (:func:`version_normal_form`), as the build names the distribution; a
    ``package.json`` or ``Cargo.toml`` version is returned as written, since
    neither follows PEP 440.

    Returns ``None`` — never a guess, and never Beadloom's own version — when
    the project declares no version Beadloom can read, and when a file ahead of
    the one declaring it was not read (:func:`unread_version_manifests` names
    it). A VCS tag is deliberately *not* consulted: a tag is a release marker on
    a commit rather than a statement the project makes about itself, and reading
    one would need the infrastructure layer that ``onboarding`` is forbidden to
    import.
    """
    return _read_version(project_root).version


def unread_version_manifests(project_root: Path) -> tuple[UnreadManifest, ...]:
    """The files present that :func:`detect_project_version` could not read, in reading order.

    A manifest that does not parse, is not UTF-8, cannot be opened or holds a ``version`` that
    is not a string, a ``pyproject.toml`` whose static version PEP 440 does not accept
    (BDL-UX #503), or the module a ``dynamic`` version points to that is not UTF-8 or cannot
    be opened. Empty when the version was read, when every file present declares none, and
    when there is none: a caller tells "the project declares no version" from "a declaration
    Beadloom could not see" by this answer (BDL-UX #479).
    """
    return _read_version(project_root).unread


def unfollowed_dynamic_version(project_root: Path) -> UnfollowedVersion | None:
    """The ``dynamic`` version a manifest declares and the version reader did not follow.

    ``pyproject.toml`` declaring ``dynamic = ["version"]`` whose module is missing, whose hatch
    ``path`` module hatch's default pattern matches nowhere or whose hatch table sets its own
    ``pattern`` (BDL-UX #500) or a ``source`` other than ``regex`` (hatch-vcs among them,
    BDL-UX #502), whose setuptools ``attr`` attribute is no string literal or absent, whose
    module gives a text PEP 440 does not accept (BDL-UX #503), or whose
    build backend computes the version through no pointer Beadloom reads (setuptools-scm,
    flit, pdm). ``None`` when the version was read, when a file was
    not read (:func:`unread_version_manifests`), and when no manifest declares a dynamic
    version: a caller tells "the project declares no version" from "a declaration Beadloom did
    not follow" by this answer (BDL-UX #495).
    """
    return _read_version(project_root).unfollowed


def unfollowed_workspace_version(project_root: Path) -> InheritedVersion | None:
    """The version ``Cargo.toml`` inherits from its workspace and the reader did not follow.

    ``[package]`` declaring ``version.workspace = true`` or ``version = { workspace = true }``
    in a ``Cargo.toml`` with no ``[workspace.package]`` table, or one that declares no version
    or a version that is not a string. No ``Cargo.toml`` above the project root is read.
    ``None`` when the version was read, when a dynamic version was not followed
    (:func:`unfollowed_dynamic_version`), and when nothing inherits: a caller tells "a file
    Beadloom could not read" from "an inheritance Beadloom did not follow" by this answer
    (BDL-UX #496). A file ahead that was not read is named by
    :func:`unread_version_manifests` beside this answer, not instead of it.
    """
    return _read_version(project_root).inherited


def detect_source_packages(project_root: Path) -> set[str]:
    """Top-level package directories under ``<project_root>/src/<pkg>/``.

    A package is a directory with an ``__init__.py``; its children with one are
    the project's own top-level modules. Purely a scan of the *target* tree —
    the previous implementation fell back to a helper that looked for
    ``src/beadloom/`` inside the adopter's repository, which could only ever
    find something in this one (BDL-UX #183's sweep).
    """
    packages: set[str] = set()
    src_dir = project_root / "src"
    if not src_dir.is_dir():
        return packages
    for pkg_root in src_dir.iterdir():
        if not (pkg_root.is_dir() and (pkg_root / "__init__.py").is_file()):
            continue
        for child in pkg_root.iterdir():
            if child.is_dir() and (child / "__init__.py").is_file():
                packages.add(child.name)
    return packages


#: Manifests a project declares its dependencies through, each read by its own declarations
#: (:data:`_NAME_READERS`). Their text was concatenated once and searched for a tool's name,
#: until doctor's claim check (BDL-UX #473) and the CLAUDE.md tool lines (BDL-UX #476) moved
#: to the names the manifests declare and the concatenation had no reader left.
_MANIFEST_FILES: tuple[str, ...] = (
    "pyproject.toml",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "Gemfile",
    "build.gradle",
    "pom.xml",
)


def detect_requires_python(project_root: Path) -> str | None:
    """The ``requires-python`` constraint the project declares, or ``None``.

    Rendered verbatim rather than normalised: a project on ``>=3.12`` was
    previously described as "Python 3.10+" because that string was Beadloom's
    own floor written into the renderer.
    """
    text = _read(project_root / "pyproject.toml")
    if text is None:
        return None
    match = re.search(
        r'^\s*requires-python\s*=\s*["\']([^"\']+)["\']', text, re.MULTILINE
    )
    return match.group(1) if match is not None else None


#: A requirement string's distribution name: everything before the first
#: version specifier, extra marker or environment marker.
_REQUIREMENT_NAME_RE = re.compile(r"^([A-Za-z0-9][\w.-]*)")

#: How many dependencies to name. A bullet is a summary, not an inventory; the
#: manifest is one file away and is the authority.
_MAX_DEPENDENCIES = 6


def detect_declared_dependencies(project_root: Path) -> tuple[str, ...]:
    """The RUNTIME dependencies this project declares, in declared order.

    Read from ``[project].dependencies`` or ``package.json``'s
    ``dependencies``. The renderer used to look for a fixed vocabulary instead —
    ``sqlite``, ``click``, ``rich``, ``tree-sitter`` — which is Beadloom's own
    dependency list applied as a lens to somebody else's project: right here,
    empty for a project using anything else (BDL-UX #183's sweep).

    The array is read by :func:`_pyproject_arrays`, the reader
    :func:`declared_dependency_names` reads too, so a comment inside it names no
    dependency in either (BDL-UX #475, ``beadloom-xx30``).
    """
    names = _pyproject_dependencies(project_root) or _package_json_dependencies(
        project_root
    )
    return tuple(names[:_MAX_DEPENDENCIES])


def _pyproject_dependencies(project_root: Path) -> list[str]:
    """``[project].dependencies``, in declared order, once each."""
    text = _read(project_root / "pyproject.toml")
    if text is None:
        return []
    for table, key, array in _pyproject_arrays(text):
        if (table, key) == ("project", "dependencies"):
            return list(dict.fromkeys(array))
    return []


def _package_json_dependencies(project_root: Path) -> list[str]:
    text = _read(project_root / "package.json")
    if text is None:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []
    return _package_json_kind(data, "dependencies") if isinstance(data, dict) else []


#: npm's convention for a comment in ``package.json``, which has no comment syntax: a key
#: starting ``//``. No package name can start with ``/``, so the key is never a dependency.
_NPM_COMMENT_KEY = "//"


def _package_json_kind(data: dict[str, object], kind: str) -> list[str]:
    """The dependency names of one ``package.json`` kind, its comment keys left out."""
    deps = data.get(kind)
    if not isinstance(deps, dict):
        return []
    return [
        name for name in deps if isinstance(name, str) and not name.startswith(_NPM_COMMENT_KEY)
    ]


# ---------------------------------------------------------------------------
# Every dependency name the manifests declare (BDL-UX #473, ``beadloom-geso``)
# ---------------------------------------------------------------------------

#: ``key = [`` in a TOML table body: the key; the array is read from the match's end.
_TOML_ARRAY_RE = re.compile(r"^\s*([\w.-]+)\s*=\s*\[", re.MULTILINE)

#: ``key = ...`` in a TOML table body: the key.
_TOML_KEY_RE = re.compile(r"^\s*([A-Za-z0-9_][\w.-]*)\s*=", re.MULTILINE)

#: A TOML table header, matched from the start of its line: the spaces and tabs TOML ignores
#: before it (TOML 1.0, "Table"), then a table ``[name]`` or an array of tables ``[[name]]``,
#: then whitespace to the end of the line.
_TOML_HEADER_RE = re.compile(
    r"[ \t]*(?:\[\[(?P<array>[^\[\]\n]+)\]\]|\[(?P<name>[^\[\]\n]+)\])[ \t]*\r?(?=\n|\Z)"
)

#: What decides whether a ``[`` opens a header: a string, in which nothing is structure, or a
#: bracket of an array or an inline table.
_TOML_STRUCTURE_RE = re.compile(rf"{TOML_STRING_PATTERN}|(?P<bracket>[\[\]{{}}])")

#: A Poetry table whose keys are dependencies; ``python`` there is the interpreter.
_POETRY_TABLE_RE = re.compile(
    r"^tool\.poetry\.(?:dev-dependencies|dependencies|group\.[\w.-]+\.dependencies)$"
)

#: A Cargo table whose keys are dependencies, or a table that is one dependency.
_CARGO_TABLE_RE = re.compile(r"^(?:target\..+\.)?(?:dev-|build-)?dependencies$")
_CARGO_ONE_RE = re.compile(r"^(?:target\..+\.)?(?:dev-|build-)?dependencies\.([\w-]+)$")

#: ``package.json`` keys whose objects are dependencies.
_PACKAGE_JSON_KINDS = (
    "dependencies",
    "devDependencies",
    "peerDependencies",
    "optionalDependencies",
)

#: One token of a ``go.mod`` line, as the ``go`` command's lexer reads it: a quoted string, a
#: block parenthesis, or a run of anything else that is not white space.
_GO_TOKEN_RE = re.compile(r'"(?:[^"\\\n]|\\.)*"|`[^`]*`|[()]|[^\s"`()]+')
_GO_COMMENT = "//"
_GO_BLOCK_OPEN = "("
_GO_BLOCK_CLOSE = ")"

#: The one ``go.mod`` directive that declares a dependency: ``require <module path> <version>``.
_GO_REQUIRE = "require"
_GO_VERSION_PREFIX = "v"
_GO_MAJOR_RE = re.compile(r"^v\d+$")

#: ``gem "name"`` in a ``Gemfile``.
_GEM_RE = re.compile(r"^\s*gem\s+[\"']([^\"']+)[\"']", re.MULTILINE)

#: A Ruby heredoc, its opening line kept because that line can hold a real declaration. The
#: body and terminator are data, not Gemfile syntax (BDL-UX #531, ``beadloom-7kn9``).
_GEM_HEREDOC_RE = re.compile(
    r"(?P<opener><<[-~]?(?P<quote>[\"']?)(?P<delimiter>[A-Za-z_]\w*)(?P=quote)[^\n]*\n)"
    r"[\s\S]*?^[ \t]*(?P=delimiter)[ \t]*\r?(?=\n|\Z)",
    re.MULTILINE,
)

#: ``"group:artifact:version"`` in ``build.gradle``: the artifact.
_GRADLE_RE = re.compile(r"[\"'][\w.-]+:([\w.-]+)(?::[^\"']*)?[\"']")

#: A ``<dependency>`` element of ``pom.xml``, and its artifact. CDATA is character data, so
#: markup-shaped text inside it declares nothing (BDL-UX #531, ``beadloom-7kn9``).
_POM_DEPENDENCY_RE = re.compile(r"<dependency>(.*?)</dependency>", re.DOTALL)
_POM_ARTIFACT_RE = re.compile(r"<artifactId>\s*([^<\s]+)\s*</artifactId>")
_POM_CDATA_RE = re.compile(r"<!\[CDATA\[[\s\S]*?\]\]>")


def _toml_headers(text: str) -> list[re.Match[str]]:
    """Every table header of a comment-free TOML document, where TOML finds one, in order.

    A header is a line holding ``[name]`` or ``[[name]]`` after any spaces and tabs, outside
    every string and every array. Until BDL-UX #480 (``beadloom-jdin``) a header was looked
    for at the start of a line only, so ``  [dev-dependencies]`` was no table and a valid
    manifest declared none of its names, while a line of a multi-line array or string that
    began with ``[`` was one.
    """
    headers: list[re.Match[str]] = []
    depth, position = 0, 0
    while (token := _TOML_STRUCTURE_RE.search(text, position)) is not None:
        position = token.end()
        bracket = token.group("bracket")
        if bracket is None:
            continue
        if bracket not in "[{":
            depth = max(depth - 1, 0)
            continue
        if depth == 0 and bracket == "[":
            header = _TOML_HEADER_RE.match(text, text.rfind("\n", 0, token.start()) + 1)
            if header is not None:
                headers.append(header)
                position = header.end()
                continue
        depth += 1
    return headers


def _toml_tables(text: str) -> list[tuple[str, str]]:
    """Every ``(header, body)`` of a TOML document's tables, in order, its comments removed.

    Removed before anything is read: a quoted word inside a comment was a dependency, and a
    comment after a header (``[dependencies]  # runtime``) hid the table (BDL-UX #475). An
    array of tables (``[[bin]]``, ``[[tool.mypy.overrides]]``) is no table a dependency is
    declared in: it ends the body before it and contributes none (BDL-UX #480).
    """
    text = toml_without_comments(text)
    headers = _toml_headers(text)
    return [
        (
            name.strip(),
            text[match.end() : headers[i + 1].start() if i + 1 < len(headers) else len(text)],
        )
        for i, match in enumerate(headers)
        if (name := match.group("name")) is not None
    ]


def _array_strings(body: str, start: int) -> list[str]:
    """The strings of the TOML array that opens just before *start*, read to its own ``]``.

    Read character by character because a requirement holds brackets and quotes of its
    own (``"rich[jupyter] ; python_version > '3.10'"``). A string inside an inline table
    (``{include-group = "test"}``) names another group, never a dependency, and is skipped.
    """
    strings: list[str] = []
    depth, quote, current = 0, "", ""
    for char in body[start:]:
        if quote:
            if char == quote:
                if depth == 0:
                    strings.append(current)
                quote, current = "", ""
            else:
                current += char
        elif char in "\"'":
            quote = char
        elif char in "[{":
            depth += 1
        elif char in "]}":
            if depth == 0:
                break
            depth -= 1
    return strings


def _requirement_names(strings: list[str]) -> list[str]:
    """The distribution names of requirement strings."""
    names: list[str] = []
    for raw in strings:
        name = _REQUIREMENT_NAME_RE.match(raw.strip())
        if name is not None:
            names.append(name.group(1))
    return names


def _pyproject_arrays(text: str) -> list[tuple[str, str, list[str]]]:
    """Every array of a ``pyproject.toml``, as ``(table, key, requirement names)``, in order.

    The one reader of the dependency arrays: :func:`detect_declared_dependencies` takes
    ``[project].dependencies`` from it and :func:`declared_dependency_names` every group. Both
    used to collect each quoted string of an array, a quoted string inside a ``#`` comment
    included; the tables are now read with their comments removed (BDL-UX #475).
    """
    return [
        (table, array.group(1), _requirement_names(_array_strings(body, array.end())))
        for table, body in _toml_tables(text)
        for array in _TOML_ARRAY_RE.finditer(body)
    ]


#: The ``pyproject.toml`` arrays that declare dependencies, by table: ``None`` is every key.
_PYPROJECT_DEPENDENCY_KEYS: dict[str, tuple[str, ...] | None] = {
    "project": ("dependencies",),
    "project.optional-dependencies": None,
    "dependency-groups": None,
    "tool.uv": ("dev-dependencies",),
}


def _declares_dependencies(table: str, key: str) -> bool:
    """Whether the array ``key`` of ``table`` is one :data:`_PYPROJECT_DEPENDENCY_KEYS` names."""
    if table not in _PYPROJECT_DEPENDENCY_KEYS:
        return False
    keys = _PYPROJECT_DEPENDENCY_KEYS[table]
    return keys is None or key in keys


def _pyproject_names(text: str) -> list[str]:
    """``[project]`` dependencies, its optional groups, PEP 735 groups, uv's and Poetry's."""
    names = [
        name
        for table, key, array in _pyproject_arrays(text)
        if _declares_dependencies(table, key)
        for name in array
    ]
    for header, body in _toml_tables(text):
        if _POETRY_TABLE_RE.match(header):
            names.extend(k for k in _TOML_KEY_RE.findall(body) if k != "python")
    return names


def _package_json_names(text: str) -> list[str]:
    """The names of every dependency kind; a file that is no JSON object is not read.

    Each failure to parse (:func:`_json_object`) used to return no name, the answer for a
    manifest that declares none (BDL-UX #478).
    """
    data = _json_object(text)
    return [name for kind in _PACKAGE_JSON_KINDS for name in _package_json_kind(data, kind)]


def _cargo_names(text: str) -> list[str]:
    names: list[str] = []
    for header, body in _toml_tables(text):
        header = header.replace("'", "").replace('"', "")
        if _CARGO_TABLE_RE.match(header):
            names.extend(_TOML_KEY_RE.findall(body))
        elif (one := _CARGO_ONE_RE.match(header)) is not None:
            names.append(one.group(1))
    return names


def _go_mod_directives(text: str) -> Iterator[tuple[str, list[str]]]:
    """Each ``(verb, arguments)`` of a ``go.mod``, the lines of a ``verb (`` block unfolded.

    A line is a verb and its arguments after any spaces and tabs, its ``//`` comment dropped
    and its quotes removed. A ``verb (`` line opens a block whose lines take that verb, to the
    line holding ``)`` alone; a block that never closes runs to the end of the file.
    """
    block: str | None = None
    for line in text.splitlines():
        code = line.split(_GO_COMMENT, 1)[0]
        tokens = [token.strip('"`') for token in _GO_TOKEN_RE.findall(code)]
        if not tokens:
            continue
        if block is not None:
            if tokens == [_GO_BLOCK_CLOSE]:
                block = None
            else:
                yield block, tokens
        elif tokens[1:] == [_GO_BLOCK_OPEN]:
            block = tokens[0]
        else:
            yield tokens[0], tokens[1:]


def _go_mod_names(text: str) -> list[str]:
    """Each required module's last path segment that is not a major-version suffix.

    Only a ``require`` line and the lines of a ``require (`` block declare. Until BDL-UX #484
    (``beadloom-fn16``) one pattern was matched against every line, so a module line of an
    ``exclude (`` or a ``replace (`` block read as a requirement: an excluded module is one
    the project refuses and a replaced one is a redirection of a module required elsewhere.
    """
    names: list[str] = []
    for verb, arguments in _go_mod_directives(text):
        if verb != _GO_REQUIRE or len(arguments) < 2:
            continue
        path, version = arguments[0], arguments[1]
        segments = [s for s in path.split("/") if not _GO_MAJOR_RE.match(s)]
        if segments and version.startswith(_GO_VERSION_PREFIX):
            names.append(segments[-1])
    return names


def _pom_names(text: str) -> list[str]:
    declarations = _POM_CDATA_RE.sub("", xml_without_comments(text))
    return [
        artifact.group(1)
        for block in _POM_DEPENDENCY_RE.findall(declarations)
        if (artifact := _POM_ARTIFACT_RE.search(block)) is not None
    ]


def _gemfile_names(text: str) -> list[str]:
    declarations = _GEM_HEREDOC_RE.sub(
        lambda match: match.group("opener"), ruby_without_block_comments(text)
    )
    return _GEM_RE.findall(declarations)


def _gradle_names(text: str) -> list[str]:
    return _GRADLE_RE.findall(groovy_without_comments(text))


#: One reader per manifest of :data:`_MANIFEST_FILES`, each returning the names it declares.
_NAME_READERS: dict[str, Callable[[str], list[str]]] = {
    "pyproject.toml": _pyproject_names,
    "package.json": _package_json_names,
    "Cargo.toml": _cargo_names,
    "go.mod": _go_mod_names,
    "Gemfile": _gemfile_names,
    "build.gradle": _gradle_names,
    "pom.xml": _pom_names,
}


def _read_declarations(project_root: Path) -> tuple[list[str] | None, tuple[UnreadManifest, ...]]:
    """The names the manifests read declare, ``None`` when none was read, and those not read.

    A present manifest is read, or not read for a reason: it is no UTF-8 text, it cannot be
    opened, or its reader finds it does not parse. Until BDL-UX #478 (``beadloom-atvb``) one
    that was not UTF-8 counted as absent and one that did not parse as declaring nothing.
    """
    names: list[str] = []
    unread: list[UnreadManifest] = []
    any_read = False
    for file in _MANIFEST_FILES:
        path = project_root / file
        if not path.is_file():
            continue
        text = _manifest_text(path, file)
        if isinstance(text, UnreadManifest):
            unread.append(text)
            continue
        try:
            read = _NAME_READERS[file](text)
        except _NotParsedError as exc:
            unread.append(UnreadManifest(file, str(exc)))
        else:
            any_read = True
            names.extend(read)
    return (names if any_read else None), tuple(unread)


def declared_dependency_names(project_root: Path) -> tuple[str, ...] | None:
    """Every dependency name the project's manifests declare, in any group, sorted, once each.

    The manifests are the seven of :data:`_MANIFEST_FILES`, read by their declarations: a
    dependency in ``pyproject.toml`` (``[project]``, its optional groups,
    ``[dependency-groups]``, ``[tool.uv]`` and Poetry's tables), ``package.json`` (four
    kinds), ``Cargo.toml``, ``go.mod``, a ``Gemfile``, ``build.gradle`` or a ``pom.xml``
    ``<dependency>``. Nothing else a manifest holds is a name: a table header, the project's
    own name, a keyword, Poetry's ``python`` interpreter constraint. Doctor's test-framework
    sub-check looked for the claim's words in the concatenated text instead, so
    ``jest for this project`` matched ``[project]`` (BDL-UX #473).

    ``None`` when no manifest is read — unknown is not zero; ``()`` when the manifests read
    declare no dependency. A manifest present and not read contributes no name and is named
    by :func:`unread_manifests` (BDL-UX #478).
    """
    names, _ = _read_declarations(project_root)
    return None if names is None else tuple(sorted(set(names)))


def unread_manifests(project_root: Path) -> tuple[UnreadManifest, ...]:
    """The dependency manifests present that Beadloom could not read, in reading order.

    Empty when every manifest present was read, and when there is none: a caller tells "the
    project declares nothing" from "a declaration Beadloom could not see" by this answer.
    """
    return _read_declarations(project_root)[1]
