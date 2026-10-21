"""The project scan ``init`` makes reads the code extensions the index reads (BDL-UX #376).

``beadloom-gzla``. The scanner kept a list of its own, with ``.rb`` in and ``.mjs``, ``.cjs``,
``.kts``, ``.swift`` and the C family out, so a folder of ES modules or of C was no source
folder to ``init`` while the index reads both, and a folder of Ruby was one although the index
reads no Ruby. Swift stays out of the folder scan: ``init`` reads it through the
``Package.swift`` target that holds it and names the rest as unread (BDL-076 R2 finding 7).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.onboarding.scanner import scan_project

if TYPE_CHECKING:
    from pathlib import Path


def _write(root: Path, rel: str, text: str = "x\n") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.mark.parametrize(
    "rel",
    [
        "tools/build.mjs",
        "tools/build.cjs",
        "gradle/settings.kts",
        "native/add.c",
        "native/add.hpp",
    ],
)
def test_a_folder_holding_only_code_the_index_reads_is_a_source_folder(
    tmp_path: Path, rel: str
) -> None:
    _write(tmp_path, "src/app/core.py")
    _write(tmp_path, rel)

    scan = scan_project(tmp_path)

    folder, _, name = rel.partition("/")
    assert folder in scan["source_dirs"]
    assert "." + name.rsplit(".", 1)[1] in scan["languages"]
    assert scan["file_count"] == 2


def test_a_folder_holding_only_ruby_is_no_source_folder(tmp_path: Path) -> None:
    _write(tmp_path, "src/app/core.py")
    _write(tmp_path, "legacy/tool.rb")

    scan = scan_project(tmp_path)

    assert scan["source_dirs"] == ["src"]
    assert scan["languages"] == [".py"]


def test_a_swift_file_outside_a_package_is_no_source_folder(tmp_path: Path) -> None:
    _write(tmp_path, "src/app/core.py")
    _write(tmp_path, "ios/Bridge.swift")

    scan = scan_project(tmp_path)

    assert scan["source_dirs"] == ["src"]
