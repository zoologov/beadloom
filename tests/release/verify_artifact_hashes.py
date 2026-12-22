"""Compare a staged wheel and sdist with independently retained release values.

Use an isolated directory containing only the two archives. Supply the accepted
commit and hashes from the release record and the current commit from the build
or resolved release tag. The comparison reads no checkout or registry. It does
not authenticate these inputs, check archive contents or authorise an upload.
"""

# beadloom:feature=ci-gate
from __future__ import annotations

import argparse
import hashlib
import re
import stat
import sys
from pathlib import Path


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _check_pair(stage: Path, expected: dict[str, str]) -> None:
    if not stage.is_absolute() or stage.is_symlink() or not stage.is_dir():
        raise ValueError("Provide an absolute staging directory without a symlink.")
    files = list(stage.iterdir())
    if {path.name for path in files} != expected.keys() or any(
        not stat.S_ISREG(path.lstat().st_mode) for path in files
    ):
        raise ValueError(f"Expected exactly two regular files, {', '.join(expected)}.")
    for name, sha256 in expected.items():
        if _sha256(stage / name) != sha256:
            raise ValueError(f"SHA-256 mismatch for {name}")


def _arguments(parser: argparse.ArgumentParser) -> argparse.Namespace:
    parser.add_argument("stage", type=Path)
    component = r"(?:0|[1-9][0-9]*)"
    commit = r"(?!0{40})[0-9a-f]{40}"  # Git uses the null ID for an absent object.
    formats = {
        "--release": (rf"{component}\.{component}\.{component}", "final X.Y.Z version"),
        "--accepted-commit": (commit, "full accepted Git SHA"),
        "--current-commit": (commit, "full current Git SHA"),
        "--wheel-sha256": (r"[0-9a-f]{64}", "expected wheel SHA-256"),
        "--sdist-sha256": (r"[0-9a-f]{64}", "expected sdist SHA-256"),
    }
    for option, (_, description) in formats.items():
        parser.add_argument(option, required=True, action="append", help=description)
    args = parser.parse_args()
    for option, (pattern, description) in formats.items():
        key = option.removeprefix("--").replace("-", "_")
        values = getattr(args, key)
        if len(values) != 1 or not re.fullmatch(pattern, values[0]):
            parser.error(f"Provide {option} exactly once ({description}).")
        setattr(args, key, values[0])
    return args


def main() -> None:
    # argparse's help action exits successfully before checking any other inputs.
    help_only = sys.argv[1:] in (["--help"], ["-h"])
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False, add_help=help_only)
    args = _arguments(parser)
    if args.accepted_commit != args.current_commit:
        parser.exit(1, "Release commit mismatch.\n")
    name = f"beadloom-{args.release}"
    expected = {
        f"{name}-py3-none-any.whl": args.wheel_sha256,
        f"{name}.tar.gz": args.sdist_sha256,
    }
    try:
        _check_pair(args.stage, expected)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Artifact check failed. {exc}\n")
    sys.stdout.write(f"{name} archive hashes and supplied commits match.\n")


if __name__ == "__main__":
    main()
