"""Shared file-system scanning vocabulary for the onboarding scanner."""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.infrastructure.scan_paths import CODE_EXTENSIONS

if TYPE_CHECKING:
    from pathlib import Path

# Known manifest files.
_MANIFESTS = frozenset(
    {
        "pyproject.toml",
        "package.json",
        "go.mod",
        "Cargo.toml",
        "pom.xml",
        "build.gradle",
        "Gemfile",
        "composer.json",
    }
)

# Known source directories.
_SOURCE_DIRS = frozenset(
    {
        "src",
        "lib",
        "app",
        "services",
        "packages",
        "cmd",
        "internal",
        "backend",
        "frontend",
        "server",
        "client",
        "api",
        "web",
        "mobile",
        # React Native / Expo common directories.
        "components",
        "hooks",
        "contexts",
        "modules",
        "screens",
        "navigation",
        "store",
        "providers",
        "features",
    }
)

# Directories to skip during top-level fallback scan.
_SKIP_DIRS = frozenset(
    {
        "node_modules",
        "venv",
        "__pycache__",
        "dist",
        "build",
        "target",
        "vendor",
        "coverage",
        "htmlcov",
        "static",
        "assets",
        "docs",
        "test",
        "tests",
        "scripts",
        "bin",
        "tmp",
        "log",
        "logs",
        "mysql-data",
        "nginx",
    }
)

# Directories to skip during recursive file scanning (inside source dirs).
_RECURSIVE_SKIP = frozenset(
    {
        "node_modules",
        "__pycache__",
        "venv",
        ".venv",
        "dist",
        "build",
        "target",
        "vendor",
        ".git",
        ".mypy_cache",
        ".ruff_cache",
        ".pytest_cache",
        "htmlcov",
        "coverage",
    }
)

# Directories to exclude from architecture node generation during clustering.
# These contain generated/third-party/non-code assets, not project architecture.
_CLUSTER_SKIP = frozenset(
    {
        "static",
        "staticfiles",
        "templates",
        "migrations",
        "fixtures",
        "locale",
        "locales",
        "media",
        "assets",
        "css",
        "scss",
        "fonts",
        "images",
        "img",
        "icons",
    }
)

#: The code extensions ``init`` reads through a manifest and never by folder. A Swift file is
#: read through the ``Package.swift`` target that holds it (BDL-076 B7), and one outside every
#: target is named as unread rather than guessed into a folder node, since an Xcode target's
#: files are listed in ``project.pbxproj`` and not by folder (BDL-076 R2 finding 7).
_READ_THROUGH_A_MANIFEST = frozenset({".swift"})

#: The code extensions the folder scan reads: the index's one list (BDL-UX #376), less what
#: ``init`` reads through a manifest. A second list kept here had ``.rb``, which the index
#: does not read, and lacked ``.mjs``, ``.cjs``, ``.kts`` and the C family, which it does.
_CODE_EXTENSIONS = CODE_EXTENSIONS - _READ_THROUGH_A_MANIFEST


def _is_in_skip_dir(file_path: Path, base: Path) -> bool:
    """Check if *file_path* is inside a directory that should be skipped."""
    return any(part in _RECURSIVE_SKIP for part in file_path.relative_to(base).parts)


def _sanitize_ref_id(name: str) -> str:
    """Sanitize a directory name for use as a ref_id.

    Strips parentheses so that names like ``(tabs)`` become ``tabs``.
    """
    return name.replace("(", "").replace(")", "")
