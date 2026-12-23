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
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from beadloom.context_oracle.code_indexer import extract_symbols
from beadloom.doc_sync.doc_indexer import DocIndexResult
from beadloom.infrastructure.content_digest import content_digest, file_digest
from beadloom.infrastructure.declared_doc_path import (
    RefusedDoc,
    display_docs_dir,
    docs_relative,
    store_refused_docs,
)
from beadloom.infrastructure.scan_paths import scan_code_files

if TYPE_CHECKING:
    import sqlite3
    from collections.abc import Iterable
    from pathlib import Path

    from beadloom.infrastructure.doc_roots import DocSpaces


_TO_BE_SELECTION_KEY = "to_be_selection"
_DOCS_DIR_KEY = "docs_dir"


class ReindexConfigError(ValueError):
    """The project configuration prevents a safe index refresh."""


def document_sources(project_root: Path, docs_dir: Path | None) -> tuple[Path, DocSpaces]:
    """Check the shared project config before either mode opens the index."""
    from beadloom.infrastructure.doc_roots import _read_config, resolve_doc_spaces
    from beadloom.infrastructure.scan_paths import resolve_scan_paths

    data, error = _read_config(project_root)
    if error is not None:
        raise ReindexConfigError(
            "Cannot read .beadloom/config.yml. The index is unchanged. "
            "Repair the file and rerun reindex before relying on search."
        )
    if data is None:
        # A parsed non-mapping suppresses implicit planning roots. Some values
        # (e.g. []) still permit the code scan. Preserve that reader's decision.
        try:
            resolve_scan_paths(project_root)
        except AttributeError:
            raise ReindexConfigError(
                "Expected a mapping in .beadloom/config.yml. The index is unchanged. "
                "Repair the file and rerun reindex before relying on search."
            ) from None

    spaces = resolve_doc_spaces(project_root)
    directory = docs_dir if docs_dir is not None else project_root / spaces.docs_dir
    # Keep the scan's project-relative spelling, including ../manual. The
    # display helper would collapse that spelling to an absolute sibling.
    refusal = (
        "Use a valid project-relative docs_dir in .beadloom/config.yml or select "
        "a directory inside the project with --docs-dir. The index is unchanged."
    )
    try:
        relative = directory.absolute().relative_to(project_root.absolute())
        # Both the file scan and SQLite need to represent this key.
        encoded = relative.as_posix().encode("utf-8")
    except ValueError:
        raise ReindexConfigError(refusal) from None
    if b"\x00" in encoded:
        raise ReindexConfigError(refusal)
    return project_root / relative, spaces


def to_be_selection(spaces: DocSpaces) -> str:
    """Fingerprint the rules used by documents_in without walking the planning tree.

    Every space participates in classification. A working kind, for example,
    can exclude a document even when its planning root did not move.
    """
    rules = json.dumps((spaces.roots, spaces.kinds), sort_keys=True)
    return content_digest(rules.encode())


def planning_digest(path: Path) -> str | None:
    """Match index_space_documents: only readable UTF-8 can occupy a planning row."""
    try:
        if not path.is_file():
            return None
        raw = path.read_bytes()
        raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    return content_digest(raw)


def planning_files_match(project_root: Path, conn: sqlite3.Connection, spaces: DocSpaces) -> bool:
    """Check TO-BE membership and bytes without building the full classification report."""
    from beadloom.infrastructure.doc_roots import SPACE_TO_BE

    recorded = dict(conn.execute("SELECT path, hash FROM docs WHERE space = ?", (SPACE_TO_BE,)))
    try:
        # Kind wins over root, so a plan can also occur under a reference or
        # working glob. Hash only planning files, once even for overlapping roots.
        seen: set[str] = set()
        for patterns in spaces.roots.values():
            for pattern in patterns:
                for path in project_root.glob(pattern):
                    rel = path.relative_to(project_root).as_posix()
                    if rel in seen or spaces.space_of(rel) != SPACE_TO_BE:
                        continue
                    digest = planning_digest(path)
                    if digest is None:
                        continue
                    if recorded.get(rel) != digest:
                        return False
                    seen.add(rel)
        return len(seen) == len(recorded)
    except OSError:
        # Leave unreadable documents to the standard document indexer.
        return False


def _resolve_docs_dir(project_root: Path) -> Path:
    """The docs directory as an absolute path, from the one reader of the key.

    ``docs_dir`` was read in three places — here, in the reference-document scan
    and as a hardcoded ``docs`` inside ``check_sync`` — so a project keeping its
    documentation elsewhere had one reader looking where the others had not
    (`beadloom-mr2l.75`). The key now has a single reader.
    """
    from beadloom.infrastructure.doc_roots import resolve_docs_dir

    return project_root / resolve_docs_dir(project_root)


@dataclass(frozen=True)
class DocDeclarations:
    """What the graph's ``docs:`` entries declare: the documents, and the entries refused.

    *accepted* holds the ``(declared_path, doc_path, ref_id)`` triples of
    :func:`read_declared_docs`; *refused* the entries that resolve outside the docs
    directory, each named with its node (BDL-UX #449).
    """

    accepted: list[tuple[str, str, str]]
    refused: list[RefusedDoc]


def read_declared_docs(
    graph_dir: Path,
    project_root: Path,
    docs_dir: Path,
) -> list[tuple[str, str, str]]:
    """Every doc a graph node DECLARES inside the docs directory, in declaration order.

    Returns ``(declared_path, doc_path, ref_id)`` triples where *doc_path* is
    the docs-dir-relative form used as the key of the ``docs`` table, and
    *declared_path* is the same doc RESOLVED to a project-relative path, so a
    later existence check needs neither the YAML nor the configured docs
    directory. Both spellings a node may use — ``docs/domains/x/README.md`` and
    ``domains/x/README.md`` — resolve to the same file, by the rule
    :func:`~beadloom.infrastructure.declared_doc_path.docs_relative` states; an entry it
    refuses is not here but in :func:`read_doc_declarations`'s ``refused``.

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

    return _judged(each_graph_file(graph_dir), project_root, docs_dir).accepted


def read_doc_declarations(graph_dir: Path, project_root: Path, docs_dir: Path) -> DocDeclarations:
    """Every ``docs:`` entry of the graph, judged against the docs directory.

    Read through :func:`~beadloom.onboarding.graph_files.each_graph_file`, under the skip
    policy :func:`read_declared_docs` states.
    """
    from beadloom.onboarding.graph_files import each_graph_file

    return _judged(each_graph_file(graph_dir), project_root, docs_dir)


def _judged(
    graph_files: Iterable[tuple[Path, dict[str, Any]]], project_root: Path, docs_dir: Path
) -> DocDeclarations:
    """The ``docs:`` entries of *graph_files*, each a document or a refusal, in order."""
    shown_docs_dir = display_docs_dir(project_root, docs_dir)
    declared = DocDeclarations(accepted=[], refused=[])
    for yml_path, data in graph_files:
        for node in data.get("nodes") or []:
            ref_id = str(node.get("ref_id", ""))
            for entry in node.get("docs") or []:
                rel = docs_relative(str(entry), project_root, docs_dir)
                if rel is None:
                    declared.refused.append(
                        RefusedDoc(
                            ref_id=ref_id,
                            entry=str(entry),
                            docs_dir=shown_docs_dir,
                            graph_file=_project_relative(yml_path, project_root),
                        )
                    )
                    continue
                declared.accepted.append(
                    (_project_relative_doc(docs_dir, project_root, rel), rel, ref_id)
                )
    return declared


def record_declared_docs(
    conn: sqlite3.Connection, graph_dir: Path, project_root: Path, docs_dir: Path
) -> list[str]:
    """Cache the graph's ``docs:`` declarations and return the refusals as error lines.

    The documents go to ``declared_docs``, the refused entries to ``refused_docs``, which
    ``doctor`` and ``lint`` read. The returned sentences are the reindex's own errors, the
    channel a graph load reports a declaration it cannot honour through (BDL-UX #449).
    """
    declared = read_doc_declarations(graph_dir, project_root, docs_dir)
    store_declared_docs(conn, declared.accepted)
    store_refused_docs(conn, declared.refused)
    return [refusal.sentence() for refusal in declared.refused]


def _project_relative(path: Path, project_root: Path) -> str:
    """*path* relative to *project_root* in POSIX form, or as it is when outside it."""
    if path.is_relative_to(project_root):
        return path.relative_to(project_root).as_posix()
    return path.as_posix()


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

    # The index's one walk, the one `file_index` is filled from (BDL-UX #376): a walk of
    # its own here read a file under two overlapping scan paths twice.
    for rel_path in scan_code_files(project_root):
        for sym in extract_symbols(project_root / rel_path):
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


def index_to_be_space(
    project_root: Path, conn: sqlite3.Connection, spaces: DocSpaces
) -> DocIndexResult:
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
    from beadloom.infrastructure.doc_roots import SPACE_TO_BE

    return index_space_documents(
        spaces.documents_in(project_root, SPACE_TO_BE),
        conn,
        project_root=project_root,
        space=SPACE_TO_BE,
    )
