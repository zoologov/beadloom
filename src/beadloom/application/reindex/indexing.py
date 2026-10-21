# beadloom:domain=application
# beadloom:feature=reindex
"""Reindex content indexing: scan docs and source files into the DB tables.

This module owns turning files on disk into ``docs``/``chunks`` and
``code_symbols`` rows: resolving the docs directory, building the doc-path ->
ref_id map from the YAML graph, and extracting symbols (bulk for full reindex,
single-file for the incremental path). It also creates the ``touches_code``
self-edges for annotated symbols.
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from beadloom.application.reindex.models import _CODE_EXTENSIONS
from beadloom.context_oracle.code_indexer import extract_symbols
from beadloom.doc_sync.doc_indexer import DocIndexResult
from beadloom.infrastructure.scan_paths import resolve_scan_paths

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path


def _resolve_docs_dir(project_root: Path) -> Path:
    """The docs directory as an absolute path, from the one reader of the key.

    ``docs_dir`` was read in three places — here, in the reference-document scan
    and as a hardcoded ``docs`` inside ``check_sync`` — so a project keeping its
    documentation elsewhere had one reader looking where the others had not
    (`beadloom-mr2l.75`). The key now has a single reader.
    """
    from beadloom.infrastructure.doc_roots import resolve_docs_dir

    return project_root / resolve_docs_dir(project_root)


def read_declared_docs(
    graph_dir: Path,
    project_root: Path,
    docs_dir: Path,
) -> list[tuple[str, str, str]]:
    """Every doc a graph node DECLARES, in declaration order.

    Returns ``(declared_path, doc_path, ref_id)`` triples where *doc_path* is
    the docs-dir-relative form used as the key of the ``docs`` table, and
    *declared_path* is the same doc RESOLVED to a project-relative path, so a
    later existence check needs neither the YAML nor the configured docs
    directory. Both spellings a node may use — ``docs/domains/x/README.md`` and
    ``domains/x/README.md`` — resolve to the same file.

    Declaration is a fact of the committed graph, independent of what is on
    disk: a declared doc that was deleted still appears here, which is what lets
    the gate notice it went missing instead of simply having less to check
    (BDL-UX #174).

    Read through :func:`~beadloom.onboarding.graph_files.each_graph_file`, which
    is where the skip policy is stated. BDL-069 measured what this body reads
    for and the answer is nodes, so it belongs to that policy's population — and
    it was the frame BDL-UX #220 measured `init` tracebacking in, twice: a
    hand-edited file that does not parse raised `yaml.parser.ParserError` here,
    and one holding a top-level list raised `AttributeError` on `data.get`,
    which no `except yaml.YAMLError` catches.
    """
    from beadloom.onboarding.graph_files import each_graph_file

    declared: list[tuple[str, str, str]] = []
    for _yml_path, data in each_graph_file(graph_dir):
        for node in data.get("nodes") or []:
            ref_id = node.get("ref_id", "")
            for doc_path_str in node.get("docs") or []:
                # Normalize: if path starts with docs dir prefix, strip to make it relative.
                abs_path = project_root / doc_path_str
                if abs_path.is_relative_to(docs_dir):
                    rel = abs_path.relative_to(docs_dir).as_posix()
                else:
                    rel = doc_path_str
                declared.append(
                    (
                        _project_relative_doc(docs_dir, project_root, rel),
                        rel,
                        str(ref_id),
                    )
                )
    return declared


def _project_relative_doc(docs_dir: Path, project_root: Path, rel: str) -> str:
    """The docs-relative *rel* as a path under *project_root*.

    A docs directory configured outside the project has no project-relative
    spelling; its absolute path is returned, which still resolves for the
    existence check that consumes this.
    """
    resolved = docs_dir / rel
    if resolved.is_relative_to(project_root):
        return resolved.relative_to(project_root).as_posix()
    return str(resolved)


def store_declared_docs(conn: sqlite3.Connection, declared: list[tuple[str, str, str]]) -> None:
    """Cache the declared documentation surface (see :func:`read_declared_docs`)."""
    conn.execute("DELETE FROM declared_docs")
    conn.executemany(
        "INSERT OR REPLACE INTO declared_docs (declared_path, doc_path, ref_id) VALUES (?, ?, ?)",
        declared,
    )
    conn.commit()


def _build_doc_ref_map(
    graph_dir: Path,
    project_root: Path,
    docs_dir: Path,
) -> tuple[dict[str, str], list[str]]:
    """Build a mapping of relative doc path → ref_id from YAML graph nodes.

    Scans YAML graph files for nodes with ``docs`` lists and maps each
    doc path to the node's ref_id.

    Parameters
    ----------
    graph_dir:
        Path to ``.beadloom/_graph`` directory containing YAML files.
    project_root:
        Root of the project.
    docs_dir:
        Resolved documentation directory (absolute path).

    Returns
    -------
    tuple[dict[str, str], list[str]]
        ``(ref_map, warnings)`` where *warnings* lists any doc path conflicts
        (i.e. a doc referenced by more than one node).
    """
    ref_map: dict[str, str] = {}
    warnings: list[str] = []
    for _declared_path, rel, ref_id in read_declared_docs(graph_dir, project_root, docs_dir):
        if rel in ref_map and ref_map[rel] != ref_id:
            warnings.append(
                f"Doc '{rel}' referenced by both '{ref_map[rel]}' and '{ref_id}'; "
                f"keeping '{ref_map[rel]}'"
            )
        else:
            ref_map[rel] = ref_id
    return ref_map, warnings


def _index_code_files(
    project_root: Path,
    conn: sqlite3.Connection,
    seen_ref_ids: set[str],
) -> tuple[int, list[str]]:
    """Scan source files, extract symbols, and insert into SQLite.

    Returns (symbols_indexed, warnings).
    """
    count = 0
    warnings: list[str] = []

    # Scan directories from config.yml (or defaults).
    scan_dirs = [project_root / d for d in resolve_scan_paths(project_root)]
    for scan_dir in scan_dirs:
        if not scan_dir.is_dir():
            continue
        for file_path in sorted(scan_dir.rglob("*")):
            if file_path.suffix not in _CODE_EXTENSIONS:
                continue
            if not file_path.is_file():
                continue

            symbols = extract_symbols(file_path)
            rel_path = file_path.relative_to(project_root).as_posix()

            for sym in symbols:
                conn.execute(
                    "INSERT INTO code_symbols (file_path, symbol_name, kind, "
                    "line_start, line_end, annotations, file_hash) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (
                        rel_path,
                        sym["symbol_name"],
                        sym["kind"],
                        sym["line_start"],
                        sym["line_end"],
                        json.dumps(sym["annotations"], ensure_ascii=False),
                        sym["file_hash"],
                    ),
                )
                count += 1

                # Create touches_code edges for annotated symbols.
                annotations: dict[str, Any] = sym["annotations"]
                for _key, ref_id in annotations.items():
                    if ref_id in seen_ref_ids:
                        conn.execute(
                            "INSERT OR IGNORE INTO edges "
                            "(src_ref_id, dst_ref_id, kind) VALUES (?, ?, ?)",
                            (ref_id, ref_id, "touches_code"),
                        )

    conn.commit()
    return count, warnings


def _index_single_doc(
    conn: sqlite3.Connection,
    md_path: Path,
    docs_dir: Path,
    ref_map: dict[str, str],
) -> tuple[int, int]:
    """Index one doc file. Returns ``(docs_count, chunks_count)``.

    Delegates the row write to :func:`~beadloom.doc_sync.doc_indexer.
    _insert_document`, the one the FULL path uses, so the two reindex paths
    cannot disagree about what a ``docs`` row carries — the ``space`` column
    would otherwise be set on one path and left to its default on the other,
    which is the incremental/full divergence BDL-UX #142 and #146 both are.
    """
    from beadloom.doc_sync.doc_indexer import _insert_document
    from beadloom.infrastructure.content_digest import file_digest
    from beadloom.infrastructure.doc_roots import SPACE_AS_IS

    content = md_path.read_text(encoding="utf-8")
    rel_path = md_path.relative_to(docs_dir).as_posix()
    result = DocIndexResult()
    _insert_document(
        conn,
        path=rel_path,
        content=content,
        digest=file_digest(md_path),
        ref_id=ref_map.get(rel_path),
        space=SPACE_AS_IS,
        result=result,
    )
    conn.commit()
    return result.docs_indexed, result.chunks_indexed


def _index_single_code_file(
    conn: sqlite3.Connection,
    file_path: Path,
    project_root: Path,
    seen_ref_ids: set[str],
) -> int:
    """Index one code file. Returns symbol count."""
    symbols = extract_symbols(file_path)
    rel_path = file_path.relative_to(project_root).as_posix()
    count = 0

    for sym in symbols:
        conn.execute(
            "INSERT INTO code_symbols (file_path, symbol_name, kind, "
            "line_start, line_end, annotations, file_hash) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                rel_path,
                sym["symbol_name"],
                sym["kind"],
                sym["line_start"],
                sym["line_end"],
                json.dumps(sym["annotations"], ensure_ascii=False),
                sym["file_hash"],
            ),
        )
        count += 1

        annotations: dict[str, Any] = sym["annotations"]
        for _key, ref_id in annotations.items():
            if ref_id in seen_ref_ids:
                conn.execute(
                    "INSERT OR IGNORE INTO edges (src_ref_id, dst_ref_id, kind) VALUES (?, ?, ?)",
                    (ref_id, ref_id, "touches_code"),
                )

    conn.commit()
    return count


def index_to_be_space(project_root: Path, conn: sqlite3.Connection) -> DocIndexResult:
    """Index the TO-BE space in place, from the project's configured doc roots.

    Configurable from the start rather than hardcoded to ``.claude/development``:
    a project that keeps its planning documents elsewhere would otherwise have an
    empty TO-BE space and no way to say so, and the check built on it would be
    true here and unknown everywhere else.

    WORKING documents live inside the same tree and are deliberately NOT indexed
    here — ``documents_in`` classifies by kind first, so an ACTIVE.md is excluded
    by the same rule that exempts it from freshness rather than by a second list
    that could disagree with it.
    """
    from beadloom.doc_sync.doc_indexer import index_space_documents
    from beadloom.infrastructure.doc_roots import SPACE_TO_BE, resolve_doc_spaces

    spaces = resolve_doc_spaces(project_root)
    return index_space_documents(
        spaces.documents_in(project_root, SPACE_TO_BE),
        conn,
        project_root=project_root,
        space=SPACE_TO_BE,
    )
