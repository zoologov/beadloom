"""No pair of this repository's documents names a file under a declared test root (#366).

BDL-083 S4. This repository declares ``src/beadloom/site_scaffold/e2e`` a test root inside
the sources. On the S3 version (``68e8aa8d``) the 33 Playwright specs there, with their
helpers and the runner's configuration, formed 54 pairs with ``services/vitepress-site.md``,
so an edit to a browser test marked the site's document stale (``sync-check`` rc 2). By the
owner's ruling of 2026-10-20 a file under a declared test root is a test wherever the root
lies, and pairs with no document. The engine's rule is pinned on small projects beside the
code; this file holds it on the one tree that met it.

The declared roots are read from ``.beadloom/config.yml`` directly, not through the code
under test, so a reader that forgot a root cannot also forget to check it.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

import pytest
import yaml
from click.testing import CliRunner

from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

#: The one root this repository declares inside its sources, named so that the population
#: guard fails if the declaration moves rather than letting the check pass over nothing.
SITE_SPECS_ROOT = "src/beadloom/site_scaffold/e2e"


def _declared_roots(root: Path) -> list[str]:
    config = yaml.safe_load((root / ".beadloom" / "config.yml").read_text(encoding="utf-8"))
    return [str(r).strip("/") + "/" for r in config["tests"]["roots"]]


def _files_under(root: Path, prefix: str) -> list[Path]:
    """The files on disk under *prefix*: the snapshot of a clean room carries no git."""
    return [path for path in (root / prefix).rglob("*") if path.is_file()]


@pytest.fixture(scope="module")
def paired_code_paths(self_check_snapshot: Path) -> list[str]:
    """Every code path a ``sync-check`` pair names on this repository's snapshot."""
    result = CliRunner().invoke(
        main, ["sync-check", "--json", "--project", str(self_check_snapshot)]
    )
    assert result.exit_code in {0, 2}, result.output
    return [str(p["code_path"]) for p in json.loads(result.stdout)["pairs"] if p.get("code_path")]


def test_the_site_specs_root_is_declared_and_holds_files(self_check_snapshot: Path) -> None:
    # Arrange
    roots = _declared_roots(self_check_snapshot)

    # Act
    held = _files_under(self_check_snapshot, SITE_SPECS_ROOT)

    # Assert
    assert f"{SITE_SPECS_ROOT}/" in roots, roots
    assert held, f"no file under {SITE_SPECS_ROOT}"


def test_no_pair_names_a_file_under_a_declared_test_root(
    self_check_snapshot: Path, paired_code_paths: list[str]
) -> None:
    # Arrange
    roots = _declared_roots(self_check_snapshot)

    # Act
    under_a_root = sorted(p for p in paired_code_paths if p.startswith(tuple(roots)))

    # Assert
    assert under_a_root == [], f"{len(under_a_root)} pair(s) name a test: {under_a_root[:5]}"
