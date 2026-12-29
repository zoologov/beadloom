"""Check the BDL-085 pair for 10.0.0 against a separately retained reference.

Run this reviewed script with the trusted installation's python -I -B. The
reference is the approved source tree, including its graph and RFC. The repo
supplies only data. Give the pinned --base and a full --head commit ID.
The caller must separately establish that ID as the integration candidate.
Exit 0 covers file scope alone. Unowned paths require independent review.
--preview examines the working files, including untracked non-ignored paths,
and exits 2 on a clean comparison. A blocked comparison exits 1.
"""

# beadloom:feature=ci-gate
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
from contextlib import closing
from dataclasses import asdict
from pathlib import Path
from typing import Any, NamedTuple, NoReturn

from beadloom.application import declared_scope as app
from beadloom.application.impact.boundary import GraphBoundary
from beadloom.doc_sync.axes_section import read_axes_section
from beadloom.doc_sync.scope_check import DeclaredScope, Ruling, check_commit_scope, declared_scope
from beadloom.graph.loader import load_graph
from beadloom.infrastructure.db import create_schema

BASE = "2f71bfa4f1698535730fe825291e951f68be3d03"
RFC = ".claude/development/docs/features/BDL-085/RFC.md"
GRAPH = ".beadloom/_graph"
RFC_SHA = "54f4c446e57abd476cb9ecf63810c09159c5b988904eaa1f7d04cc582bdd7dfb"
GRAPH_SHA = "31ecf5a15a3c0b494d7e2f36f3435de8db1a563c11904c7c061c002fce09331a"
OWNERSHIP_SHA = "b2ebafaab838db416f6b6b4730c60bff83950256453a8ac4cdfac1363b7ba236"
TARGETS_SHA = "19c93bd635c35d52c416474b7c61dca7bd2abc227a8c917adbde3319bd65ad15"


class Delta(NamedTuple):
    owner: str
    before: str
    after: str


PAIR = {
    "src/beadloom/__init__.py": Delta(
        "beadloom",
        "23fc53ae6e4054ec2a3a4770bd6183511b03d8c1a303f4f3ea6f5488d855c0cb",
        "07a5ed136c4fa9e8c3244572c5d2da7c912ced402a174420ad083a55d17c57bb",
    ),
    "src/beadloom/doc_sync/surface.py": Delta(
        "doc-sync",
        "6a869fac2a6eef9e3b0eb43ab689260135d0a36be6c307d8f9e3fc111ae5ef0b",
        "5e85a2cc7e5a4efdab7b45435da8ab4625f9f683419d7945ef0ad79474a1503f",
    ),
}


class File(NamedTuple):
    mode: str
    sha256: str


Tree = dict[str, File]


def _digest(data: object) -> str:
    return hashlib.sha256(json.dumps(data, separators=(",", ":")).encode()).hexdigest()


def _git(repo: Path, *args: str, data: bytes = b"") -> bytes:
    # No diff drivers, clean filters, checkout, editor, hooks or remote fetch.
    git = shutil.which("git")
    if git is None or Path(git).resolve().is_relative_to(repo):
        raise ValueError("Use a trusted Git installation outside the candidate")
    result = subprocess.run(  # noqa: S603 - fixed Git queries and validated object IDs
        [
            str(Path(git).resolve()),
            "--no-optional-locks",
            "--no-replace-objects",
            "-c",
            "core.fsmonitor=false",
            "-c",
            f"core.hooksPath={os.devnull}",
            *args,
        ],
        cwd=repo,
        env={
            "PATH": os.environ.get("PATH", os.defpath),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_ALLOW_PROTOCOL": "",
        },
        input=data,
        capture_output=True,
        timeout=60,
    )
    if result.returncode:
        raise ValueError(f"Local Git {args[0]} failed")
    return result.stdout


def _check_repo(repo: Path) -> None:
    dotgit = repo / ".git"
    if (
        dotgit.is_symlink()
        or not dotgit.exists()
        or (_git(repo, "rev-parse", "--show-toplevel") != os.fsencode(repo) + b"\n")
    ):
        raise ValueError("Expected the Git checkout root")
    grafts = _git(repo, "rev-parse", "--git-path", "info/grafts").removesuffix(b"\n")
    if _git(repo, "for-each-ref", "refs/replace/") or (repo / os.fsdecode(grafts)).exists():
        raise ValueError("Remove revision replacements or grafts from the verification copy")


def _check_path(name: str) -> None:
    if name.startswith("/") or any(part in {"", ".", ".."} for part in name.split("/")):
        raise ValueError(f"Expected a relative Git file path at {name!r}")
    key = name.casefold()
    if key == ".claude/settings.local.json":
        raise ValueError("Unexpected local settings in the delivery inventory")
    if key.startswith(".beadloom/") and key.endswith((".db", ".db-shm", ".db-wal", ".db-journal")):
        raise ValueError("Unexpected local database in the delivery inventory")


def _commit(repo: Path, revision: str) -> Tree:
    if not re.fullmatch("[0-9a-f]{40}", revision) or (
        _git(repo, "cat-file", "-t", revision) != b"commit\n"
    ):
        raise ValueError("Expected the full ID of a commit")
    entries: dict[str, tuple[str, bytes]] = {}
    listing = _git(repo, "ls-tree", "-rz", "--full-tree", revision)
    for record in listing.removesuffix(b"\0").split(b"\0"):
        header, name = record.split(b"\t", 1)
        mode, kind, oid = header.split()
        path = name.decode("utf-8")
        _check_path(path)
        if kind != b"blob" or mode not in (b"100644", b"100755") or path in entries:
            raise ValueError(f"Expected a unique regular Git file at {path}")
        entries[path] = mode.decode("ascii"), oid
    # Compare complete inventories. Even the old side of a rename is judged.
    query = b"".join(oid + b"\n" for _, oid in entries.values())
    stream = io.BytesIO(_git(repo, "cat-file", "--batch", data=query))
    files = {}
    for path, (mode_text, oid) in entries.items():
        found, kind, size = stream.readline().split()
        raw = stream.read(int(size))
        if (found, kind, size) != (oid, b"blob", str(len(raw)).encode()) or (
            stream.read(1) != b"\n"
        ):
            raise ValueError(f"Missing Git blob at {path}")
        files[path] = File(mode_text, hashlib.sha256(raw).hexdigest())
    if stream.read():
        raise ValueError("Unexpected Git batch data")
    return files


def _file(root: Path, name: str, *, read: bool = True) -> File:
    _check_path(name)
    path = root / name
    if path.resolve() != path:
        raise ValueError(f"Expected a regular file without symbolic links at {name}")
    mode = path.lstat().st_mode
    if not stat.S_ISREG(mode) or mode & 0o7000 or (mode & 0o011 and not mode & 0o100):
        raise ValueError(f"Expected a regular file with a Git mode at {name}")
    digest = hashlib.sha256(path.read_bytes()).hexdigest() if read else ""
    return File("100755" if mode & 0o100 else "100644", digest)


def _preview(repo: Path, base: Tree) -> Tree:
    if _git(repo, "ls-files", "--unmerged", "-z"):
        raise ValueError("Unmerged index")
    listing = _git(repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    names = {path.decode("utf-8") for path in listing.split(b"\0") if path}
    # An ignore rule cannot remove a new declaration from the reviewed graph.
    declarations = _declarations(repo)
    names.update(declarations)
    files = {}
    for path in sorted(names | base.keys() | PAIR.keys() | {RFC}):
        try:
            # New paths are additions by name. Only policy inputs need their bytes.
            read = path in base or path in PAIR or path == RFC or path in declarations
            files[path] = _file(repo, path, read=read)
        except (FileNotFoundError, NotADirectoryError):
            continue  # A missing baseline path is a deletion.
    return files


def _declarations(root: Path) -> set[str]:
    directory = root / GRAPH
    if directory.resolve() != directory:
        raise ValueError("Expected a regular graph directory without symbolic links")
    return {
        p.relative_to(root).as_posix()
        for p in directory.iterdir()
        if p.suffix.lower() in {".yml", ".yaml"}
    }


def _graph_digest(files: Tree) -> str:
    return _digest([(p, *files[p]) for p in sorted(files) if p.startswith(GRAPH + "/")])


def reference_files(reference: Path) -> Tree:
    """Authenticate all graph entries, including names and modes, before parsing."""
    files = {RFC: _file(reference, RFC)}
    for name in _declarations(reference):
        files[name] = _file(reference, name)
    if files[RFC] != File("100644", RFC_SHA) or _graph_digest(files) != GRAPH_SHA:
        raise ValueError("Unapproved reference RFC or graph")
    return files


def _scope(reference: Path, conn: sqlite3.Connection) -> tuple[GraphBoundary, DeclaredScope]:
    create_schema(conn)
    result = load_graph(reference / GRAPH, conn, project_root=reference)
    # The loader normalizes source paths against the reference filesystem.
    # Pin its actual ownership inputs as well as the raw graph declaration.
    nodes = conn.execute("SELECT ref_id, kind, source FROM nodes ORDER BY ref_id").fetchall()
    parents = conn.execute(
        "SELECT src_ref_id, dst_ref_id FROM edges WHERE kind='part_of' ORDER BY 1,2"
    ).fetchall()
    if result.errors or result.warnings or _digest([nodes, parents]) != OWNERSHIP_SHA:
        raise ValueError("Unapproved graph ownership")
    conn.row_factory = sqlite3.Row
    graph = GraphBoundary(conn)
    section = read_axes_section((reference / RFC).read_text(encoding="utf-8"))
    if section is None:
        raise ValueError("Missing Axes")
    scope = declared_scope(
        section,
        document=RFC,
        target_nodes=app._target_nodes(reference, graph, section),
        node_contexts=app._node_contexts(graph, section),
    )
    if (
        (scope.tables, scope.rows, scope.undecided) != (22, 722, 0)
        or scope.ruled_out.get("doc-sync") != Ruling(("co-writers",), 3, 3)
        or _digest(sorted(scope.targets)) != TARGETS_SHA
    ):
        raise ValueError("Unapproved Axes or targets")
    return graph, scope


def assess(reference: Path, base: Tree, candidate: Tree) -> dict[str, Any]:
    """Apply the addendum atomically without widening the original DeclaredScope."""
    trusted = reference_files(reference)
    paths = sorted(p for p in base.keys() | candidate.keys() if base.get(p) != candidate.get(p))
    with closing(sqlite3.connect(":memory:")) as conn:
        graph, scope = _scope(reference, conn)
        owners = {p: (o.node, o.domain) for p in paths for o in (graph.owner_of(p),)}
    if reference_files(reference) != trusted:
        raise ValueError("Reference changed during verification")
    raw = check_commit_scope(paths, scope, ownership=owners)
    errors = []
    if candidate.get(RFC) != trusted[RFC] or _graph_digest(candidate) != GRAPH_SHA:
        errors.append("Candidate RFC or graph differs from approved inputs")
    for path, delta in PAIR.items():
        if (
            base.get(path) != File("100644", delta.before)
            or candidate.get(path) != File("100644", delta.after)
            or owners.get(path) != (delta.owner, delta.owner)
            or path not in {f.path for f in raw.findings}
        ):
            errors.append(f"Missing or changed approved delta at {path}")
    verified = {} if errors else PAIR
    remaining = check_commit_scope(
        [p for p in paths if p not in verified], scope, ownership=owners
    )
    return {
        "blocked": bool(errors or remaining.findings),
        "errors": errors,
        "paths": paths,
        "judged": raw.judged,
        "unowned": [p for p in paths if owners[p][0] is None],
        "tables": scope.tables,
        "rows": scope.rows,
        "doc_sync_exclusions": scope.ruled_out["doc-sync"].rows,
        "raw_findings": [asdict(f) for f in raw.findings],
        "verified_deltas": [
            {"path": p, "mode": "100644", **d._asdict()} for p, d in verified.items()
        ],
        "remaining_findings": [asdict(f) for f in remaining.findings],
        "publication_authorized": False,
    }


def check(reference: Path, repo: Path, base: str, head: str | None) -> dict[str, Any]:
    if base != BASE:
        raise ValueError("Unexpected base commit")
    reference = reference.resolve(strict=True)
    repo = repo.resolve(strict=True)
    if (
        reference.is_relative_to(repo)
        or repo.is_relative_to(reference)
        or Path(__file__).resolve().is_relative_to(repo)
        or Path(app.__file__).resolve().is_relative_to(repo)
    ):
        raise ValueError("Use a separate trusted tool, installation and reference")
    _check_repo(repo)
    original = _commit(repo, base)
    if head is None:
        proposed = _preview(repo, original)
    else:
        proposed = _commit(repo, head)
        _git(repo, "merge-base", "--is-ancestor", base, head)
    report = assess(reference, original, proposed)
    if head is None and _preview(repo, original) != proposed:
        raise ValueError("Working tree changed during preview")
    status = "blocked" if report["blocked"] else "preview" if head is None else "scope_pass"
    return {"base": base, "head": head, "status": status, **report}


class _Parser(argparse.ArgumentParser):
    def error(self, message: str) -> NoReturn:
        # Keep exit 2 exclusively for an otherwise successful preview.
        raise ValueError(message)


def main() -> int:
    parser = _Parser(description=__doc__, allow_abbrev=False, add_help=False)
    parser.add_argument("--reference", type=Path, required=True, action="append")
    parser.add_argument("--repo", type=Path, required=True, action="append")
    parser.add_argument("--base", required=True, action="append")
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument("--head", action="append")
    selection.add_argument("--preview", action="store_true")
    try:
        args = parser.parse_args()
        if not sys.flags.isolated:
            raise ValueError("Use the trusted Python installation with -I")
        if any(
            len(values) != 1
            for values in (args.reference, args.repo, args.base, args.head or [None])
        ):
            raise ValueError("Supply each input once")
        report = check(
            args.reference[0], args.repo[0], args.base[0], None if args.preview else args.head[0]
        )
    except (OSError, ValueError, sqlite3.Error, subprocess.TimeoutExpired, RuntimeError) as exc:
        report = {
            "status": "blocked",
            "blocked": True,
            "error": str(exc),
            "publication_authorized": False,
        }
    sys.stdout.write(json.dumps(report, sort_keys=True) + "\n")
    return {"scope_pass": 0, "blocked": 1, "preview": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
