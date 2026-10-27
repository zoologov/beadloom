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
from typing import TYPE_CHECKING

from beadloom.onboarding.scanner.manifest_comments import (
    TOML_STRING_PATTERN,
    groovy_without_comments,
    ruby_without_block_comments,
    toml_without_comments,
    xml_without_comments,
)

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


def _pyproject_version(project_root: Path) -> str | None:
    text = _read(project_root / "pyproject.toml")
    if text is None:
        return None
    for table in _PYPROJECT_TABLES:
        body = _table_body(text, table)
        if body is None:
            continue
        match = _TOML_VERSION_RE.search(body)
        if match is not None:
            return match.group(1)
    return None


def _package_json_version(project_root: Path) -> str | None:
    text = _read(project_root / "package.json")
    if text is None:
        return None
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    version = data.get("version")
    return version if isinstance(version, str) and version else None


def _cargo_version(project_root: Path) -> str | None:
    text = _read(project_root / "Cargo.toml")
    if text is None:
        return None
    body = _table_body(text, "[package]")
    if body is None:
        return None
    match = _TOML_VERSION_RE.search(body)
    return match.group(1) if match is not None else None


#: ``__version__ = "1.2.3"`` in a Python module, captured.
_DUNDER_VERSION_RE = re.compile(
    r'^\s*__version__\s*[:=][^=]*?["\']([^"\']+)["\']', re.MULTILINE
)


def _dynamic_python_version(project_root: Path) -> str | None:
    """A ``dynamic = ["version"]`` project's version, read from where it points.

    ``[tool.hatch.version] path`` and ``[tool.setuptools.dynamic] version =
    {attr = ...}`` both keep the version in the package rather than in the
    manifest. That is a declaration, not an absence — Beadloom's own
    ``pyproject.toml`` is this shape — so treating it as unknown would make the
    common modern Python layout unreadable for no gain in honesty.

    The path is resolved **under** ``project_root`` and a traversal out of the
    tree is refused: the manifest is the target project's own text, and reading
    an arbitrary absolute path it names is not something this module does.
    """
    text = _read(project_root / "pyproject.toml")
    if text is None:
        return None
    candidates: list[str] = []
    hatch = _table_body(text, "[tool.hatch.version]")
    if hatch is not None:
        match = re.search(r'^\s*path\s*=\s*["\']([^"\']+)["\']', hatch, re.MULTILINE)
        if match is not None:
            candidates.append(match.group(1))
    setuptools = _table_body(text, "[tool.setuptools.dynamic]")
    if setuptools is not None:
        match = re.search(r'attr\s*=\s*["\']([\w.]+)["\']', setuptools)
        if match is not None:
            module = match.group(1).rsplit(".", 1)[0].replace(".", "/")
            candidates.extend([f"src/{module}/__init__.py", f"{module}/__init__.py"])
    for relative in candidates:
        target = (project_root / relative).resolve()
        if not target.is_relative_to(project_root.resolve()):
            continue
        module_text = _read(target)
        if module_text is None:
            continue
        match = _DUNDER_VERSION_RE.search(module_text)
        if match is not None:
            return match.group(1)
    return None


#: Manifest readers, tried in order. The order is the ecosystems' own
#: precedence in a polyglot repo (a Python package that also ships a JS client
#: declares the shipped artifact's version in ``pyproject.toml``).
_VERSION_READERS = (
    _pyproject_version,
    _dynamic_python_version,
    _package_json_version,
    _cargo_version,
)


def detect_project_version(project_root: Path) -> str | None:
    """The version ``project_root`` declares about itself, or ``None``.

    Reads ``pyproject.toml`` (``[project]``, ``[tool.poetry]``, then a
    ``dynamic`` version through ``[tool.hatch.version]`` /
    ``[tool.setuptools.dynamic]``), ``package.json`` and ``Cargo.toml``, in that
    order.

    Returns ``None`` — never a guess, and never Beadloom's own version — when
    the project declares no version Beadloom can read. A VCS tag is
    deliberately *not* consulted: a tag is a release marker on a commit rather
    than a statement the project makes about itself, and reading one would need
    the infrastructure layer that ``onboarding`` is forbidden to import.
    """
    for reader in _VERSION_READERS:
        version = reader(project_root)
        if version is not None:
            return version
    return None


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


#: Manifests a project declares itself through. Concatenated (never parsed as a
#: whole) to answer "does this project mention <tool> anywhere it declares its
#: dependencies?" — the only honest basis for auditing a toolchain claim in an
#: adopter's file.
_MANIFEST_FILES: tuple[str, ...] = (
    "pyproject.toml",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "Gemfile",
    "build.gradle",
    "pom.xml",
)


def manifest_text(project_root: Path) -> str | None:
    """Every readable dependency manifest under ``project_root``, concatenated.

    ``None`` — not ``""`` — when the project has no manifest Beadloom can read:
    "nothing declares this" and "we could not look" are different answers and a
    caller must be able to tell them apart.
    """
    parts = [
        text
        for name in _MANIFEST_FILES
        if (text := _read(project_root / name)) is not None
    ]
    if not parts:
        return None
    return "\n".join(parts)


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

#: ``"group:artifact:version"`` in ``build.gradle``: the artifact.
_GRADLE_RE = re.compile(r"[\"'][\w.-]+:([\w.-]+)(?::[^\"']*)?[\"']")

#: A ``<dependency>`` element of ``pom.xml``, and its artifact.
_POM_DEPENDENCY_RE = re.compile(r"<dependency>(.*?)</dependency>", re.DOTALL)
_POM_ARTIFACT_RE = re.compile(r"<artifactId>\s*([^<\s]+)\s*</artifactId>")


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


class _NotParsedError(ValueError):
    """A name reader's manifest does not parse in its own syntax; the message says why."""


def _package_json_names(text: str) -> list[str]:
    """The names of every dependency kind; a file that is no JSON object is not read.

    JSON has no comments, so a ``//`` line makes the file fail to parse, as do a trailing
    comma and an empty file. Each used to return no name, the answer for a manifest that
    declares none (BDL-UX #478).
    """
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        reason = f"not JSON: {exc.msg} at line {exc.lineno}, column {exc.colno}"
        raise _NotParsedError(reason) from exc
    if not isinstance(data, dict):
        raise _NotParsedError("not a JSON object")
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
    return [
        artifact.group(1)
        for block in _POM_DEPENDENCY_RE.findall(xml_without_comments(text))
        if (artifact := _POM_ARTIFACT_RE.search(block)) is not None
    ]


def _gemfile_names(text: str) -> list[str]:
    return _GEM_RE.findall(ruby_without_block_comments(text))


def _gradle_names(text: str) -> list[str]:
    return _GRADLE_RE.findall(groovy_without_comments(text))


#: One reader per manifest :func:`manifest_text` reads, each returning the names it declares.
_NAME_READERS: dict[str, Callable[[str], list[str]]] = {
    "pyproject.toml": _pyproject_names,
    "package.json": _package_json_names,
    "Cargo.toml": _cargo_names,
    "go.mod": _go_mod_names,
    "Gemfile": _gemfile_names,
    "build.gradle": _gradle_names,
    "pom.xml": _pom_names,
}


@dataclass(frozen=True)
class UnreadManifest:
    """A dependency manifest that is present and that Beadloom could not read, and why."""

    file: str
    reason: str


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
        try:
            read = _NAME_READERS[file](path.read_text(encoding=_MANIFEST_ENCODING))
        except UnicodeDecodeError:
            unread.append(UnreadManifest(file, "not UTF-8 text"))
        except OSError as exc:
            unread.append(UnreadManifest(file, f"cannot be opened: {exc.strerror or exc}"))
        except _NotParsedError as exc:
            unread.append(UnreadManifest(file, str(exc)))
        else:
            any_read = True
            names.extend(read)
    return (names if any_read else None), tuple(unread)


def declared_dependency_names(project_root: Path) -> tuple[str, ...] | None:
    """Every dependency name the project's manifests declare, in any group, sorted, once each.

    The manifests are the ones :func:`manifest_text` concatenates, read here by their
    declarations: a dependency in ``pyproject.toml`` (``[project]``, its optional groups,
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
