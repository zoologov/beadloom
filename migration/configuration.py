"""Remove only known settings. Keep unrelated YAML blocks, comments and human entries."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

import yaml

from beadloom.onboarding.scanner.agents_md import _RULES_ADAPTER_TEMPLATE

from .storage import MigrationError

if TYPE_CHECKING:
    from pathlib import Path


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    if len(dict(pairs)) != len(pairs):
        raise MigrationError("duplicate_field")
    return dict(pairs)


def retire_client(path: Path) -> bytes | None:
    content = path.read_bytes()
    if path.name.endswith("rules"):
        if content == _RULES_ADAPTER_TEMPLATE.encode():
            return None
        if b".beadloom/AGENTS.md" in content:
            raise MigrationError("unverified_client_addition")
        return content
    obj = json.loads(content, object_pairs_hook=_pairs)
    if not isinstance(obj, dict) or not isinstance(obj.get("mcpServers", {}), dict):
        raise MigrationError("invalid_mcp_configuration")
    servers = obj.get("mcpServers", {})
    if "beadloom" not in servers:
        return content
    if servers["beadloom"] != {"command": "beadloom", "args": ["mcp-serve"]}:
        raise MigrationError("unverified_mcp_entry")
    del servers["beadloom"]
    if not servers:
        del obj["mcpServers"]
    return (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode() if obj else None


def _comment_lines(text: str) -> set[int]:
    """Exclude hashes inside YAML strings, never an actual comment on a changed line."""
    from yaml.tokens import ScalarToken

    masked = list(text)
    for token in yaml.scan(text, Loader=yaml.SafeLoader):
        if isinstance(token, ScalarToken) and token.style in ("'", '"', None):
            for pos in range(token.start_mark.index, token.end_mark.index):
                if masked[pos] == "#":
                    masked[pos] = " "
    return {i for i, line in enumerate("".join(masked).splitlines()) if "#" in line}


def update_yaml(before: str, desired: dict[str, Any]) -> bytes:
    """Replace changed top-level fields only. An ambiguous edit needs a reviewed input."""
    if not before:
        return yaml.safe_dump(desired, allow_unicode=True, sort_keys=False).encode()
    original = yaml.safe_load(before)
    node = yaml.compose(before, Loader=yaml.SafeLoader)
    if not isinstance(node, yaml.MappingNode):
        raise MigrationError("ambiguous_configuration")
    if original == desired:
        return before.encode()
    comments = _comment_lines(before)
    if node.flow_style:
        if comments:
            raise MigrationError("review_inline_configuration")
        rendered = yaml.safe_dump(desired, allow_unicode=True, sort_keys=False)
        if yaml.safe_load(rendered) != desired:
            raise MigrationError("configuration_mismatch")
        return rendered.encode()
    lines = before.splitlines(keepends=True)
    for key, value in reversed(node.value):
        k = key.value
        if k in desired and original[k] == desired[k]:
            continue
        begin = key.start_mark.line
        mark = value.end_mark
        if value.start_mark.index < key.start_mark.index:
            # compose() returns the anchor node for a value alias. Locate the
            # actual token to avoid editing the anchor or leaving a second key.
            from yaml.tokens import AliasToken

            alias = next(
                (
                    t
                    for t in yaml.scan(before, Loader=yaml.SafeLoader)
                    if isinstance(t, AliasToken) and t.start_mark.index >= key.end_mark.index
                ),
                None,
            )
            if alias is None:
                raise MigrationError("ambiguous_configuration")
            mark = alias.end_mark
        end = mark.line + int(mark.column > 0)
        while end > begin + 1 and (
            not lines[end - 1].strip() or lines[end - 1].lstrip().startswith("#")
        ):
            end -= 1
        if not comments.isdisjoint(range(begin, end)):
            raise MigrationError("review_inline_configuration")
        replacement = (
            yaml.safe_dump({k: desired[k]}, sort_keys=False, allow_unicode=True)
            if k in desired
            else ""
        )
        # Keep the document a mapping even after its last setting is retired.
        if not desired and key is node.value[0][0]:
            replacement = "{}\n"
        lines[begin:end] = [replacement]
    result = "".join(lines)
    added = {k: v for k, v in desired.items() if k not in original}
    if added:
        result = (
            result.rstrip("\n") + "\n" + yaml.safe_dump(added, sort_keys=False, allow_unicode=True)
        )
    if yaml.safe_load(result) != desired:
        raise MigrationError("configuration_mismatch")
    return result.encode()


def guide(source: Path) -> bytes:
    """Replace the exact previous generated table only, never a user's custom section."""
    from beadloom.onboarding.scanner.agents_md import build_agents_md_content

    before = (source / ".beadloom/AGENTS.md").read_text(encoding="utf-8")
    target = build_agents_md_content(source)
    if before == target:
        return before.encode()
    previous = (
        "| `task_init` | Scaffold a work item: docs folder + 4-role bead DAG |\n"
        "| `bead_context` | One payload: ctx + why + doc excerpt + active rules |\n"
        "| `complete_bead` | Refusing gate: run beadloom ci (+tests); close only on PASS |\n"
        "| `checkpoint` | bd comment + timestamped ACTIVE.md progress note |\n"
    )
    pair = "".join(
        line
        for line in target.splitlines(keepends=True)
        if line.startswith(("| `work_inspect` |", "| `work_apply` |"))
    )
    if before.count(previous) != 1 or not pair or before.replace(previous, pair) != target:
        raise MigrationError("unverified_instruction_change")
    return target.encode()
