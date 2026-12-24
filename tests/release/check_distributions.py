"""Check the wheel and source archive against a reviewed checkout before upload.

Run with `python3 tests/release/check_distributions.py dist` from the checkout
or pass its path with --project. Add both --commit and --release to check
the public inputs against the local Git commit and report digests as JSON.
Inspect archive members without unpacking or importing them.
"""

# beadloom:feature=ci-gate
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
import lzma
import os
import re
import stat
import subprocess
import sys
import tarfile
import zipfile
import zlib
from email.parser import BytesHeaderParser
from pathlib import Path

# Independent of Hatch's selection. A new kind of package data needs review.
PACKAGE_FILES = (
    "**/*.py",
    "py.typed",
    "application/work/*.schema.json",
    "ai_agents/ai_techwriter/recipe.yaml",
    "ai_agents/ai_techwriter/provision-runner.sh",
    "onboarding/templates/**/*.md.txt",
    "onboarding/templates/ai_techwriter/*.yml",
    "tui/styles/*.tcss",
    "site_favicon/*.png",
    "site_favicon/*.svg",
    "site_scaffold/package.json",
    "site_scaffold/package-lock.json",
    "site_scaffold/**/*.js",
    "site_scaffold/**/*.mjs",
    "site_scaffold/**/*.vue",
    "site_scaffold/**/*.css",
    "site_scaffold/public/**/*.svg",
)
WHEEL_METADATA = ("METADATA", "WHEEL", "entry_points.txt", "licenses/LICENSE", "RECORD")
BUILD_FILES = ("README.md", "LICENSE", "pyproject.toml")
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


def _package_files(project: Path) -> dict[str, Path]:
    package = project / "src/beadloom"
    files = {}
    for pattern in PACKAGE_FILES:
        for path in package.glob(pattern):
            relative = path.relative_to(package)
            if any(part.startswith(".") and part != ".vitepress" for part in relative.parts):
                continue
            files[f"beadloom/{relative.as_posix()}"] = path
    if "beadloom/__init__.py" not in files:
        raise ValueError("Missing Beadloom package in release checkout")
    return files


def _check_names(label: str, names: list[str], expected: set[str]) -> None:
    actual = set(names)
    if len(actual) != len(names):
        raise ValueError(f"{label} contains duplicate members")
    if actual != expected:
        extra, missing = sorted(actual - expected), sorted(expected - actual)
        raise ValueError(
            f"{label} has {len(extra)} unexpected and {len(missing)} missing files. "
            f"Examples of unexpected files {extra[:3]!r}, missing files {missing[:3]!r}"
        )


def _read_inputs(project: Path, package: dict[str, Path]) -> dict[str, bytes]:
    sources = {f"src/{path}": file for path, file in package.items()}
    for path in (*BUILD_FILES, *OFFLINE_KIT):
        sources[path] = project / path
    inputs = {}
    for path, file in sources.items():
        if file.resolve() != file or not file.is_file():
            raise ValueError(f"Expected a regular release input at {path}")
        inputs[path] = file.read_bytes()
    return inputs


def _git(project: Path, *args: str, data: bytes = b"") -> bytes:
    # Ignore inherited repository overrides and replacement objects. A partial
    # clone must fail locally when an object is missing.
    result = subprocess.run(  # noqa: S603 - fixed Git queries and full object IDs
        ["git", "--no-replace-objects", *args],  # noqa: S607 - operator's Git
        cwd=project,
        input=data,
        capture_output=True,
        timeout=30,
        env={
            "PATH": os.environ.get("PATH", os.defpath),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ALLOW_PROTOCOL": "",
            "GIT_NO_LAZY_FETCH": "1",
        },
    )
    if result.returncode:
        raise ValueError(f"Cannot read local Git objects with {args[0]}")
    return result.stdout


def _execution_matches(mode: int, executable: bool) -> bool:
    # Git tracks owner execution. No entry may gain execution when Git denies it.
    if executable:
        return bool(mode & stat.S_IXUSR)
    return not mode & (stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _check_commit(project: Path, commit: str, inputs: dict[str, bytes]) -> set[str]:
    """Compare the complete export selection with local blobs, ignoring index and filters."""
    root = _git(project, "rev-parse", "--show-toplevel").removesuffix(b"\n")
    if root != os.fsencode(project):
        raise ValueError("Expected the Git checkout root")
    if _git(project, "rev-parse", "--verify", "HEAD^{commit}") != commit.encode() + b"\n":
        raise ValueError("Release commit differs from Git HEAD")
    entries = _git(
        project, "ls-tree", "-rz", commit, "--", *BUILD_FILES, "src/beadloom", "migration"
    )
    blobs = []
    executable = set()
    for entry in entries.removesuffix(b"\0").split(b"\0"):
        header, name = entry.split(b"\t", 1)
        mode, kind, oid = header.split()
        path = name.decode("utf-8")
        if kind != b"blob" or mode not in (b"100644", b"100755"):
            raise ValueError(f"Unsupported Git entry at {path}")
        if mode == b"100755":
            executable.add(path)
        blobs.append((path, oid))
    _check_names("Git", [path for path, _ in blobs], set(inputs))
    query = b"".join(oid + b"\n" for _, oid in blobs)
    stream = io.BytesIO(_git(project, "cat-file", "--batch", data=query))
    for path, oid in blobs:
        disk_mode = (project / path).stat().st_mode
        if disk_mode & 0o7000 or not _execution_matches(disk_mode, path in executable):
            raise ValueError(f"Git mode mismatch for {path}")
        data = inputs[path]
        header = oid + b" blob " + str(len(data)).encode() + b"\n"
        if stream.readline() != header or stream.read(len(data) + 1) != data + b"\n":
            raise ValueError(f"Git input mismatch for {path}")
    return executable


def _check_version(source: bytes, release: str) -> None:
    # Check the complete, deliberately small version module without importing it.
    module = ast.parse(source)  # Honour the same source encoding as Python's importer.
    statements = (
        module.body[1:] if ast.get_docstring(module, clean=False) is not None else module.body
    )
    match statements:
        case [
            ast.Assign(targets=[ast.Name(id="__version__")], value=ast.Constant(value=value))
        ] if value == release:
            return
    raise ValueError("Expected a single literal __version__ assignment matching the release")


def _check_metadata(data: bytes, release: str) -> None:
    headers = BytesHeaderParser().parsebytes(data)
    if (
        headers.defects
        or headers.get_all("Name") != ["beadloom"]
        or headers.get_all("Version") != [release]
    ):
        raise ValueError("Package metadata differs from the release")


def _manifest(inputs: dict[str, bytes]) -> dict[str, int | str]:
    digest = hashlib.sha256()
    for name in sorted(inputs):
        digest.update(name.encode("utf-8") + b"\0")
        digest.update(hashlib.sha256(inputs[name]).digest())
    return {"files": len(inputs), "sha256": digest.hexdigest()}


def _pair(dist: Path, release: str | None) -> tuple[Path, Path]:
    if dist.is_symlink() or not dist.is_dir():
        raise ValueError("Expected a distribution directory without a symlink")
    sources = list(dist.glob("beadloom-*.tar.gz"))
    if len(sources) != 1:
        raise ValueError("Expected one Beadloom source archive")
    sdist = sources[0]
    name = sdist.name.removesuffix(".tar.gz")
    if release is not None and name != f"beadloom-{release}":
        raise ValueError("Expected the requested release filenames")
    wheel = dist / f"{name}-py3-none-any.whl"
    # uv creates a .gitignore in its output directory.
    files = set(dist.iterdir())
    if files - {dist / ".gitignore"} != {sdist, wheel} or any(
        not stat.S_ISREG(p.lstat().st_mode) for p in files
    ):
        raise ValueError("Expected only one matching Beadloom sdist and wheel")
    return sdist, wheel


def _check_modes(
    archive: tarfile.TarFile, binary: zipfile.ZipFile, executable: set[str] | None
) -> None:
    for entry in archive.getmembers():
        if entry.type not in (tarfile.REGTYPE, tarfile.AREGTYPE) or entry.mode & 0o7000:
            raise ValueError("Unsupported member in sdist")
        path = entry.name.partition("/")[2]
        if executable is not None and not _execution_matches(entry.mode, path in executable):
            raise ValueError(f"Unexpected executable permission in sdist for {path}")
    for info in binary.infolist():
        mode = info.external_attr >> 16
        if (
            stat.S_IFMT(mode) not in (0, stat.S_IFREG)
            or mode & 0o7000
            or info.is_dir()
            or info.external_attr & 0x10  # DOS directory flag
            or info.orig_filename != info.filename  # ZIP reader truncated a name
        ):
            raise ValueError("Unsupported member in wheel")
        if executable is not None and not _execution_matches(
            mode, f"src/{info.filename}" in executable
        ):
            raise ValueError(f"Unexpected executable permission in wheel for {info.filename}")


def check_distributions(
    project: Path, dist: Path, *, commit: str | None = None, release: str | None = None
) -> dict[str, object] | None:
    """Require one matched pair containing the checkout's exact public files."""
    if (commit is None) != (release is None):
        raise ValueError("Supply both commit and release")
    if project.is_symlink():
        raise ValueError("Expected a checkout root without a symlink")
    project = project.resolve()
    sdist, wheel = _pair(dist, release)
    name = sdist.name.removesuffix(".tar.gz")
    package = _package_files(project)
    source = _read_inputs(project, package)
    executable = None
    if commit is not None and release is not None:
        executable = _check_commit(project, commit, source)
        _check_version(source["src/beadloom/__init__.py"], release)

    # Hash the very same bytes inspected below, even if a pathname is reused.
    tar_bytes, wheel_bytes = sdist.read_bytes(), wheel.read_bytes()
    with (
        tarfile.open(fileobj=io.BytesIO(tar_bytes), mode="r:gz") as archive,
        zipfile.ZipFile(io.BytesIO(wheel_bytes)) as binary,
    ):
        _check_modes(archive, binary, executable)
        _check_names(
            "sdist", archive.getnames(), {f"{name}/{path}" for path in [*source, "PKG-INFO"]}
        )
        # Tar iteration ends at a zero block. Read through gzip EOF to validate
        # its trailer, including CRC and uncompressed size.
        while archive.fileobj.read(1024 * 1024):
            pass
        metadata = {f"{name}.dist-info/{path}" for path in WHEEL_METADATA}
        _check_names("wheel", binary.namelist(), set(package) | metadata)
        for path, data in source.items():
            member = archive.extractfile(f"{name}/{path}")
            if member is None or member.read() != data:
                raise ValueError(f"Source mismatch for {path}")
        for path in package:
            if binary.read(path) != source[f"src/{path}"]:
                raise ValueError(f"Wheel mismatch for {path}")
        # Reading every member also checks the CRC of the generated wheel files.
        generated = {p: binary.read(f"{name}.dist-info/{p}") for p in WHEEL_METADATA}
        if generated["licenses/LICENSE"] != source["LICENSE"]:
            raise ValueError("Wheel license differs from the release checkout")
        if release is None:
            return None
        info_file = archive.extractfile(f"{name}/PKG-INFO")
        if info_file is None:
            raise ValueError("Missing source metadata")
        _check_metadata(info_file.read(), release)
        _check_metadata(generated["METADATA"], release)
    return {
        "commit": commit,
        "release": release,
        "inputs": _manifest(source),
        "kit": _manifest({p: source[p] for p in OFFLINE_KIT}),
        "archives": {
            sdist.name: hashlib.sha256(tar_bytes).hexdigest(),
            wheel.name: hashlib.sha256(wheel_bytes).hexdigest(),
        },
    }


if __name__ == "__main__":
    help_only = sys.argv[1:] in (["--help"], ["-h"])
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False, add_help=help_only)
    parser.add_argument("dist", type=Path)
    parser.add_argument("--project", type=Path, action="append", help="Reviewed checkout root")
    parser.add_argument("--commit", action="append", help="Full release Git commit ID")
    parser.add_argument("--release", action="append", help="Final X.Y.Z release")
    args = parser.parse_args()
    for option in ("project", "commit", "release"):
        values = getattr(args, option)
        if values and len(values) != 1:
            parser.error(f"Specify --{option} only once")
        setattr(args, option, values[0] if values else None)
    if args.commit is not None or args.release is not None:
        component = r"(?:0|[1-9][0-9]*)"
        if not re.fullmatch(r"(?!0{40})[0-9a-f]{40}", args.commit or ""):
            parser.error("Provide --commit with a full Git commit ID")
        if not re.fullmatch(rf"{component}\.{component}\.{component}", args.release or ""):
            parser.error("Provide --release with a final X.Y.Z version")
    try:
        record = check_distributions(
            args.project or Path.cwd(), args.dist, commit=args.commit, release=args.release
        )
    except (
        ValueError,
        OSError,
        tarfile.TarError,
        zipfile.BadZipFile,
        SyntaxError,
        RuntimeError,
        lzma.LZMAError,
        zlib.error,
        EOFError,
        subprocess.TimeoutExpired,
    ) as exc:
        parser.exit(1, f"Distribution check failed. {exc}\n")
    if record is not None:
        sys.stdout.write(json.dumps(record, sort_keys=True) + "\n")
