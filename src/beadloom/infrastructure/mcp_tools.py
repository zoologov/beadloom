# beadloom:domain=infrastructure
# beadloom:component=mcp-tools
"""Canonical catalog of MCP tools — single source of truth for tool names.

The MCP server (``services/mcp_server.py``) builds full ``mcp.Tool`` objects
(with input schemas) from this catalog, and agent-facing documentation
(``onboarding`` ``generate_agents_md``) enumerates the same catalog.  Keeping a
single ordered list here means the documented tool count can never drift from
the registered count (BDL-UX-Issues #93).

This module lives in ``infrastructure`` (the lowest, domain-agnostic layer) so
both the ``services`` and ``onboarding`` layers may depend on it without
violating the architecture layering rules.
"""

# beadloom:domain=infrastructure

from __future__ import annotations

import stat
from typing import TYPE_CHECKING, NamedTuple

import yaml

if TYPE_CHECKING:
    from pathlib import Path


class McpToolDoc(NamedTuple):
    """Documentation entry for a single MCP tool.

    ``name`` is the registered tool name; ``summary`` is the one-line
    description shown in agent-facing docs (``AGENTS.md``).
    """

    name: str
    summary: str


# Ordered catalog — the canonical, single source of truth for MCP tool names.
# Order matches the registration order in ``services/mcp_server.py`` ``_TOOLS``.
GRAPH_TOOLS: tuple[McpToolDoc, ...] = (
    McpToolDoc("get_context", "Full context bundle (graph + docs + code)"),
    McpToolDoc("get_graph", "Subgraph around a node"),
    McpToolDoc("list_nodes", "List nodes, optionally by kind"),
    McpToolDoc("sync_check", "Check doc-code freshness"),
    McpToolDoc("get_status", "Index statistics and coverage"),
    McpToolDoc("update_node", "Update node summary or source"),
    McpToolDoc("mark_synced", "Mark doc-code pair as synchronized"),
    McpToolDoc("search", "Full-text search across nodes and docs"),
    McpToolDoc("generate_docs", "Enrichment data for AI doc polish"),
    McpToolDoc("prime", "Compact project context for session start"),
    McpToolDoc("why", "Impact analysis — upstream and downstream deps"),
    McpToolDoc("diff", "Graph changes since a git ref"),
    McpToolDoc("lint", "Architecture boundary violations with severity"),
    McpToolDoc("get_debt_report", "Architecture debt report with score and offenders"),
)


PROCESS_TOOLS = frozenset({"task_init", "bead_context", "complete_bead", "checkpoint"})
WORK_TOOLS = (
    McpToolDoc("work_inspect", "Read the workflow, assignment, wave or document template"),
    McpToolDoc("work_apply", "Submit one versioned transition to the trusted workflow host"),
)
MCP_TOOL_CATALOG = GRAPH_TOOLS + WORK_TOOLS


def mcp_tool_names() -> tuple[str, ...]:
    """The same registry for a new project and a converted one."""
    return tuple(entry.name for entry in MCP_TOOL_CATALOG)


# PyYAML constructors may raise built-in exceptions, including for implicit
# numeric tags. Catch these only around the parser, never the calling operation.
YAML_INPUT_ERRORS = (
    yaml.YAMLError,
    ValueError,
    LookupError,
    AttributeError,
    TypeError,
    ArithmeticError,
    RecursionError,
)
MAX_WORK_FILE_BYTES = 1_048_576


def work_file_is_protected(path: Path) -> bool:
    """A declaration or an unreadable file rules out legacy writes."""
    if path.parent.is_symlink():
        return True
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    except OSError:
        return True
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_WORK_FILE_BYTES:
        return True
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return True
    try:
        data = yaml.safe_load(text) if text.strip() else {}
    except YAML_INPUT_ERRORS:
        return True
    return (
        not isinstance(data, dict)
        or not all(isinstance(key, str) for key in data)
        or "work" in data
    )


def declared_work(root: Path) -> bool:
    """Block old writers on a binding or invalid input. This is not a validity check."""
    for name in ("config", "flow"):
        if work_file_is_protected(root / ".beadloom" / (name + ".yml")):
            return True
    return False
