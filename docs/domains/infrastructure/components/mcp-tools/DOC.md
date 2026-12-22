# MCP Tools (component)

Internal building block of the infrastructure domain.

**Source:** `src/beadloom/infrastructure/mcp_tools.py`

---

## Overview

The canonical, single-source-of-truth catalog of MCP tool names. The MCP server
builds full `mcp.Tool` objects (with input schemas) from this catalog, and the
agent-facing docs generator enumerates the same list — so the documented tool
count can never drift from the registered count. Lives in `infrastructure` (the
lowest layer) so both `services` and `onboarding` may depend on it without
violating the layering rules.

### Guarding an existing project

`declared_work` protects earlier write paths. If the declaration is
unreadable, including a failure to construct a built-in YAML value,
the guard treats the path as protected. The same applies when the
file exceeds the size limit. A protected path does not imply
a valid or active workflow. Repair the input through the project owner.

## Public surface

- `MCP_TOOL_CATALOG` — the canonical ordered tuple of `McpToolDoc` entries
  (currently 16 tools, each a `(name, description)` pair).
- `GRAPH_TOOLS` and `WORK_TOOLS` supply the full catalog. A scoped
  session receives only the latter pair. The previous process names are
  rejected before dispatch, including on an unconverted checkout.
- `mcp_tool_names()` returns the ordered names used to generate project
  instructions. No editor discovery is involved.
- `McpToolDoc` — a `NamedTuple` of `(name, description)` for one tool.

## Collaborators

The MCP server (`services/mcp_server.py`) builds full `mcp.Tool` objects (with
input schemas) from this catalog; the onboarding AGENTS.md generator
(`scanner.generate_agents_md`) enumerates the same list. A drift-guard test
pins `mcp_tool_names()` to the live MCP `_TOOLS` registry, so the documented
tool count can never diverge from the registered count.

> Component doc (BDL-051). Public surface verified against `mcp_tools.py`.
