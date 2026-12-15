"""The files setuptools reads for the module a ``[tool.setuptools.dynamic]`` ``attr`` names.

Setuptools reads ``version = { attr = "<module>.<attribute>" }`` through
``setuptools.config.expand.read_attr``. This module computes the files that function would read,
as setuptools 84.2.1's source does it:

* the ``attr`` is split at its last dot into a module and an attribute, and the module is
  ``__init__`` when nothing is left of it, so ``attr = "VERSION"`` reads ``__init__.py``;
* the module's path is ``find_package_path``'s answer over the ``package_dir`` the configuration
  hands ``read_attr``: the most specific ``package-dir`` mapping of the module or of a package
  above it, else the ``""`` mapping, else the project root. The ``""`` mapping is the declared
  one, else the single directory a ``packages.find`` ``where`` names, else ``src`` when ``src/``
  is a directory and nothing turns setuptools' discovery off: a ``packages`` or ``py-modules``
  declaration, or a ``package-dir`` mapping of a named package;
* ``_find_module`` tries ``<path>.py`` and then ``<path>/__init__.py``, and reads the first that
  exists. The compiled forms it tries after them (``.pyc``, an extension module) are no text
  Beadloom reads.

Until BDL-UX #501 (``beadloom-ycv8``) the version reader took the whole dotted path before the
attribute as the module and looked for ``src/<module>/__init__.py`` and then
``<module>/__init__.py``. Measured on 2026-10-28 at ``5d55efbc``: over ``attr = "VERSION"`` and a
root ``__init__.py`` holding ``VERSION = "1.0.0"`` it named
``neither src/VERSION/__init__.py nor VERSION/__init__.py exists``, two files setuptools never
reads, where setuptools builds ``1.0.0``, and over ``attr = "app.about.VERSION"`` it never looked
at the ``app/about.py`` setuptools reads.

The TOML is read without a parser, as the rest of the scanner reads it: ``tomllib`` is 3.11+ and
this package supports 3.10. The caller hands the tables with their comments removed.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

#: The module ``read_attr`` reads when an ``attr`` names an attribute and no module.
_BARE_MODULE = "__init__"

#: The directory setuptools' discovery takes as the ``""`` mapping when it is a directory.
_SRC_LAYOUT = "src"

#: The tables that declare where setuptools finds a package.
_SETUPTOOLS_TABLE = "tool.setuptools"
_PACKAGE_DIR_TABLE = "tool.setuptools.package-dir"
_PACKAGES_TABLE = "tool.setuptools.packages"
_PACKAGES_FIND_TABLE = "tool.setuptools.packages.find"

#: ``package-dir = { ... }`` in ``[tool.setuptools]``: the inline table's pairs. TOML keeps an
#: inline table on one line.
_PACKAGE_DIR_RE = re.compile(
    r"^[ \t]*package-dir[ \t]*=[ \t]*\{(?P<pairs>[^}\n]*)\}", re.MULTILINE
)

#: ``packages = ...`` and ``py-modules = ...`` in ``[tool.setuptools]``: the rest of the line.
_PACKAGES_RE = re.compile(r"^[ \t]*packages[ \t]*=[ \t]*(?P<value>[^\n]*)", re.MULTILINE)
_PY_MODULES_RE = re.compile(r"^[ \t]*py-modules[ \t]*=", re.MULTILINE)

#: A key and its string value, the key quoted or bare.
_PAIR_RE = re.compile(
    r"""(?:"(?P<double_key>[^"\n]*)"|'(?P<single_key>[^'\n]*)'|(?P<bare_key>[A-Za-z0-9_.-]+))"""
    r"""[ \t]*=[ \t]*(?:"(?P<double_value>[^"\n]*)"|'(?P<single_value>[^'\n]*)')"""
)

#: A ``find`` key, which makes ``packages`` a search rather than a list.
_FIND_RE = re.compile(r"\bfind[ \t]*=")

#: The array a ``where`` key holds, and each string in it.
_WHERE_RE = re.compile(r"\bwhere[ \t]*=[ \t]*\[(?P<items>[^\]]*)\]")
_STRING_RE = re.compile(r"""["']([^"'\n]*)["']""")


class SetuptoolsAttrLookup(NamedTuple):
    """What setuptools reads for an ``attr``: the files ``_find_module`` tries, and the attribute.

    ``paths`` is ``(<path>.py, <path>/__init__.py)``, relative to the project root and in the
    order setuptools tries them; it reads only the first that exists.
    """

    paths: tuple[str, str]
    attribute: str


def _pairs(text: str) -> dict[str, str]:
    """The key-to-string pairs of a TOML table body or of an inline table's contents."""
    return {
        _first(match, "double_key", "single_key", "bare_key"): _first(
            match, "double_value", "single_value"
        )
        for match in _PAIR_RE.finditer(text)
    }


def _first(match: re.Match[str], *groups: str) -> str:
    """The first of ``groups`` that matched, the empty string included."""
    return next(value for group in groups if (value := match.group(group)) is not None)


def _declared_package_dir(tables: dict[str, str]) -> dict[str, str]:
    """The ``package-dir`` mapping, from ``[tool.setuptools]`` or its own table."""
    mapping: dict[str, str] = {}
    inline = _PACKAGE_DIR_RE.search(tables.get(_SETUPTOOLS_TABLE, ""))
    if inline is not None:
        mapping.update(_pairs(inline.group("pairs")))
    mapping.update(_pairs(tables.get(_PACKAGE_DIR_TABLE, "")))
    return mapping


def _find_where(tables: dict[str, str]) -> list[str] | None:
    """The ``where`` of a ``packages.find`` declaration, ``["."]`` when it names none.

    ``None`` when ``packages`` is no ``find`` declaration: a list, or not declared.
    """
    declarations: list[str] = []
    packages = _PACKAGES_RE.search(tables.get(_SETUPTOOLS_TABLE, ""))
    if packages is not None and _FIND_RE.search(packages.group("value")):
        declarations.append(packages.group("value"))
    packages_table = tables.get(_PACKAGES_TABLE)
    if packages_table is not None and _FIND_RE.search(packages_table):
        declarations.append(packages_table)
    if _PACKAGES_FIND_TABLE in tables:
        declarations.append(tables[_PACKAGES_FIND_TABLE])
    if not declarations:
        return None
    for declaration in declarations:
        where = _WHERE_RE.search(declaration)
        if where is not None:
            return _STRING_RE.findall(where.group("items"))
    return ["."]


def _declares_a_layout(tables: dict[str, str]) -> bool:
    """Whether ``packages`` or ``py-modules`` is declared, which turns the discovery off."""
    setuptools = tables.get(_SETUPTOOLS_TABLE, "")
    return (
        _PACKAGES_RE.search(setuptools) is not None
        or _PY_MODULES_RE.search(setuptools) is not None
        or _PACKAGES_TABLE in tables
        or _PACKAGES_FIND_TABLE in tables
    )


def _package_dir(tables: dict[str, str], project_root: Path) -> dict[str, str]:
    """The ``package_dir`` setuptools' configuration hands ``read_attr``.

    ``find_packages`` fills the ``""`` mapping from a ``where`` of one directory other than the
    root, and keeps a declared one. The discovery runs only when nothing declares the layout,
    and takes ``src`` as the ``""`` mapping when ``src/`` is a directory.
    """
    mapping = _declared_package_dir(tables)
    where = _find_where(tables)
    if where is not None and len(where) == 1 and PurePosixPath(where[0]) != PurePosixPath():
        mapping.setdefault("", where[0])
    named = any(package != "" for package in mapping)
    discovered = not _declares_a_layout(tables) and not named
    if discovered and "" not in mapping and (project_root / _SRC_LAYOUT).is_dir():
        mapping[""] = _SRC_LAYOUT
    return mapping


def _module_path(module: str, package_dir: dict[str, str]) -> str:
    """Where setuptools' ``find_package_path`` puts ``module``, relative to the project root."""
    parts = module.split(".")
    for end in range(len(parts), 0, -1):
        package = ".".join(parts[:end])
        if package in package_dir:
            return PurePosixPath(package_dir[package], *parts[end:]).as_posix()
    return PurePosixPath(package_dir.get("") or "", *parts).as_posix()


def setuptools_attr_lookup(
    attr: str, tables: Sequence[tuple[str, str]], project_root: Path
) -> SetuptoolsAttrLookup:
    """The files setuptools reads for ``attr``, and the attribute it reads from them.

    ``tables`` are the ``(header, body)`` pairs of the project's ``pyproject.toml``, comments
    removed; ``project_root`` is where a ``src`` directory is looked for, as setuptools'
    discovery looks for it.
    """
    dotted, _, attribute = attr.rpartition(".")
    path = _module_path(dotted or _BARE_MODULE, _package_dir(dict(tables), project_root))
    return SetuptoolsAttrLookup((f"{path}.py", f"{path}/__init__.py"), attribute)
