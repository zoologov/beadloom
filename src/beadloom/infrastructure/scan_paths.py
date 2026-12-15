"""What the code index scans: the directories ``config.yml`` names and the files in them.

A small, domain-agnostic reader. Lives in the infrastructure layer so that domains (e.g.
``graph``) can resolve scan directories without reaching UP into the ``application``
layer — closing the historic ``graph -> application`` layering inversion (BDL-059 S3).

The code extensions the index reads live here too, with the walk that reads them, since
BDL-UX #375: ``sync-check``'s untracked-file check, a domain, judges the files the index
would read, and it can only read the same set if both reach one list and one walk. The
language each of them is written in lives here for the same reason (BDL-UX #377): the docs
audit, a domain, counts the languages the index reads.
"""

# beadloom:domain=infrastructure
# beadloom:component=scan-paths

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

# Default scan directories when config.yml has no scan_paths.
_DEFAULT_SCAN_DIRS = ("src", "lib", "app")

#: The file extensions the index reads as code under a scan path, whether or not a grammar
#: for one is installed: ``file_index`` records every such file, and a missing grammar
#: costs the symbols only.
CODE_EXTENSIONS = frozenset(
    {
        ".py",
        ".ts",
        ".tsx",
        ".js",
        ".jsx",
        # ES and CommonJS modules (BDL-080, closing `beadloom-zd4m`): read here,
        # where both the reindex and the change detector read the code extensions.
        ".mjs",
        ".cjs",
        ".vue",
        ".go",
        ".rs",
        ".kt",
        ".kts",
        ".java",
        ".swift",
        ".m",
        ".mm",
        ".c",
        ".h",
        ".cpp",
        ".hpp",
    }
)


#: The language each code extension the index reads is written in, by its own name: the one
#: mapping, read by the reindex's report of code it read no symbol from and by the docs
#: audit's ``language_count`` fact. The audit kept a mapping of its own until BDL-UX #377; it
#: lacked ``.mjs``, ``.cjs``, ``.vue``, ``.kts`` and ``.mm`` and held ``.cc``, which the index
#: does not read. Its keys are :data:`CODE_EXTENSIONS`, asserted by a test.
LANGUAGE_OF: dict[str, str] = {
    ".py": "Python",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".vue": "Vue",
    ".go": "Go",
    ".rs": "Rust",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".java": "Java",
    ".swift": "Swift",
    ".m": "Objective-C",
    ".mm": "Objective-C",
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".hpp": "C++",
}


def resolve_scan_paths(project_root: Path) -> list[str]:
    """Resolve source scan directories from config.yml.

    Reads ``scan_paths`` from ``.beadloom/config.yml``.  Falls back to
    ``["src", "lib", "app"]`` when config is absent or has no scan_paths.
    """
    config_path = project_root / ".beadloom" / "config.yml"
    if config_path.exists():
        import yaml

        config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
        paths = config.get("scan_paths")
        if isinstance(paths, list) and paths:
            return [str(p) for p in paths]
    return list(_DEFAULT_SCAN_DIRS)


def scan_code_files(project_root: Path) -> list[str]:
    """Every file the index reads as code, project-relative in POSIX spelling, sorted.

    Each scan directory on disk is walked at any depth, and a file is read when its
    extension is in :data:`CODE_EXTENSIONS`: the walk the reindex makes to fill
    ``file_index``. A scan path that is not a directory reads nothing.
    """
    found: set[str] = set()
    for dirname in resolve_scan_paths(project_root):
        scan_dir = project_root / dirname
        if not scan_dir.is_dir():
            continue
        found.update(
            path.relative_to(project_root).as_posix()
            for path in scan_dir.rglob("*")
            if path.suffix in CODE_EXTENSIONS and path.is_file()
        )
    return sorted(found)
