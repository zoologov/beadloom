"""Guard the exact files handed to the release workflow, before any upload."""

# beadloom:feature=ci-gate
from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
import zipfile
from typing import TYPE_CHECKING

import pytest
import yaml

from tests.support.committed_project import commit_project, git
from tests.support.repository_root import REPO_ROOT

if TYPE_CHECKING:
    from pathlib import Path

RELEASE = "10.0.0"
NAME = f"beadloom-{RELEASE}"
WHEEL = f"{NAME}-py3-none-any.whl"
SDIST = f"{NAME}.tar.gz"
METADATA = f"Name: beadloom\nVersion: {RELEASE}\n\n".encode()
OFFLINE_KIT = (
    "migration/README.md",
    "migration/__init__.py",
    "migration/__main__.py",
    "migration/assignments.py",
    "migration/configuration.py",
    "migration/inventory.py",
    "migration/issues.py",
    "migration/storage.py",
    "migration/switch.py",
)


def _check(project: Path, *, error: str | None = None, explicit: bool = False) -> None:
    """Run the same stdlib-only distribution checker as the release job."""
    command = [sys.executable, "-I", "-S", str(REPO_ROOT / "tests/release/check_distributions.py")]
    if explicit:
        command.extend(["--project", str(project), str(project / "dist")])
    else:
        command.append("dist")
    result = subprocess.run(  # noqa: S603
        command,
        cwd=None if explicit else project,
        capture_output=True,
        encoding="utf-8",
        timeout=15,
    )
    if error is None:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode == 1, result.stderr
        assert "Distribution check failed." in result.stderr
        assert error in result.stderr


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    for path in (
        "pyproject.toml",
        "README.md",
        "LICENSE",
        "src/beadloom/__init__.py",
        "src/beadloom/py.typed",
        "src/beadloom/site_scaffold/.vitepress/config.mjs",
        *OFFLINE_KIT,
    ):
        dest = tmp_path / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"fixture")
    (tmp_path / "src/beadloom/__init__.py").write_bytes(f'__version__ = "{RELEASE}"\n'.encode())
    (tmp_path / "dist").mkdir()
    return tmp_path


def _pack(
    project: Path,
    *,
    source_extra: str = "",
    wheel_extra: str = "",
    omit: str = "",
    pkg_info: bytes = METADATA,
    metadata: bytes = METADATA,
    mode: int = 0o644,
    source_mode: int = 0o644,
) -> None:
    files = {
        p.relative_to(project).as_posix(): p.read_bytes()
        for p in project.rglob("*")
        if p.is_file() and p.relative_to(project).parts[0] not in {".git", "dist"}
    }
    with tarfile.open(project / "dist" / SDIST, "w:gz") as archive:
        for path in [*files, "PKG-INFO", *([source_extra] if source_extra else [])]:
            entry = tarfile.TarInfo(f"{NAME}/{path}")
            if path == "src/beadloom/py.typed":
                entry.mode = source_mode
            contents = files.get(path, pkg_info)
            entry.size = len(contents)
            archive.addfile(entry, io.BytesIO(contents))
    with zipfile.ZipFile(project / "dist" / WHEEL, "w") as wheel:
        for path in files:
            if path.startswith("src/") and path != omit:
                info = zipfile.ZipInfo(path.removeprefix("src/"))
                info.external_attr = (mode if path == "src/beadloom/py.typed" else 0o644) << 16
                wheel.writestr(info, files[path])
        for meta in ("METADATA", "WHEEL", "entry_points.txt", "licenses/LICENSE", "RECORD"):
            wheel.writestr(
                f"{NAME}.dist-info/{meta}", metadata if meta == "METADATA" else b"fixture"
            )
        if wheel_extra:
            wheel.writestr(wheel_extra, b"private")


@pytest.mark.parametrize("explicit", [False, True])
def test_accepts_the_expected_pair(project: Path, explicit: bool) -> None:
    _pack(project)
    _check(project, explicit=explicit)


def test_repository_ignore_rules_are_not_release_metadata(project: Path) -> None:
    (project / ".gitignore").write_bytes(b"fixture")
    _pack(project)
    _check(project, error="gitignore")


def test_rejects_an_outdated_source_even_when_the_filename_matches(project: Path) -> None:
    _pack(project)
    (project / "migration/switch.py").write_bytes(b"changed")
    _check(project, error="migration/switch.py", explicit=True)


@pytest.mark.parametrize(
    "extra",
    [
        {"source_extra": ".beads/issues.jsonl"},
        {"source_extra": "development/Issues.md"},
        {"source_extra": "migration/recipe.json"},
        {"source_extra": "migration/local.py"},
        {"source_extra": "README.md"},
        {"wheel_extra": "beadloom/.claude/settings.json"},
        {"wheel_extra": "migration/__main__.py"},
        {"wheel_extra": "beadloom/private.txt"},
        {"omit": "src/beadloom/py.typed"},
    ],
)
def test_rejects_unexpected_duplicate_or_missing_members(
    project: Path, extra: dict[str, str]
) -> None:
    _pack(
        project,
        source_extra=extra.get("source_extra", ""),
        wheel_extra=extra.get("wheel_extra", ""),
        omit=extra.get("omit", ""),
    )
    error = "duplicate members" if extra.get("source_extra") == "README.md" else "unexpected"
    _check(project, error=error)


def test_rejects_stale_distributions_left_in_the_upload_directory(project: Path) -> None:
    _pack(project)
    (project / "dist" / "old.whl").touch()
    _check(project, error="Expected only one")


@pytest.fixture()
def revision(project: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    for name in list(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_TEMPLATE_DIR", str(project / "dist"))  # empty at init
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "")
    return commit_project(project)


def _candidate(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    script = REPO_ROOT / "tests/release/check_distributions.py"
    return subprocess.run(  # noqa: S603 - read the test repository with the local checker
        [
            sys.executable,
            "-I",
            "-S",
            str(script),
            "--project",
            str(project),
            str(project / "dist"),
            *args,
        ],
        cwd=project.parent,
        capture_output=True,
        encoding="utf-8",
        timeout=15,
    )


def _inspect(project: Path, revision: str, *, error: str = "", version: str = RELEASE) -> str:
    result = _candidate(project, "--release", version, "--commit", revision)
    if error:
        assert result.returncode == 1, (result.stderr, result.stdout)
        assert error in result.stderr and "Traceback" not in result.stderr
        assert not result.stdout
    else:
        assert result.returncode == 0, result.stderr
    return result.stdout


def _manifest(project: Path, names: list[str]) -> dict[str, int | str]:
    rows = (
        name.encode() + b"\0" + hashlib.sha256((project / name).read_bytes()).digest()
        for name in sorted(names)
    )
    return {"files": len(names), "sha256": hashlib.sha256(b"".join(rows)).hexdigest()}


def test_evidence_measures_the_checked_bytes(project: Path, revision: str) -> None:
    _pack(project)
    summary = _inspect(project, revision)
    assert _inspect(project, revision) == summary
    assert json.loads(summary) == {
        "commit": revision,
        "release": RELEASE,
        "inputs": _manifest(project, git(project, "ls-files").splitlines()),
        "kit": _manifest(project, list(OFFLINE_KIT)),
        "archives": {
            name: hashlib.sha256((project / "dist" / name).read_bytes()).hexdigest()
            for name in (SDIST, WHEEL)
        },
    }


@pytest.mark.parametrize("path", ["src/beadloom/py.typed", "migration/switch.py", "README.md"])
def test_matching_uncommitted_inputs_and_rebuilt_archives_fail(
    project: Path, revision: str, path: str
) -> None:
    (project / path).write_bytes(b"changed")
    git(project, "add", path)
    _pack(project)
    _check(project)
    _inspect(project, revision, error=path)


@pytest.mark.parametrize("add", [True, False])
def test_public_file_set_must_match_the_commit(project: Path, revision: str, add: bool) -> None:
    if add:
        (project / "src/beadloom/new.py").touch()
    else:
        (project / "src/beadloom/py.typed").unlink()
    _pack(project)
    _check(project)
    _inspect(project, revision, error="Git")


def test_the_commit_must_be_the_checkout_head(project: Path, revision: str) -> None:
    _pack(project)
    for wrong in ("c" * 40, git(project, "rev-parse", "HEAD^{tree}")):
        assert wrong != revision
        _inspect(project, wrong, error="commit")


def test_missing_repository_cannot_produce_a_record(project: Path) -> None:
    _pack(project)
    _inspect(project, "a" * 40, error="Git")


def test_replace_refs_do_not_substitute_a_different_commit(project: Path, revision: str) -> None:
    (project / "README.md").write_bytes(b"edited")
    rewritten = commit_project(project)
    git(project, "update-ref", "HEAD", revision)
    git(project, "replace", revision, rewritten)
    _pack(project)
    _check(project)
    _inspect(project, revision, error="README.md")


def test_refuse_an_extra_export_input_even_when_absent_from_archives(
    project: Path, revision: str
) -> None:
    unknown = project / "migration/local.py"
    unknown.write_bytes(b"fixture")
    revision = commit_project(project)
    unknown.unlink()
    _pack(project)
    _check(project)
    _inspect(project, revision, error="migration/local.py")


@pytest.mark.parametrize("filename", [SDIST, WHEEL])
def test_evidence_rejects_replaced_archives(project: Path, revision: str, filename: str) -> None:
    _pack(project)
    archive = project / "dist" / filename
    alternate = archive.rename(project / filename)
    archive.symlink_to(alternate)
    _inspect(project, revision, error="Expected only one")


@pytest.mark.parametrize("filename", [SDIST, WHEEL])
def test_evidence_rejects_an_unreadable_archive(
    project: Path, revision: str, filename: str
) -> None:
    _pack(project)
    (project / "dist" / filename).write_bytes(b"damaged")
    _inspect(project, revision, error="Distribution check failed")


def test_rejects_wheel_only_payload_change(project: Path, revision: str) -> None:
    _pack(project)
    path = project / "dist" / WHEEL
    with zipfile.ZipFile(path) as original:
        contents = {entry: original.read(entry) for entry in original.namelist()}
    contents["beadloom/py.typed"] = b"changed"
    with zipfile.ZipFile(path, "w") as replacement:
        for entry, data in contents.items():
            replacement.writestr(entry, data)
    _inspect(project, revision, error="Wheel mismatch for beadloom/py.typed")


def test_evidence_rejects_a_link_as_the_checkout_root(project: Path, revision: str) -> None:
    _pack(project)
    link = project / "alias"
    link.symlink_to(project, target_is_directory=True)
    _inspect(link, revision, error="root")


@pytest.mark.parametrize(
    "arg", ["--help", "-h", "--commit", "--release", "--project", "--comm", "--rel"]
)
def test_evidence_disallows_help_and_ambiguous_options(project: Path, arg: str) -> None:
    extra = [arg] if arg in {"--help", "-h"} else [arg, "a" * 40]
    result = _candidate(project, "--commit", "a" * 40, "--release", RELEASE, *extra)
    assert result.returncode == 2 and not result.stdout


@pytest.mark.parametrize(
    "args",
    [
        ["--release", RELEASE],
        ["--commit", "a" * 40],
        ["--commit", "0" * 40, "--release", RELEASE],
        ["--commit", "HEAD", "--release", RELEASE],
        ["--commit", "a" * 40, "--release", "10.0.0rc1"],
    ],
)
def test_evidence_requires_a_commit_and_final_release(project: Path, args: list[str]) -> None:
    result = _candidate(project, *args)
    assert result.returncode == 2 and not result.stdout


def test_version_must_match_the_archive_pair(project: Path, revision: str) -> None:
    _pack(project)
    _inspect(project, revision, version="10.0.1", error="release")


@pytest.mark.parametrize("field", ["pkg_info", "metadata"])
@pytest.mark.parametrize(
    "value",
    [
        b"Name: wrong\nVersion: 10.0.0\n",
        b"Name: beadloom\n",
        METADATA.replace(b"10.0.0", b"10.0.1"),
        b"Version: 10.0.0\n" + METADATA,
    ],
)
def test_both_metadata_records_identify_the_release(
    project: Path, revision: str, field: str, value: bytes
) -> None:
    if field == "pkg_info":
        _pack(project, pkg_info=value)
    else:
        _pack(project, metadata=value)
    _inspect(project, revision, error="metadata")


def test_source_version_must_agree_without_importing(project: Path, revision: str) -> None:
    (project / "src/beadloom/__init__.py").write_bytes(b'__version__ = "9.0.0"\nraise SystemExit')
    revision = commit_project(project)
    _pack(project)
    _inspect(project, revision, error="__version__")


@pytest.mark.parametrize(
    "statement",
    [
        '__version__: str = "9.0.0"',
        '__version__ += "rc1"',
        '(__version__,) = ("9.0.0",)',
        'if True: __version__ = "9.0.0"',
        "del __version__",
        "raise SystemExit(0)",
    ],
)
def test_version_module_rejects_additional_statements(
    project: Path, revision: str, statement: str
) -> None:
    source = project / "src/beadloom/__init__.py"
    source.write_bytes(source.read_bytes() + statement.encode() + b"\n")
    revision = commit_project(project)
    _pack(project)
    _inspect(project, revision, error="__version__")


def test_version_module_rejects_chained_assignments(project: Path, revision: str) -> None:
    source = project / "src/beadloom/__init__.py"
    source.write_bytes(b"other = " + source.read_bytes())
    revision = commit_project(project)
    _pack(project)
    _inspect(project, revision, error="__version__")


def test_version_module_respects_the_interpreter_source_encoding(
    project: Path, revision: str
) -> None:
    source = project / "src/beadloom/__init__.py"
    source.write_bytes(
        b'# coding: unicode_escape\n__version__ = "10.0.0" # \\n__version__ = "9.0.0"\n'
    )
    revision = commit_project(project)
    _pack(project)
    _inspect(project, revision, error="__version__")


@pytest.mark.parametrize("layer", ["checkout", "sdist", "wheel"])
@pytest.mark.parametrize("committed", [0o755, 0o644])
@pytest.mark.parametrize("changed", [0o644, 0o645, 0o654, 0o744, 0o755])
def test_git_executable_requires_owner_and_no_new_execution(
    project: Path, revision: str, layer: str, committed: int, changed: int
) -> None:
    path = project / "src/beadloom/py.typed"
    if committed == 0o755:
        path.chmod(committed)
        revision = commit_project(project)
    assert git(project, "ls-tree", revision, "src/beadloom/py.typed").startswith(
        f"100{committed:o} "
    )
    if layer == "checkout":
        path.chmod(changed)
    _pack(
        project,
        mode=changed if layer == "wheel" else committed,
        source_mode=changed if layer == "sdist" else committed,
    )
    valid = changed in (0o744, 0o755) if committed == 0o755 else changed == 0o644
    _inspect(project, revision, error="" if valid else "py.typed")


def test_owner_only_execution_matches_an_executable_git_entry(
    project: Path, revision: str
) -> None:
    (project / "src/beadloom/py.typed").chmod(0o700)
    revision = commit_project(project)
    _pack(project, mode=0o700, source_mode=0o700)
    _inspect(project, revision)


@pytest.mark.parametrize("defect", ["trailer", "crc", "size"])
def test_gzip_stream_must_finish_cleanly(project: Path, revision: str, defect: str) -> None:
    _pack(project)
    archive = project / "dist" / SDIST
    data = bytearray(archive.read_bytes())
    if defect == "trailer":
        del data[-8:]
    else:
        data[-8 if defect == "crc" else -4] ^= 1
    archive.write_bytes(data)
    _inspect(project, revision, error="Distribution check failed")


@pytest.mark.parametrize("defect", ["trailer", "crc"])
def test_wheel_stream_must_finish_cleanly(project: Path, revision: str, defect: str) -> None:
    _pack(project)
    archive = project / "dist" / WHEEL
    data = bytearray(archive.read_bytes())
    if defect == "trailer":
        del data[-8:]
    else:
        # A stored member outside the package payload still has a CRC to validate.
        with zipfile.ZipFile(archive) as wheel:
            info = wheel.getinfo(f"{NAME}.dist-info/RECORD")
            data[data.index(b"fixture", info.header_offset)] ^= 1
    archive.write_bytes(data)
    _inspect(project, revision, error="Distribution check failed")


@pytest.mark.parametrize("mode", [0o010644, 0o120777, 0o104644, 0o100755])
def test_rejects_special_file_modes(project: Path, revision: str, mode: int) -> None:
    _pack(project, mode=mode)
    _inspect(project, revision, error="wheel")


def test_source_executable_bit_must_match_the_commit(project: Path, revision: str) -> None:
    kit = project / "migration/switch.py"
    kit.chmod(0o755)
    revision = commit_project(project)
    _pack(project)
    _inspect(project, revision, error="sdist")


def test_checkout_executable_bit_must_match_the_commit(project: Path, revision: str) -> None:
    (project / "migration/switch.py").chmod(0o755)
    _pack(project)
    _inspect(project, revision, error="migration/switch.py")


def test_rejects_links_to_other_inputs(project: Path, revision: str) -> None:
    _pack(project)
    parent = (project / "migration").rename(project / "moved")
    (project / "migration").symlink_to(parent, target_is_directory=True)
    _inspect(project, revision, error="migration")


def test_rejects_a_commit_with_a_link_even_if_replaced_locally(
    project: Path, revision: str
) -> None:
    link = project / "migration/switch.py"
    link.unlink()
    link.symlink_to("storage.py")
    revision = commit_project(project)
    link.unlink()
    link.write_bytes(b"storage.py")
    _pack(project)
    _check(project)
    _inspect(project, revision, error="migration/switch.py")


@pytest.fixture()
def accepted(project: Path) -> list[str]:
    """Freeze the reference values before changing either synthetic archive."""
    _pack(project)
    dist = project / "dist"
    return [
        "--release",
        RELEASE,
        "--accepted-commit",
        "a" * 40,
        "--current-commit",
        "a" * 40,
        "--wheel-sha256",
        hashlib.sha256((dist / WHEEL).read_bytes()).hexdigest(),
        "--sdist-sha256",
        hashlib.sha256((dist / SDIST).read_bytes()).hexdigest(),
    ]


def _run_verifier(cwd: Path, *arguments: str) -> subprocess.CompletedProcess[str]:
    script = REPO_ROOT / "tests/release/verify_artifact_hashes.py"
    return subprocess.run(  # noqa: S603 - fixed script with synthetic inputs
        [sys.executable, "-I", "-S", str(script), *arguments],
        cwd=cwd,
        capture_output=True,
        encoding="utf-8",
        timeout=15,
    )


def _verify(stage: Path, arguments: list[str], error: str | None = None) -> None:
    result = _run_verifier(stage.parent, str(stage), *arguments)
    if error is None:
        assert result.returncode == 0, result.stderr
        assert "match" in result.stdout
    else:
        assert result.returncode in (1, 2), result.stderr
        assert error in result.stderr
        assert not result.stdout
        assert "Traceback" not in result.stderr


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_hash_verifier_allows_standalone_help(tmp_path: Path, flag: str) -> None:
    result = _run_verifier(tmp_path, flag)
    assert result.returncode == 0, result.stderr
    assert "--wheel-sha256" in result.stdout
    assert "--sdist-sha256" in result.stdout


@pytest.mark.parametrize("flag", ["--help", "-h"])
@pytest.mark.parametrize("position", ["first", "after_path", "value", "last"])
def test_hash_verifier_never_accepts_help_during_verification(
    project: Path, accepted: list[str], flag: str, position: str
) -> None:
    arguments = [str(project / "dist"), *accepted]
    if position == "value":
        arguments[arguments.index("--wheel-sha256") + 1] = flag
    else:
        index = {"first": 0, "after_path": 1, "last": len(arguments)}[position]
        arguments.insert(index, flag)
    result = _run_verifier(project, *arguments)
    assert result.returncode == 2, result.stdout
    assert not result.stdout
    assert "Traceback" not in result.stderr


def test_hash_verifier_rejects_clustered_help(tmp_path: Path) -> None:
    assert _run_verifier(tmp_path, "-hh").returncode == 2


def test_hashes_match_outside_the_checkout(project: Path, accepted: list[str]) -> None:
    detached = project / "downloads" / "staging"
    detached.parent.mkdir()
    (project / "dist").rename(detached)
    _verify(detached, accepted)


@pytest.mark.parametrize("filename", [WHEEL, SDIST])
def test_hashes_detect_repacking_with_identical_members(
    project: Path, accepted: list[str], filename: str
) -> None:
    archive = project / "dist" / filename
    if filename == WHEEL:
        with zipfile.ZipFile(archive, "a") as wheel:
            wheel.comment = b"repacked"
    else:
        data = bytearray(archive.read_bytes())
        data[4] ^= 1  # gzip MTIME, outside the compressed tar stream
        archive.write_bytes(data)
    _check(project)
    _verify(project / "dist", accepted, f"SHA-256 mismatch for {filename}")


@pytest.mark.parametrize(
    ("option", "value", "error"),
    [
        ("--current-commit", "a" * 39 + "b", "commit mismatch"),
        ("--accepted-commit", "a" * 8, "--accepted-commit"),
        ("--current-commit", "g" * 40, "--current-commit"),
        ("--wheel-sha256", "0" * 63, "--wheel-sha256"),
        ("--sdist-sha256", "x" * 64, "--sdist-sha256"),
        ("--release", "10.0.0rc1", "--release"),
        ("--release", "10.0.1", "Expected exactly"),
    ],
)
def test_hashes_require_the_exact_release_and_revisions(
    project: Path, accepted: list[str], option: str, value: str, error: str
) -> None:
    accepted[accepted.index(option) + 1] = value
    _verify(project / "dist", accepted, error)


def test_hashes_require_explicit_unambiguous_inputs(project: Path, accepted: list[str]) -> None:
    _verify(project / "dist", accepted[2:], "--release")
    _verify(project / "dist", [*accepted, "--accepted-commit", "b" * 40], "--accepted-commit")


def test_hashes_reject_matching_null_git_ids(project: Path, accepted: list[str]) -> None:
    for option in ("--accepted-commit", "--current-commit"):
        accepted[accepted.index(option) + 1] = "0" * 40
    _verify(project / "dist", accepted, "--accepted-commit")


def test_hashes_require_an_absolute_staging_directory(project: Path, accepted: list[str]) -> None:
    stage = project / "dist"
    _verify(stage.relative_to(project), accepted, "absolute")
    link = project / "link"
    link.symlink_to(stage, target_is_directory=True)
    _verify(link, accepted, "directory")


@pytest.mark.parametrize("change", ["missing", "extra", "symlink", "directory"])
def test_hashes_require_only_the_two_regular_files(
    project: Path, accepted: list[str], change: str
) -> None:
    stage = project / "dist"
    wheel = stage / WHEEL
    if change == "extra":
        (stage / ".gitignore").touch()
    else:
        original = wheel.rename(project / WHEEL)
        if change == "symlink":
            wheel.symlink_to(original)
        elif change == "directory":
            wheel.mkdir()
    _verify(stage, accepted, "Expected exactly")


def test_release_checks_both_archives_before_upload_and_installs_each() -> None:
    workflow = REPO_ROOT / ".github/workflows/pypi-publish.yml"
    jobs = yaml.safe_load(workflow.read_text(encoding="utf-8"))["jobs"]
    steps = jobs["build"]["steps"]
    build = next(i for i, step in enumerate(steps) if "uv build" in step.get("run", ""))
    assert "git archive HEAD" in steps[build]["run"]
    check = next(
        i for i, step in enumerate(steps) if "check_distributions.py" in step.get("run", "")
    )
    upload = next(i for i, step in enumerate(steps) if "upload-artifact" in step.get("uses", ""))
    assert build < check < upload
    install = jobs["test-install"]
    assert install["needs"] == "build"
    assert set(install["strategy"]["matrix"]["artifact"]) == {"*.whl", "*.tar.gz"}
    assert set(jobs["publish-testpypi"]["needs"]) == {"build", "test-install"}
    assert jobs["verify-testpypi"]["needs"] == "publish-testpypi"
    assert set(jobs["publish-pypi"]["needs"]) == {"build", "verify-testpypi"}
    assert jobs["verify-pypi"]["needs"] == "publish-pypi"
    assert "verify_artifact_hashes.py" in steps[check]["run"]
    assert '--current-commit "$(git rev-parse HEAD)"' in steps[check]["run"]
    assert '--release "$version" --commit "$ACCEPTED_COMMIT"' in steps[check]["run"]
    assert "required_reviewers" in next(
        step["run"] for step in steps if "environments/" in step.get("run", "")
    )
    for registry in ("testpypi", "pypi"):
        verify = jobs["verify-" + registry]
        assert verify["permissions"] == {"contents": "read"}
        code = verify["steps"][-1]["run"]
        verifier = "tests/support/verify_registry.py"
        assert (REPO_ROOT / verifier).is_file()
        assert f"python3 -IS {verifier} {registry} " in code
        assert code.index("verify_registry.py") < code.index("uv pip install")
        assert "checked/*.whl checked/*.tar.gz" in code
    for target in ("test-install", "publish-testpypi", "publish-pypi"):
        download = jobs[target]["steps"][0]
        assert "download-artifact" in download["uses"]
        assert download["with"]["artifact-ids"] == "${{ needs.build.outputs.artifact }}"


@pytest.mark.parametrize("target", ["publish-testpypi", "publish-pypi"])
def test_a_release_requires_the_approved_bytes_and_refuses_existing_names(target: str) -> None:
    jobs = yaml.safe_load(
        (REPO_ROOT / ".github/workflows/pypi-publish.yml").read_text(encoding="utf-8")
    )["jobs"]
    job = jobs[target]
    (publish,) = [s for s in job["steps"] if "gh-action-pypi-publish" in s.get("uses", "")]
    assert "skip-existing" not in publish.get("with", {})
    assert "github.event.release.prerelease == false" in job["if"]
    assert "github.event.release.draft == false" in job["if"]
    assert job["environment"] == target.removeprefix("publish-")
    assert job["permissions"] == {"id-token": "write"}
    assert job["steps"][-1] == publish
    assert any("sha256sum" in s.get("run", "") for s in job["steps"][:-1])


@pytest.mark.parametrize("registry", ["pypi", "testpypi"])
@pytest.mark.parametrize(
    "case", ["match", "version", "name", "extra", "host", "yanked", "hash", "bytes"]
)
def test_verify_the_registry_download_before_installing(
    tmp_path: Path, registry: str, case: str
) -> None:
    from tests.support.verify_registry import download

    site = "pypi.org" if registry == "pypi" else "test.pypi.org"
    bucket = "files.pythonhosted.org" if registry == "pypi" else "test-files.pythonhosted.org"
    payloads = {WHEEL: b"accepted wheel", SDIST: b"accepted source"}
    hashes = {k: hashlib.sha256(v).hexdigest() for k, v in payloads.items()}
    urls = [
        dict(filename=k, url=f"https://{bucket}/packages/{k}", yanked=False, digests={"sha256": h})
        for k, h in hashes.items()
    ]
    info = {"version": RELEASE, "name": "beadloom"}
    if case == "version":
        info["version"] = "10.0.1"
    if case == "name":
        info["name"] = "other"
    if case == "extra":
        urls.append(urls[0])
    if case == "host":
        urls[1]["url"] = f"https://other.invalid/packages/{SDIST}"
    if case == "yanked":
        urls[1]["yanked"] = True
    if case == "hash":
        urls[1]["digests"] = {"sha256": "0" * 64}
    if case == "bytes":
        payloads[SDIST] = b"different sdist with the same name"

    def get(host: str, path: str) -> bytes:
        if host == site:
            assert path == f"/pypi/beadloom/{RELEASE}/json"
            return json.dumps({"info": info, "urls": urls}).encode()
        assert host == bucket
        return payloads[path.removeprefix("/packages/")]

    out = tmp_path / "read-back"
    if case == "match":
        download(registry, RELEASE, hashes[WHEEL], hashes[SDIST], out, get=get)
        assert {file.name: file.read_bytes() for file in out.iterdir()} == payloads
    else:
        with pytest.raises(ValueError):
            download(registry, RELEASE, hashes[WHEEL], hashes[SDIST], out, get=get)
        assert not out.exists()


@pytest.mark.parametrize("target", ["publish-testpypi", "publish-pypi"])
def test_last_step_before_publication_refuses_changed_bytes_and_wrong_release(
    tmp_path: Path, target: str
) -> None:
    import shutil

    bash = shutil.which("bash")
    if not bash or not shutil.which("sha256sum"):
        pytest.skip("This job uses the Ubuntu runner's bash and sha256sum")
    jobs = yaml.safe_load(
        (REPO_ROOT / ".github/workflows/pypi-publish.yml").read_text(encoding="utf-8")
    )["jobs"]
    check = jobs[target]["steps"][-2]["run"]
    stage = tmp_path / "dist"
    stage.mkdir()
    (stage / WHEEL).write_bytes(b"wheel")
    (stage / SDIST).write_bytes(b"sdist")
    env = {
        "PATH": os.environ["PATH"],
        "GITHUB_SHA": "a" * 40,
        "GITHUB_REF_NAME": "v" + RELEASE,
        "ACCEPTED_COMMIT": "a" * 40,
        "WHEEL_SHA256": hashlib.sha256(b"wheel").hexdigest(),
        "SDIST_SHA256": hashlib.sha256(b"sdist").hexdigest(),
    }

    def run(**overrides: str) -> int:
        return subprocess.run(  # noqa: S603 - fixed local hash step with synthetic inputs
            [bash, "-c", check],
            cwd=tmp_path,
            env=env | overrides,
            capture_output=True,
            check=False,
            timeout=10,
        ).returncode

    assert run() == 0
    assert run(GITHUB_SHA="b" * 40) != 0
    assert run(GITHUB_REF_NAME="v10.0.0rc1") != 0
    assert run(WHEEL_SHA256="") != 0
    assert run(SDIST_SHA256="0" * 64) != 0
    other = stage / ".extra"
    other.write_bytes(b"not approved")
    assert run() != 0
    other.unlink()
    for name in (SDIST, WHEEL):
        file = stage / name
        before = file.read_bytes()
        file.write_bytes(b"other")
        assert run() != 0
        file.write_bytes(before)


@pytest.mark.parametrize("fault", ["absent", "one", "extra", "wrong_hash", "duplicate"])
def test_only_a_temporarily_incomplete_inventory_permits_a_read_retry(
    tmp_path: Path, fault: str
) -> None:
    from tests.support.verify_registry import download

    digest = hashlib.sha256(b"bytes").hexdigest()
    wheel = dict(
        filename=WHEEL,
        url=f"https://test-files.pythonhosted.org/packages/{WHEEL}",
        digests={"sha256": "0" * 64 if fault == "wrong_hash" else digest},
        yanked=False,
    )
    rows = {
        "absent": [],
        "one": [wheel],
        "extra": [dict(wheel, filename="other")],
        "wrong_hash": [wheel],
        "duplicate": [wheel, wheel],
    }[fault]

    def read_index(host: str, path: str) -> bytes:
        assert host == "test.pypi.org"
        return json.dumps(
            {"info": {"name": "beadloom", "version": RELEASE}, "urls": rows}
        ).encode()

    out = tmp_path / "read-back"
    with pytest.raises(FileNotFoundError if fault in {"absent", "one"} else ValueError):
        download("testpypi", RELEASE, digest, digest, out, get=read_index)
    assert not out.exists()
