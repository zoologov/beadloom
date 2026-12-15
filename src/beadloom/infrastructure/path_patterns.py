"""A test file by its path: a test pattern matched against it, and the folders no test is in.

The test index decides by a file's path whether the file is a test, and since BDL-UX #375
``sync-check`` must decide the same for a file the index has not read yet: a test added
beside the code since the last reindex is no untracked file of its node. The matching lives
here, in the lowest layer, so the test layout (``context_oracle``), the test index
(``application``) and the freshness check (``doc_sync``) reach one definition rather than a
copy each, which a peer import between two domains would otherwise force.
"""

# beadloom:domain=infrastructure
# beadloom:component=path-patterns

from __future__ import annotations

from fnmatch import fnmatchcase
from functools import lru_cache
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterable

#: The folders the test index never reads a test in, whatever a file's name: bytecode, jest
#: snapshots (whose ``x.test.ts.snap`` names match ``*.test.*``) and installed packages.
TEST_SKIP_DIRS = frozenset({"__pycache__", "__snapshots__", "node_modules"})

#: The folder separator a pattern states a folder with, and the wildcard for any
#: number of folders.
_FOLDER = "/"
_ANY_FOLDERS = "**"


def pattern_matches(pattern: str, path: str) -> bool:
    """Whether *pattern* matches the end of the project-relative *path*.

    A pattern without a ``/`` matches the file name. One with a ``/`` matches the
    path's last folders and its name, segment by segment, where a ``**`` segment
    stands for any number of folders — none between two segments, at least one
    at the end, because a path names a file. Matching is case-sensitive on every
    platform, as the binding's paths are.
    """
    parts = PurePosixPath(path).parts
    if _FOLDER not in pattern:
        return bool(parts) and fnmatchcase(parts[-1], pattern)
    segments = tuple(segment for segment in pattern.split(_FOLDER) if segment)
    return any(_segments_match(segments, parts[start:]) for start in range(len(parts)))


@lru_cache(maxsize=4096)
def _segments_match(segments: tuple[str, ...], parts: tuple[str, ...]) -> bool:
    if not segments:
        return not parts
    head, rest = segments[0], segments[1:]
    if head == _ANY_FOLDERS:
        if not rest:
            return bool(parts)
        return any(_segments_match(rest, parts[skip:]) for skip in range(len(parts) + 1))
    return bool(parts) and fnmatchcase(parts[0], head) and _segments_match(rest, parts[1:])


def is_test_path(path: str, patterns: Iterable[str]) -> bool:
    """Whether the project-relative *path* names a test by one of *patterns*.

    A path inside a folder of :data:`TEST_SKIP_DIRS` is no test whatever its name, as the
    test index reads it.
    """
    if TEST_SKIP_DIRS.intersection(PurePosixPath(path).parts):
        return False
    return any(pattern_matches(pattern, path) for pattern in patterns)
