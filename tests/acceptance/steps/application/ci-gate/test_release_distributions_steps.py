"""Build real distributions on temporary release inputs."""

# beadloom:feature=ci-gate
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
from typing import TYPE_CHECKING

import pytest
from pytest_bdd import given, scenarios, then, when

from beadloom import __version__
from tests.support.committed_project import commit_project
from tests.support.package_under_test import SHIPPED_FROM

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/ci-gate/release_distributions.feature")

PRIVATE = (
    ".beads/issues.jsonl",
    ".beads/interactions.jsonl",
    ".claude/settings.json",
    ".beadloom/config.yml",
    ".cursor/rules/local.mdc",
    ".codex/config.toml",
    ".env",
    "AGENTS.md",
    "development/Issues.md",
    "local-notes.txt",
    "migration/decisions.json",
    "migration/private.py",
    "src/beadloom/.beads/issues.jsonl",
)


@pytest.fixture()
def source(tmp_path: Path) -> Path:
    root = tmp_path / "source"
    root.mkdir()
    for name in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copyfile(SHIPPED_FROM / name, root / name)
    for name in ("src/beadloom", "migration"):
        shutil.copytree(
            SHIPPED_FROM / name,
            root / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
        )
    return root


@given("the release source alongside private tracker, client and planning files")
def _source(source: Path) -> None:
    shutil.copyfile(SHIPPED_FROM / ".gitignore", source / ".gitignore")
    for name in PRIVATE:
        path = source / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("private fixture", encoding="utf-8")


@given("the release inputs in a local repository at a known commit", target_fixture="commit")
def _commit(source: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    for name in list(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    template = tmp_path / "empty-template"
    template.mkdir()
    monkeypatch.setenv("GIT_TEMPLATE_DIR", str(template))
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "")
    return commit_project(source)


@when("the release build makes a source archive and a wheel from it", target_fixture="packed")
def _build(source: Path, tmp_path: Path) -> tuple[set[str], set[str]]:
    uv = shutil.which("uv")
    assert uv is not None, "Building release distributions requires uv on PATH"
    dist = tmp_path / "dist"
    result = subprocess.run(  # noqa: S603 - fixed build command on a test copy
        [uv, "build", "--out-dir", str(dist), str(source)], capture_output=True
    )
    assert result.returncode == 0, result.stderr
    (sdist,) = dist.glob("*.tar.gz")
    (wheel,) = dist.glob("*.whl")
    with tarfile.open(sdist) as archive, zipfile.ZipFile(wheel) as installed:
        return {name.partition("/")[2] for name in archive.getnames()}, set(installed.namelist())


@then("neither archive carries the private files")
def _private(packed: tuple[set[str], set[str]]) -> None:
    sdist, wheel = packed
    assert not set(PRIVATE).intersection(sdist)
    assert not {p.removeprefix("src/") for p in PRIVATE}.intersection(wheel)


@then("the wheel contains the public package and all its resources")
def _wheel(packed: tuple[set[str], set[str]]) -> None:
    _, wheel = packed
    assert {
        "beadloom/__init__.py",
        "beadloom/py.typed",
        "beadloom/application/work/work-apply.v1.schema.json",
        "beadloom/application/work/work-inspect.v1.schema.json",
        "beadloom/ai_agents/ai_techwriter/recipe.yaml",
        "beadloom/ai_agents/ai_techwriter/provision-runner.sh",
        "beadloom/site_scaffold/.vitepress/config.mjs",
    } <= wheel
    assert not any(name.startswith("migration/") for name in wheel)


@then("the source archive contains the build inputs for that same package")
def _sdist(packed: tuple[set[str], set[str]]) -> None:
    sdist, wheel = packed
    assert {"pyproject.toml", "README.md", "LICENSE", "PKG-INFO"} <= sdist
    assert {"migration/README.md", "migration/__main__.py", "migration/switch.py"} <= sdist
    assert {p for p in sdist if p.startswith("src/")} == {
        f"src/{p}" for p in wheel if p.startswith("beadloom/")
    }


def _check(source: Path, commit: str) -> subprocess.CompletedProcess[str]:
    tool = SHIPPED_FROM / "tests/release/check_distributions.py"
    return subprocess.run(  # noqa: S603 - fixed checker on the temporary repository
        [
            sys.executable,
            "-I",
            "-S",
            str(tool),
            str(source.parent / "dist"),
            "--commit",
            commit,
            "--release",
            __version__,
        ],
        cwd=source,
        capture_output=True,
        encoding="utf-8",
        timeout=30,
    )


@then("the offline check records that commit, both archives and the source-only kit")
def _evidence(source: Path, commit: str, packed: tuple[set[str], set[str]]) -> None:
    result = _check(source, commit)
    assert result.returncode == 0, result.stderr
    record = json.loads(result.stdout)
    assert record["commit"] == commit
    assert record["release"] == __version__
    assert record["inputs"]["files"] == len(packed[0]) - 1  # PKG-INFO is generated
    assert record["kit"]["files"] == 9
    assert record["archives"] == {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (source.parent / "dist").glob("beadloom-*")
    }


@then("rebuilding with an uncommitted kit change fails the same check")
def _changed_source(source: Path, commit: str, tmp_path: Path) -> None:
    (source / "migration/switch.py").write_bytes(b"# changed before rebuilding\n")
    _build(source, tmp_path)
    result = _check(source, commit)
    assert result.returncode == 1, result.stderr
    assert "migration/switch.py" in result.stderr
    assert not result.stdout


@when("the source archive loses its gzip trailer")
def _truncate(tmp_path: Path) -> None:
    (sdist,) = (tmp_path / "dist").glob("*.tar.gz")
    sdist.write_bytes(sdist.read_bytes()[:-8])


@then("the offline check refuses the pair without recording evidence")
def _damaged_archive(source: Path, commit: str) -> None:
    result = _check(source, commit)
    assert result.returncode == 1, result.stdout
    assert "Distribution check failed" in result.stderr
    assert "Traceback" not in result.stderr
    assert not result.stdout
