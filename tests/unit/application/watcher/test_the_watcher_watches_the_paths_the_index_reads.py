"""The watcher watches the paths the index reads, and its first line names them (BDL-UX #377).

``beadloom-ywff``. ``watched_paths`` read four fixed folders, ``docs``, ``src``, ``lib`` and
``app``, beside the graph directory. It now reads the docs directory and the scan paths from
``.beadloom/config.yml``, the readers the index reads them through, and the defaults of both
are the folders the fixed list named, so a project that declares nothing watches what it did.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.watcher import watched_paths, watched_paths_line

if TYPE_CHECKING:
    from pathlib import Path


def _project(root: Path, config: str, dirs: tuple[str, ...]) -> None:
    (root / ".beadloom" / "_graph").mkdir(parents=True)
    (root / ".beadloom" / "config.yml").write_text(config, encoding="utf-8")
    for rel in dirs:
        (root / rel).mkdir(parents=True, exist_ok=True)


def _spelled(root: Path, paths: list[Path]) -> list[str]:
    return [path.relative_to(root).as_posix() for path in paths]


def test_the_scan_paths_are_watched_in_the_order_the_configuration_names_them(
    tmp_path: Path,
) -> None:
    _project(tmp_path, "scan_paths:\n- web/src\n- api/src\n", ("web/src", "api/src", "src"))

    assert _spelled(tmp_path, watched_paths(tmp_path)) == [
        ".beadloom/_graph",
        "web/src",
        "api/src",
    ]


def test_the_configured_docs_directory_is_watched_and_the_default_one_is_not(
    tmp_path: Path,
) -> None:
    _project(tmp_path, "docs_dir: handbook\nscan_paths:\n- src\n", ("handbook", "docs", "src"))

    assert _spelled(tmp_path, watched_paths(tmp_path)) == [".beadloom/_graph", "handbook", "src"]


def test_a_project_that_declares_nothing_watches_the_default_folders(tmp_path: Path) -> None:
    for rel in (".beadloom/_graph", "docs", "src", "lib", "app", "frontend"):
        (tmp_path / rel).mkdir(parents=True)

    assert _spelled(tmp_path, watched_paths(tmp_path)) == [
        ".beadloom/_graph",
        "docs",
        "src",
        "lib",
        "app",
    ]


def test_the_first_line_names_how_many_paths_and_which(tmp_path: Path) -> None:
    paths = [tmp_path / ".beadloom" / "_graph", tmp_path / "backend" / "src"]

    assert (
        watched_paths_line(tmp_path, paths) == "2 path(s) watched: .beadloom/_graph, backend/src"
    )


def test_the_first_line_names_zero(tmp_path: Path) -> None:
    assert watched_paths_line(tmp_path, []) == "0 path(s) watched: none"
