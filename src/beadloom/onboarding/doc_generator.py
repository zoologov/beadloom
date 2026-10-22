"""Documentation skeleton generator from architecture graph."""

# beadloom:domain=onboarding
# beadloom:feature=doc-generator

from __future__ import annotations

import json
import logging
from contextlib import closing
from typing import TYPE_CHECKING, Any

from beadloom.infrastructure.db import is_missing_table_error
from beadloom.infrastructure.node_source import NodeSource
from beadloom.onboarding.doc_templates import (
    DEFAULT_DOC_CONFIG,
    doc_flow_config,
    render_doc,
)

if TYPE_CHECKING:
    import sqlite3
    from pathlib import Path

    from beadloom.onboarding.flow_config import FlowConfig

logger = logging.getLogger(__name__)



def _load_graph_from_yaml(
    project_root: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Load all graph nodes and edges from ``.beadloom/_graph/*.yml``.

    Reads through `each_graph_file`, which is where the skip policy is stated.
    Until BDL-067 `.24` this body carried none: `.21` gave the `--bootstrap`
    branch a tree read here, and a hand-edited graph file that does not parse
    reached the adopter as a `yaml.parser.ParserError` traceback.
    """
    from beadloom.onboarding.graph_files import each_graph_file

    graph_dir = project_root / ".beadloom" / "_graph"
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    for _yml, data in each_graph_file(graph_dir):
        nodes.extend(_with_canonical_kind(node) for node in data.get("nodes") or [])
        edges.extend(data.get("edges") or [])
    return nodes, edges


def _with_canonical_kind(node: dict[str, Any]) -> dict[str, Any]:
    """*node* with its kind read through ``KIND_ALIASES``, as the graph loader reads it.

    This reader takes the graph files rather than the index, so it never meets
    the loader's normalisation (BDL-080 RFC D1): without this a node declared
    ``kind: site`` got no skeleton and no entry under "Services". A copy is
    returned, so a later write of the graph files keeps the kind as declared.
    """
    from beadloom.onboarding.graph_files import canonical_kind

    kind = node.get("kind")
    if not isinstance(kind, str) or canonical_kind(kind) == kind:
        return node
    return {**node, "kind": canonical_kind(kind)}


def _generate_mermaid(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
) -> str:
    """Generate a Mermaid ``graph LR`` block from *edges*.

    Only ``part_of`` and ``depends_on`` edge kinds are included.
    ``depends_on`` renders as ``-->``, ``part_of`` as ``.->`` (dotted).
    """
    lines: list[str] = []
    for edge in edges:
        kind = edge.get("kind", "")
        src = edge.get("src", "")
        dst = edge.get("dst", "")
        if kind == "depends_on":
            lines.append(f"  {src} --> {dst}")
        elif kind == "part_of":
            lines.append(f"  {src} -.-> {dst}")
    return "\n".join(lines)


def _write_if_missing(path: Path, content: str) -> bool:
    """Write *content* to *path* only if the file does not yet exist.

    Returns ``True`` when a new file was created, ``False`` when skipped.
    """
    if path.exists():
        logger.debug("Skipping existing file: %s", path)
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    logger.info("Created: %s", path)
    return True


def _generate_beadloom_readme(
    project_root: Path,
    project_name: str,
    *,
    config: FlowConfig | None = None,
) -> Path:
    """Generate ``.beadloom/README.md`` with quick-start instructions.

    Two of the values are DERIVED rather than written into the template, and the
    reason is BDL-UX #211: the template is the copy of Beadloom's own prose that
    propagates into other people's repositories, so a sentence written there
    goes stale in every project that ever ran ``beadloom init``. Measured at
    BDL-062 `.15`: it carried the 1.x product description three majors after the
    product stopped being that, and named 8 of the 18 MCP tools as though that
    were the list. Both now come from the surface that defines them.
    """
    readme_path = project_root / ".beadloom" / "README.md"
    content = render_doc(
        "beadloom-readme",
        beadloom_readme_values(project_name),
        config=config or doc_flow_config(project_root),
        project_root=project_root,
    )
    if _write_if_missing(readme_path, content):
        logger.info("Created: %s", readme_path)
    return readme_path


def beadloom_readme_values(project_name: str) -> dict[str, str]:
    """Every placeholder ``beadloom-readme`` needs, in one place.

    Public and named because ``render_doc`` raises on a placeholder with no
    value, so every caller must agree on the whole set — and a caller that
    quietly disagreed would be a second answer to what the scaffold says.
    """
    return {
        "project_name": project_name,
        "beadloom_description": _beadloom_description(),
        "mcp_tool_list": _mcp_tool_list(),
    }


def _beadloom_description() -> str:
    """Beadloom's own one-line description, from the package docstring.

    The package docstring is one of the two copies
    ``tests/self_check/config/test_package_description.py`` holds to the manifest, so reading it
    here puts the scaffold inside that check rather than beside it.
    """
    from beadloom import __doc__ as package_description

    return " ".join((package_description or "").split()).rstrip(".") + "."


def _mcp_tool_list() -> str:
    """Every MCP tool name, as inline code, from the catalogue itself."""
    from beadloom.infrastructure.mcp_tools import mcp_tool_names

    return ", ".join(f"`{name}`" for name in mcp_tool_names())


def _find_root_node(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Return the root service node.

    Root = service node that has no ``part_of`` edge as *src*
    (i.e. it is not a child of any other node).
    """
    part_of_srcs = {e["src"] for e in edges if e.get("kind") == "part_of"}
    for node in nodes:
        if node.get("kind") == "service" and node["ref_id"] not in part_of_srcs:
            return node
    return None


def _edges_for(
    ref_id: str,
    edges: list[dict[str, Any]],
) -> tuple[list[str], list[str]]:
    """Return (depends_on, used_by) lists for a given *ref_id*.

    Excludes ``part_of`` edges — those are structural, not dependency.
    """
    depends_on: list[str] = []
    used_by: list[str] = []
    for edge in edges:
        if edge.get("kind") == "part_of":
            continue
        if edge.get("src") == ref_id:
            depends_on.append(edge.get("dst", ""))
        if edge.get("dst") == ref_id:
            used_by.append(edge.get("src", ""))
    return depends_on, used_by


def _children_of(
    ref_id: str,
    edges: list[dict[str, Any]],
) -> list[str]:
    """Return ref_ids of nodes that are ``part_of`` *ref_id*."""
    return [
        edge["src"]
        for edge in edges
        if edge.get("kind") == "part_of" and edge.get("dst") == ref_id
    ]


def _parent_of(
    ref_id: str,
    edges: list[dict[str, Any]],
) -> str | None:
    """Return the parent ref_id (via ``part_of`` edge) for *ref_id*."""
    for edge in edges:
        if edge.get("kind") == "part_of" and edge.get("src") == ref_id:
            return str(edge.get("dst", ""))
    return None


# ------------------------------------------------------------------
# Path resolution
# ------------------------------------------------------------------


def _doc_path_for_node(
    node: dict[str, Any],
    edges: list[dict[str, Any]],
    project_root: Path,
) -> Path | None:
    """Determine the correct doc path for a node.

    Priority: ``docs:`` field from graph node > convention-based fallback.
    Returns ``None`` when no path can be determined.
    """
    from pathlib import Path as _Path

    # Explicit docs field — use the first entry.
    docs_field: list[str] = node.get("docs", [])
    if docs_field:
        return _Path(project_root) / docs_field[0]

    kind = node.get("kind", "")
    ref_id: str = node["ref_id"]
    docs_dir = _Path(project_root) / "docs"

    if kind == "domain":
        return docs_dir / "domains" / ref_id / "README.md"
    if kind == "service":
        return docs_dir / "services" / f"{ref_id}.md"
    if kind == "feature":
        parent = _parent_of(ref_id, edges)
        if parent:
            return docs_dir / "domains" / parent / "features" / ref_id / "SPEC.md"
        return docs_dir / "features" / ref_id / "SPEC.md"
    return None


# ------------------------------------------------------------------
# Symbols (best-effort from SQLite)
# ------------------------------------------------------------------


def _load_symbols_by_source(project_root: Path) -> dict[str, list[dict[str, Any]]]:
    """Load code symbols from SQLite grouped by file path.

    Returns empty dict when no database exists or the table is missing, and raises for
    every other database error.
    """
    from pathlib import Path as _Path

    db_path = _Path(project_root) / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return {}

    import sqlite3

    symbols_by_source: dict[str, list[dict[str, Any]]] = {}
    try:
        with closing(sqlite3.connect(str(db_path))) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT symbol_name, kind, file_path, line_start, line_end FROM code_symbols"
            ).fetchall()
        for row in rows:
            fp: str = row["file_path"]
            symbols_by_source.setdefault(fp, []).append(dict(row))
    except sqlite3.OperationalError as exc:
        # An index without code_symbols degrades to no symbols, at debug level so it stays
        # observable; a locked or corrupt index raises (S4R Minor 6, ``beadloom-vc0c``).
        if not is_missing_table_error(exc):
            raise
        logger.debug("Skipping code_symbols load from SQLite: %s", exc)
    return symbols_by_source


def _load_extra_from_sqlite(project_root: Path) -> dict[str, dict[str, Any]]:
    """Load ``extra`` JSON blobs from the SQLite ``nodes`` table.

    Returns a mapping of ``{ref_id: parsed_extra_dict}`` for every node
    whose ``extra`` column contains a non-empty JSON string.

    Returns an empty dict when the database does not exist or the
    ``nodes`` table is missing (graceful degradation); every other database
    error raises.
    """
    from pathlib import Path as _Path

    db_path = _Path(project_root) / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return {}

    import sqlite3

    result: dict[str, dict[str, Any]] = {}
    try:
        with closing(sqlite3.connect(str(db_path))) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT ref_id, extra FROM nodes WHERE extra IS NOT NULL AND extra != ''"
            ).fetchall()
    except sqlite3.OperationalError as exc:
        # An index without the nodes table degrades to no blob, at debug level so it stays
        # observable; a locked or corrupt index raises (S4R Minor 6, ``beadloom-vc0c``).
        if not is_missing_table_error(exc):
            raise
        logger.debug("Skipping extra-blob load from nodes table in SQLite: %s", exc)
        return result
    for row in rows:
        try:
            parsed = json.loads(row["extra"])
            if isinstance(parsed, dict):
                result[row["ref_id"]] = parsed
        except (json.JSONDecodeError, TypeError):
            continue
    return result


def _symbols_for_node(
    node: dict[str, Any],
    symbols_by_source: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Index rows of every file under *node*'s source, matched by PATH COMPONENT.

    The polish payload's reader. Until BDL-069 `beadloom-6rgr` it matched by string
    prefix, so `src/ledger/` also took `src/ledger_archive/` and `src/ledger_tools.py`,
    and `docs polish` told an agent to describe the node from a sibling's functions.

    A file is under the source when its path IS the source — a single-file source,
    which a match on ``source + "/"`` alone would leave empty — or continues it past
    a ``/``. That rule is :class:`~beadloom.infrastructure.node_source.NodeSource`,
    which the route attribution and the git activity of a reindex call too, since
    BDL-069 `beadloom-rqma.4`. A test holds this reader and `_symbols_on_disk` to one
    population for every shape of source.

    It stays on the index rather than walking the directory as the skeleton does,
    because the rest of the polish payload — drift, edges, routes, activity, tests —
    is read from the index too, and because a walk is not bounded by the scan paths.
    Measured on this repository over its 104 nodes: the walk took 12.45 s and gave
    the site node 68 382 symbols from `node_modules`; the index took 0.006 s.
    """
    under = NodeSource(str(node.get("source") or ""))
    result: list[dict[str, Any]] = []
    for fp, syms in symbols_by_source.items():
        if under.holds(fp):
            result.extend(syms)
    return result


def _symbols_on_disk(
    node: dict[str, Any],
    project_root: Path,
    parsed: dict[Path, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Code symbols of every file under *node*'s source, parsed off the DISK.

    The skeleton's Public API table used to come from the index, and three of
    the four ways a skeleton is written have none at that moment: `init --yes`
    and `init --bootstrap` write skeletons before their reindex, and a clone has
    no index because `init` lists it in `.gitignore`. Only the wizard, which
    re-indexes first, wrote the table (measured, BDL-069 `beadloom-8lmj`). Reading
    the code makes the table a function of the tree, so no caller has to
    remember an order to get the same document as another.

    The parser is `extract_symbols`, the function the reindex calls per file, and
    it returns nothing for an extension it has no grammar for without reading the
    file — so the population is the index's. A directory source is WALKED, which
    takes the same files `_symbols_for_node` takes from the index by path component.
    One difference is deliberate: the node's source is read wherever it is, where
    the index holds only the configured scan paths.

    *parsed* memoises one run's parses by path, so a feature nested inside a
    domain does not parse the files they share twice.
    """
    source = str(node.get("source") or "").strip()
    if not source:
        return []
    target = project_root / source
    if target.is_file():
        files = [target]
    elif target.is_dir():
        files = sorted(path for path in target.rglob("*") if path.is_file())
    else:
        return []
    symbols: list[dict[str, Any]] = []
    for path in files:
        if path not in parsed:
            parsed[path] = _parse_symbols(path)
        symbols.extend(parsed[path])
    return symbols


def _parse_symbols(path: Path) -> list[dict[str, Any]]:
    """One file's symbols, or none when it cannot be read as text.

    Best effort, as the index read was: a file that does not decode costs the
    table its rows and not the skeleton its existence.
    """
    from beadloom.context_oracle import code_indexer

    try:
        return code_indexer.extract_symbols(path)
    except (OSError, UnicodeDecodeError) as exc:
        logger.debug("Skipping the symbols of %s: %s", path, exc)
        return []


#: What a skeleton names as a module: a Python file. It is the population
#: `missing_modules` reads, and that rule is the only reason the list exists.
_MODULE_SUFFIX = ".py"


def _modules_for_node(node: dict[str, Any], project_root: Path) -> list[str]:
    """File names of the Python modules directly inside *node*'s source directory.

    Read off the DISK, never the index, because `init --yes` writes the skeletons
    before its reindex: on a virgin project there is no index to read at that
    point, and the list would be empty on exactly the run BDL-UX #282 measured.

    The population is the one `missing_modules` reads, which is the rule the list
    exists to satisfy: Python files, top level only, since a subdirectory is a
    node of its own. The scanner's wider code-extension set is not reachable from
    here — `agent-prime` owns it and already depends on this node, so importing
    it is a cycle `no-dependency-cycles` refuses. What holds this list to the
    rule is a test that runs the rule over a skeleton, not a copied constant.

    `__init__.py` is named too, so the list does not depend on which boilerplate
    the rule chooses to exempt. A node whose source is a single file gets
    nothing: its `## Source` line already names it.
    """
    source = str(node.get("source") or "").strip()
    if not source:
        return []
    directory = project_root / source
    if not directory.is_dir():
        return []
    return sorted(
        path.name
        for path in directory.glob(f"*{_MODULE_SUFFIX}")
        if path.is_file()
    )


def _render_modules_section(modules: list[str]) -> str:
    """Render a ``## Modules`` list naming each of *modules* as inline code.

    Returns an empty string for no modules, so the section is conditional the
    way ``## Public API`` is and never becomes a section the template requires.
    """
    if not modules:
        return ""
    lines = ["## Modules\n", *(f"- `{name}`" for name in modules)]
    return "\n".join(lines) + "\n"


def _render_symbols_section(symbols: list[dict[str, Any]]) -> str:
    """Render a ``## Public API`` markdown table from *symbols*.

    Filters out private symbols (leading ``_``) and deduplicates.
    Returns empty string when no public symbols are found.
    """
    if not symbols:
        return ""
    public: list[dict[str, Any]] = []
    seen: set[str] = set()
    for s in symbols:
        name = s.get("symbol_name", "")
        if name.startswith("_") or name in seen:
            continue
        seen.add(name)
        public.append(s)
    if not public:
        return ""
    lines = [
        "## Public API\n",
        "| Symbol | Kind |",
        "|--------|------|",
    ]
    for s in sorted(public, key=lambda x: x.get("symbol_name", "")):
        lines.append(f"| `{s['symbol_name']}` | {s.get('kind', '')} |")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------
# Render functions
# ------------------------------------------------------------------


def _render_architecture(
    project_name: str,
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    *,
    config: FlowConfig | None = None,
    project_root: Path | None = None,
) -> str:
    """Render ``docs/architecture.md`` content from the ``overview`` template."""
    domains = [n for n in nodes if n.get("kind") == "domain"]
    services = [n for n in nodes if n.get("kind") == "service" and n.get("source", "").strip()]

    domain_rows = "\n".join(
        f"| {d['ref_id']} | {d.get('summary', '')} | `{d.get('source', '')}` |" for d in domains
    )
    service_rows = "\n".join(
        f"| {s['ref_id']} | {s.get('summary', '')} | `{s.get('source', '')}` |" for s in services
    )

    return render_doc(
        "overview",
        {
            "project_name": project_name,
            "domain_rows": domain_rows,
            "service_rows": service_rows,
            "mermaid": _generate_mermaid(nodes, edges),
        },
        config=config or _resolved_config(project_root),
        project_root=project_root,
    )


# ------------------------------------------------------------------
# Domain README
# ------------------------------------------------------------------


def _resolved_config(project_root: Path | None) -> FlowConfig:
    """The flow config to compose with, for a caller that supplied none.

    A ``project_root`` of ``None`` (the unit-test and library path) composes
    from the shipped default rather than from whatever directory the process
    happens to be in: reading a config the caller did not name is how a
    generated document acquires a fact about somebody else's project.
    """
    if project_root is None:
        return DEFAULT_DOC_CONFIG
    return doc_flow_config(project_root)


def _node_values(
    node: dict[str, Any],
    edges: list[dict[str, Any]],
    symbols: list[dict[str, Any]] | None,
    modules: list[str] | None = None,
) -> dict[str, str]:
    """The placeholder values every node document shares.

    ``modules_section`` and ``symbols_section`` each carry their own trailing
    blank line so an absent ``## Modules`` or ``## Public API`` leaves no gap:
    the template writes them immediately before the next heading, which is the
    one shape that renders identically whether the node has them or not.
    """
    ref_id: str = node["ref_id"]
    depends_on, used_by = _edges_for(ref_id, edges)
    modules_section = _render_modules_section(modules or [])
    symbols_section = _render_symbols_section(symbols or [])
    return {
        "ref_id": ref_id,
        "summary": node.get("summary", ""),
        "source": node.get("source", ""),
        "modules_section": f"{modules_section}\n" if modules_section else "",
        "symbols_section": f"{symbols_section}\n" if symbols_section else "",
        "depends_on": ", ".join(depends_on) if depends_on else "(none)",
        "used_by": ", ".join(used_by) if used_by else "(none)",
    }


def _render_domain_readme(
    node: dict[str, Any],
    edges: list[dict[str, Any]],
    symbols: list[dict[str, Any]] | None = None,
    *,
    modules: list[str] | None = None,
    config: FlowConfig | None = None,
    project_root: Path | None = None,
) -> str:
    """Render domain README content from the ``domain`` template."""
    children = _children_of(node["ref_id"], edges)
    values = _node_values(node, edges, symbols, modules)
    values["features"] = (
        "\n".join(f"- {c}" for c in children) if children else "(none)"
    )
    return render_doc(
        "domain",
        values,
        config=config or _resolved_config(project_root),
        project_root=project_root,
    )


# ------------------------------------------------------------------
# Service page
# ------------------------------------------------------------------


def _render_service(
    node: dict[str, Any],
    edges: list[dict[str, Any]],
    symbols: list[dict[str, Any]] | None = None,
    *,
    modules: list[str] | None = None,
    config: FlowConfig | None = None,
    project_root: Path | None = None,
) -> str:
    """Render service page content from the ``service`` template."""
    return render_doc(
        "service",
        _node_values(node, edges, symbols, modules),
        config=config or _resolved_config(project_root),
        project_root=project_root,
    )


# ------------------------------------------------------------------
# Feature SPEC
# ------------------------------------------------------------------


def _render_feature_spec(
    node: dict[str, Any],
    edges: list[dict[str, Any]],
    symbols: list[dict[str, Any]] | None = None,
    *,
    modules: list[str] | None = None,
    config: FlowConfig | None = None,
    project_root: Path | None = None,
) -> str:
    """Render feature SPEC content from the ``feature`` template."""
    values = _node_values(node, edges, symbols, modules)
    values["parent"] = _parent_of(node["ref_id"], edges) or "(unknown)"
    return render_doc(
        "feature",
        values,
        config=config or _resolved_config(project_root),
        project_root=project_root,
    )


# ------------------------------------------------------------------
# YAML patching — write docs: field back to graph files
# ------------------------------------------------------------------


def _patch_docs_field(graph_dir: Path, docs_map: dict[str, str]) -> None:
    """Write ``docs:`` entries into graph YAML files for newly created docs.

    For each ``.yml`` file in *graph_dir*, if a node's ``ref_id`` appears in
    *docs_map* **and** the node does not already have a ``docs:`` field, a
    ``docs: [<relative_path>]`` entry is added.

    Parameters
    ----------
    graph_dir:
        Path to ``.beadloom/_graph/`` directory.
    docs_map:
        Mapping of ``{ref_id: relative_doc_path}`` for files that were
        **newly created** (not skipped).

    Reads through `each_graph_file`, which is where the skip policy is stated.
    Until BDL-067 `.24` this body carried none, so a hand-edited graph file that
    does not parse raised out of a step whose whole purpose is annotation.
    """
    from beadloom.infrastructure.atomic_io import write_yaml_atomic
    from beadloom.onboarding.graph_files import each_graph_file

    if not docs_map:
        return

    for yml, data in each_graph_file(graph_dir):
        modified = False
        for node in data.get("nodes") or []:
            ref_id = node.get("ref_id", "")
            if ref_id in docs_map and "docs" not in node:
                node["docs"] = [docs_map[ref_id]]
                modified = True

        if modified:
            write_yaml_atomic(yml, data, sort_keys=False, allow_unicode=True)
            logger.info("Patched docs: field in %s", yml)


# ------------------------------------------------------------------
# SQLite edge enrichment
# ------------------------------------------------------------------


#: The polish keys of a node's dependencies only tests import through (BDL-UX #338,
#: ``beadloom-ba9w.31``), present only when they hold an edge.
TEST_DEPENDS_ON_KEY = "test_depends_on"
TEST_USED_BY_KEY = "test_used_by"

#: What the polish instructions add when a node carries a test dependency.
_TEST_DEPENDENCIES_INSTRUCTION = (
    " List a node's test dependencies (test_depends_on, test_used_by) under a heading of"
    " their own, apart from its code dependencies: only its tests import through them."
)


def _merge_unique(node_data: dict[str, Any], key: str, refs: list[str]) -> None:
    """Append each of *refs* to ``node_data[key]`` that it does not hold yet."""
    existing = set(node_data.get(key) or [])
    for ref in refs:
        if ref not in existing:
            node_data.setdefault(key, []).append(ref)
            existing.add(ref)


def _enrich_edges_from_sqlite(
    project_root: Path,
    node_data_list: list[dict[str, Any]],
) -> None:
    """Enrich *node_data_list* with ``depends_on`` / ``used_by`` from SQLite.

    At bootstrap time only ``part_of`` edges exist in the YAML graph files.
    Real ``depends_on`` edges are created by the import resolver during
    ``reindex``.  This function reads those edges from SQLite and merges
    them into the node data dictionaries (without duplicates). An edge only
    tests import through (``edges.from_tests``) is merged into
    ``test_depends_on`` / ``test_used_by`` instead, so the document refreshed
    from this data does not describe a test as a dependency of the code
    (BDL-UX #338, ``beadloom-ba9w.31``).

    Modifies *node_data_list* in place.  Silently skips when the database
    does not exist or the edges table is missing; every other database error
    raises.
    """
    from pathlib import Path as _Path

    db_path = _Path(project_root) / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return

    import sqlite3

    from beadloom.infrastructure.db import from_tests_column

    # (the end this node is at, the far end, the code key, the test key)
    directions = (
        ("src_ref_id", "dst_ref_id", "depends_on", TEST_DEPENDS_ON_KEY),
        ("dst_ref_id", "src_ref_id", "used_by", TEST_USED_BY_KEY),
    )
    try:
        conn = sqlite3.connect(str(db_path))
        try:
            from_tests = from_tests_column(conn)
            for node_data in node_data_list:
                for near, far, code_key, test_key in directions:
                    where = f"WHERE {near} = ? AND kind = 'depends_on'"
                    params = (node_data["ref_id"],)
                    # The edges in the order this read has always returned them;
                    # the test edges asked apart, so splitting them off moves no
                    # code edge's place in the list.
                    query = f"SELECT {far} FROM edges {where}"  # noqa: S608
                    refs = [r for (r,) in conn.execute(query, params)]
                    tests = {
                        r
                        for (r,) in conn.execute(
                            f"SELECT {far} FROM edges {where} AND {from_tests} = 1",  # noqa: S608
                            params,
                        )
                    }
                    _merge_unique(node_data, code_key, [r for r in refs if r not in tests])
                    _merge_unique(node_data, test_key, [r for r in refs if r in tests])
        finally:
            conn.close()
    except sqlite3.OperationalError as exc:
        # An index without the edges table adds no edge; a locked or corrupt index raises
        # rather than describing the node as one with no dependency (S4R Minor 6).
        if not is_missing_table_error(exc):
            raise


def _has_test_dependencies(node_data_list: list[dict[str, Any]]) -> bool:
    return any(TEST_DEPENDS_ON_KEY in nd or TEST_USED_BY_KEY in nd for nd in node_data_list)


# ------------------------------------------------------------------
# Symbol change detection (BEAD-10)
# ------------------------------------------------------------------


def _detect_symbol_changes(
    project_root: Path,
    ref_id: str,
) -> dict[str, Any] | None:
    """Detect symbol drift for *ref_id* by comparing stored vs current symbols hash.

    Opens the SQLite database, queries the ``sync_state`` and ``code_symbols``
    tables, and returns a dict describing the drift (or ``None`` when there is
    no database, no sync_state entry, or no drift detected).

    Returns
    -------
    dict or None
        ``None`` when drift cannot be determined or no drift exists; a database
        error other than a missing table raises.
        Otherwise a dict with keys:
        - ``has_drift``: ``True``
        - ``current_symbols``: list of ``{"name": str, "kind": str}``
        - ``message``: human-readable summary
    """
    import sqlite3
    from pathlib import Path as _Path

    db_path = _Path(project_root) / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return None

    try:
        conn = sqlite3.connect(str(db_path))
        conn.row_factory = sqlite3.Row
        try:
            return _detect_symbol_changes_with_conn(conn, ref_id)
        finally:
            conn.close()
    except sqlite3.OperationalError as exc:  # an index without the tables drift is read from
        if not is_missing_table_error(exc):
            raise
        return None


def _detect_symbol_changes_with_conn(
    conn: sqlite3.Connection,
    ref_id: str,
) -> dict[str, Any] | None:
    """Core logic for symbol change detection (requires an open connection).

    Compares the ``symbols_hash`` stored in ``sync_state`` against the
    current hash computed from ``code_symbols``.  When they differ the
    current symbol list is returned so the AI agent can see what the
    API looks like now.
    """
    import hashlib
    import sqlite3 as _sqlite3

    # 1. Load stored symbols hash from sync_state.
    try:
        sync_rows = conn.execute(
            "SELECT symbols_hash FROM sync_state WHERE ref_id = ?",
            (ref_id,),
        ).fetchall()
    except _sqlite3.OperationalError as exc:  # an index built before sync_state existed
        if not is_missing_table_error(exc):
            raise
        return None

    if not sync_rows:
        return None

    # Collect all stored hashes for this ref_id (may have multiple code paths).
    stored_hashes = [row["symbols_hash"] for row in sync_rows if row["symbols_hash"]]
    if not stored_hashes:
        # No symbols_hash recorded yet — cannot determine drift.
        return None

    # 2. Compute current symbols hash (same algorithm as engine._compute_symbols_hash).
    try:
        current_rows = conn.execute(
            "SELECT symbol_name, kind FROM code_symbols "
            "WHERE annotations LIKE ? ORDER BY file_path, symbol_name",
            (f'%"{ref_id}"%',),
        ).fetchall()
    except _sqlite3.OperationalError as exc:  # an index built before code_symbols existed
        if not is_missing_table_error(exc):
            raise
        return None

    if not current_rows:
        # No current symbols — if there were stored hashes, symbols were removed.
        current_hash = ""
    else:
        data = "|".join(f"{r['symbol_name']}:{r['kind']}" for r in current_rows)
        current_hash = hashlib.sha256(data.encode()).hexdigest()

    # 3. Compare: if ANY stored hash differs from current, there is drift.
    has_drift = any(h != current_hash for h in stored_hashes)
    if not has_drift:
        return None

    # 4. Build the current symbols list for the AI agent.
    current_symbols = (
        [{"name": r["symbol_name"], "kind": r["kind"]} for r in current_rows]
        if current_rows
        else []
    )

    n_symbols = len(current_symbols)
    message = f"symbols changed since last doc sync ({n_symbols} current symbols)"

    return {
        "has_drift": True,
        "current_symbols": current_symbols,
        "message": message,
    }


# ------------------------------------------------------------------
# Public API
# ------------------------------------------------------------------


def generate_polish_data(
    project_root: Path,
    ref_id: str | None = None,
) -> dict[str, Any]:
    """Generate structured data for AI agent to enrich documentation.

    Returns a dict with:
    - nodes: list of node data with symbols, deps, dependents
    - architecture: project overview
    - instructions: str prompt for the AI agent

    If *ref_id* is given, returns data for that single node.
    """
    nodes, edges = _load_graph_from_yaml(project_root)

    # Detect project name from root node.
    root_node = _find_root_node(nodes, edges)
    project_name: str = root_node["ref_id"] if root_node else project_root.name

    # Load code symbols from SQLite DB (if available).
    symbols_by_source = _load_symbols_by_source(project_root)

    # Build node data list.
    target_nodes = nodes
    if ref_id is not None:
        target_nodes = [n for n in nodes if n["ref_id"] == ref_id]

    node_data_list: list[dict[str, Any]] = []
    for node in target_nodes:
        depends_on, used_by = _edges_for(node["ref_id"], edges)
        children = _children_of(node["ref_id"], edges)

        # Read existing doc content via resolved path.
        doc_path = _doc_path_for_node(node, edges, project_root)
        existing_doc: str | None = None
        doc_status: str = "missing"
        if doc_path is not None and doc_path.exists():
            existing_doc = doc_path.read_text(encoding="utf-8")
            doc_status = "exists"

        node_data: dict[str, Any] = {
            "ref_id": node["ref_id"],
            "kind": node.get("kind", ""),
            "summary": node.get("summary", ""),
            "source": node.get("source", ""),
            "symbols": _symbols_for_node(node, symbols_by_source),
            "depends_on": depends_on,
            "used_by": used_by,
            "features": children,
            "existing_docs": existing_doc,
            "doc_path": str(doc_path) if doc_path is not None else None,
            "doc_status": doc_status,
        }

        # Symbol change detection (BEAD-10).
        symbol_changes = _detect_symbol_changes(project_root, node["ref_id"])
        if symbol_changes:
            node_data["symbol_changes"] = symbol_changes

        node_data_list.append(node_data)

    # Enrich with real dependency edges from SQLite (post-reindex).
    _enrich_edges_from_sqlite(project_root, node_data_list)

    # Enrich with routes, activity, and tests from nodes.extra.
    extras = _load_extra_from_sqlite(project_root)
    for nd in node_data_list:
        extra = extras.get(nd["ref_id"], {})
        if extra.get("routes"):
            nd["routes"] = extra["routes"]
        if extra.get("activity"):
            nd["activity"] = extra["activity"]
        if extra.get("tests"):
            nd["tests"] = extra["tests"]

    # Build Mermaid diagram.
    mermaid_str = _generate_mermaid(nodes, edges)

    # Build instructions prompt.
    instructions = (
        "You are enriching documentation for the software project "
        f"'{project_name}'. For each node below, write a concise but "
        "informative description based on its public API symbols, "
        "dependencies, and source paths. Replace placeholder text and "
        "expand skeleton docs with real architectural context. "
        "Pay special attention to nodes marked with symbol drift — their "
        "docs are likely stale and need updating to reflect API changes. "
        "Use the update_node MCP tool to save improved summaries."
    )
    if _has_test_dependencies(node_data_list):
        instructions += _TEST_DEPENDENCIES_INSTRUCTION

    return {
        "nodes": node_data_list,
        "architecture": {
            "project_name": project_name,
            "mermaid": mermaid_str,
        },
        "instructions": instructions,
    }


def _dependency_lines(node: dict[str, Any]) -> list[str]:
    """A polish node's dependency lines: code always, from tests only when it has one."""
    depends_on: list[str] = node.get("depends_on", [])
    used_by: list[str] = node.get("used_by", [])
    lines = [
        f"   Depends on: {', '.join(depends_on) if depends_on else '(none)'}",
        f"   Used by: {', '.join(used_by) if used_by else '(none)'}",
    ]
    for key, label in (
        (TEST_DEPENDS_ON_KEY, "Test dependencies"),
        (TEST_USED_BY_KEY, "Test dependents"),
    ):
        refs: list[str] = node.get(key, [])
        if refs:
            lines.append(f"   {label}: {', '.join(refs)}")
    return lines


def format_polish_text(data: dict[str, Any]) -> str:
    """Format ``generate_polish_data()`` output as human-readable text.

    Renders all nodes with their metadata (source, summary, dependencies,
    symbols, doc status) followed by the AI instructions prompt.
    """
    lines: list[str] = []

    arch = data.get("architecture", {})
    project_name: str = arch.get("project_name", "project")
    nodes_list: list[dict[str, Any]] = data.get("nodes", [])

    lines.append(f"# {project_name}")
    lines.append(f"Nodes needing enrichment: {len(nodes_list)}")
    lines.append("")

    for node in nodes_list:
        ref_id: str = node.get("ref_id", "?")
        kind: str = node.get("kind", "?")
        source: str = node.get("source", "")
        summary: str = node.get("summary", "")
        symbols: list[dict[str, Any]] = node.get("symbols", [])
        doc_path: str | None = node.get("doc_path")
        doc_status: str = node.get("doc_status", "missing")

        lines.append(f"## {ref_id} ({kind})")
        lines.append(f"   Source: {source}")
        lines.append(f"   Summary: {summary}")
        lines.extend(_dependency_lines(node))

        if symbols:
            # Show public symbols only (skip _private).
            pub = [
                s.get("symbol_name", "")
                for s in symbols
                if not s.get("symbol_name", "").startswith("_")
            ]
            if pub:
                lines.append(f"   Symbols: {', '.join(sorted(pub))}")
            else:
                lines.append("   Symbols: (none public)")
        else:
            lines.append("   Symbols: (none)")

        # Symbol changes (BEAD-10).
        changes = node.get("symbol_changes")
        if changes and changes.get("has_drift"):
            lines.append(f"   \u26a0 Symbol drift: {changes.get('message', 'symbols changed')}")

        # Routes (from nodes.extra).
        routes: list[dict[str, Any]] = node.get("routes", [])
        if routes:
            from beadloom.context_oracle.route_extractor import format_routes_for_display

            formatted = format_routes_for_display(routes)
            if formatted:
                lines.append(formatted)

        # Activity (from nodes.extra).
        activity: dict[str, Any] | None = node.get("activity")
        if activity:
            level: str = activity.get("level", "unknown")
            commits_30d: int = activity.get("commits_30d", 0)
            last_commit: str = activity.get("last_commit", "unknown")
            lines.append(
                f"   Activity: {level} ({commits_30d} commits/30d, last: {last_commit})"
            )

        # Tests (from nodes.extra).
        tests: dict[str, Any] | None = node.get("tests")
        if tests:
            fw: str = tests.get("framework", "unknown")
            test_count: int = tests.get("test_count", 0)
            test_files: list[str] = tests.get("test_files", [])
            coverage: str = tests.get("coverage_estimate", "none")
            lines.append(
                f"   Tests: {fw}, {test_count} tests in {len(test_files)} files, "
                f"coverage: {coverage}"
            )

        doc_display = doc_path if doc_path else "(none)"
        lines.append(f"   Doc: {doc_display} ({doc_status})")
        lines.append("")

    lines.append("---")
    lines.append(data.get("instructions", ""))

    return "\n".join(lines)


def generate_skeletons(project_root: Path) -> dict[str, int]:
    """Generate doc skeletons from the graph on disk.

    Uses ``docs:`` paths from graph nodes when available, falls back to
    convention-based paths.  Features use ``docs/domains/{parent}/features/``
    layout.  Never overwrites existing files.

    THE GRAPH IS READ FROM `.beadloom/_graph/`, ALWAYS. Until BDL-067 `.21` this
    function also accepted a node list, and a caller that passed one got a
    whole-tree document describing part of the tree: ``docs/architecture.md``
    carries a Domains table over every node, so rendering it from one writer's
    output silently omits every node the other writers left. That is BDL-UX #216.
    `.18` closed it between ``init --yes`` and the wizard by changing one call,
    and the review of `.20` measured it still open on the third entry point —
    ``init --bootstrap`` — where the same one-line fix had not been applied. Two
    of three callers reading the tree and one passing a list is not a divergence
    that gets fixed once; the parameter is what makes it available.

    Nothing was lost with it. Every caller in the product already read the tree,
    and a caller that wants skeletons for nodes it has just written writes them
    first — which every caller does, since the graph file is the thing being
    documented.

    THE CODE IS READ FROM THE DISK, ALWAYS, for the same reason one step further
    on. The Public API table came from the index until BDL-069 `beadloom-8lmj`,
    and the index is the one input whose presence depends on the caller: `init
    --yes`, `init --bootstrap` and `docs generate` on a clone wrote the table-less
    document, and only the wizard, which re-indexes first, wrote the table.

    Returns ``{"files_created": N, "files_skipped": M}``.
    """
    nodes, edges = _load_graph_from_yaml(project_root)

    # Detect project name and root node.
    root_node = _find_root_node(nodes, edges)
    project_name: str = root_node["ref_id"] if root_node else project_root.name
    root_ref_id: str | None = root_node["ref_id"] if root_node else None

    # Symbols are parsed off the disk per node, lazily, and each file at most once
    # in this run — never read from the index, which three of the four callers do
    # not have yet (see `_symbols_on_disk`).
    parsed: dict[Path, list[dict[str, Any]]] = {}

    docs_dir = project_root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    created = 0
    skipped = 0
    # Track ref_id -> relative doc path for newly created files.
    docs_map: dict[str, str] = {}

    # 1. architecture.md
    config = doc_flow_config(project_root)
    arch_content = _render_architecture(
        project_name, nodes, edges, config=config, project_root=project_root
    )
    if _write_if_missing(docs_dir / "architecture.md", arch_content):
        created += 1
    else:
        skipped += 1

    # 2. Node docs (domains, services, features)
    for node in nodes:
        kind = node.get("kind", "")
        ref_id = node["ref_id"]

        # Skip root service — covered by architecture.md.
        if ref_id == root_ref_id:
            continue

        if kind not in ("domain", "service", "feature"):
            continue

        doc_path = _doc_path_for_node(node, edges, project_root)
        if doc_path is None:
            continue
        # Asked BEFORE rendering, and not only by `_write_if_missing`, because a
        # render parses the node's code. Measured on this repository: parsing every
        # node source walked 17 294 files in about 13 s, for a run that wrote
        # nothing because every document already existed.
        if doc_path.exists():
            logger.debug("Skipping existing file: %s", doc_path)
            skipped += 1
            continue

        node_symbols = _symbols_on_disk(node, project_root, parsed)
        render = {
            "domain": _render_domain_readme,
            "service": _render_service,
        }.get(kind, _render_feature_spec)
        # The modules are NAMED rather than the pair attested at write time:
        # `missing_modules` requires them, and a skeleton recorded as fresh would
        # assert a freshness nobody checked (BDL-069 S1, BDL-UX #282).
        content = render(
            node,
            edges,
            node_symbols,
            modules=_modules_for_node(node, project_root),
            config=config,
            project_root=project_root,
        )

        if _write_if_missing(doc_path, content):
            created += 1
            # Record relative path from project root for the docs: field.
            try:
                rel_path = doc_path.relative_to(project_root)
            except ValueError:
                rel_path = doc_path
            docs_map[ref_id] = str(rel_path)
        else:
            skipped += 1

    # 3. Generate .beadloom/README.md with quick-start instructions.
    _generate_beadloom_readme(project_root, project_name, config=config)

    # 4. Patch docs: field into graph YAML for newly created files.
    graph_dir = project_root / ".beadloom" / "_graph"
    if graph_dir.is_dir() and docs_map:
        _patch_docs_field(graph_dir, docs_map)

    logger.info("Doc skeletons: %d created, %d skipped", created, skipped)
    return {"files_created": created, "files_skipped": skipped}
