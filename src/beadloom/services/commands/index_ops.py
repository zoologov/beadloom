"""Index lifecycle + graph inspection commands: reindex, doctor, diff, link."""
# beadloom:component=cli-commands

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import click

from beadloom.services.commands._root import (
    _echo_unread_code,
    _warn_missing_parsers,
    announce_instrument,
    main,
)

if TYPE_CHECKING:
    from beadloom.infrastructure.git_activity import GitHistory


# beadloom:domain=reindex
@main.command()
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
@click.option(
    "--docs-dir",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Documentation directory (default: from config.yml or 'docs/').",
)
@click.option(
    "--full",
    is_flag=True,
    default=False,
    help="Force full rebuild (drop all tables and re-create).",
)
def reindex(*, project: Path | None, docs_dir: Path | None, full: bool) -> None:
    """Rebuild the SQLite index from Git sources.

    By default, performs an incremental reindex (only changed files).
    Use --full to force a complete rebuild.
    """
    project_root = project or Path.cwd()

    from beadloom.application.reindex import incremental_reindex
    from beadloom.application.reindex import reindex as do_reindex
    from beadloom.application.reindex.indexing import ReindexConfigError

    run = do_reindex if full else incremental_reindex
    try:
        result = run(project_root, docs_dir=docs_dir)
    except ReindexConfigError as exc:
        raise click.ClickException(str(exc)) from None

    if result.nothing_changed:
        # Nothing changed — show current DB totals instead.
        db_path = project_root / ".beadloom" / "beadloom.db"
        if db_path.exists():
            import sqlite3

            conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
            try:
                counts = {
                    "Nodes": conn.execute("SELECT count(*) FROM nodes").fetchone()[0],
                    "Edges": conn.execute("SELECT count(*) FROM edges").fetchone()[0],
                    "Docs": conn.execute("SELECT count(*) FROM docs").fetchone()[0],
                    "Symbols": conn.execute("SELECT count(*) FROM code_symbols").fetchone()[0],
                }
                click.echo("No changes detected. Index is up to date.")
                for label, count in counts.items():
                    click.echo(f"{label + ':':9s}{count}")
            finally:
                conn.close()
        else:
            click.echo("No changes detected.")
    else:
        click.echo(f"Nodes:   {result.nodes_loaded}")
        click.echo(f"Edges:   {result.edges_loaded}")
        click.echo(f"Docs:    {result.docs_indexed}")
        click.echo(f"Chunks:  {result.chunks_indexed}")
        click.echo(f"Symbols: {result.symbols_indexed}")
        click.echo(f"Imports: {result.imports_indexed}")
        click.echo(f"Rules:   {result.rules_loaded}")
    unread_named = _echo_unread_code(project_root)
    _echo_tests_line(project_root)
    _echo_activity_line(result.activity_history)
    if result.errors:
        click.echo("")
        for err in result.errors:
            click.echo(f"  [ERR] {err}")
    if result.warnings:
        click.echo("")
        for warn in result.warnings:
            click.echo(f"  [warn] {warn}")
    if result.infos:
        click.echo("")
        for info in result.infos:
            click.echo(f"  [info] {info}")

    # Warn about missing language parsers when symbols == 0, unless the unread-code line
    # already named the files no parser read.
    if result.symbols_indexed == 0 and not result.nothing_changed and not unread_named:
        _warn_missing_parsers(project_root)


def _echo_activity_line(history: GitHistory | None) -> None:
    """Say what history activity was measured on, when it is shallow (BDL-078 btkd.9)."""
    from beadloom.infrastructure.git_activity import activity_history_note

    note = activity_history_note(history)
    if note:
        click.echo(f"Activity: {note}")


def _echo_tests_line(project_root: Path) -> None:
    """State the indexed test files and how they were placed (BDL-074 C1)."""
    import sqlite3

    from beadloom.application.reindex.test_index import (
        describe_placements,
        kind_counts,
        placement_counts,
    )

    db_path = project_root / ".beadloom" / "beadloom.db"
    if not db_path.exists():
        return
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        # Both reads answer an index without the test tables with empty counts and raise for
        # every other database error, so a locked index is never a count of zero (S4R Minor 6).
        counts = placement_counts(conn)
        kinds = kind_counts(conn)
    finally:
        conn.close()
    click.echo(f"Tests:   {describe_placements(counts, kinds)}")


# beadloom:domain=doctor
@main.command()
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def doctor(*, project: Path | None) -> None:
    """Run validation checks on the architecture graph.

    Exit codes: 0 = no check reads ERROR, 1 = a check reads ERROR or the index is missing.
    """
    from beadloom.application.doctor import Severity, doctor_summary, run_checks
    from beadloom.infrastructure.db import open_db

    project_root = project or Path.cwd()
    instrument = announce_instrument(project_root)
    db_path = project_root / ".beadloom" / "beadloom.db"

    if not db_path.exists():
        click.echo("Error: database not found. Run `beadloom reindex` first.", err=True)
        sys.exit(1)

    conn = open_db(db_path)
    checks = run_checks(conn, project_root=project_root)
    conn.close()

    icons = {
        Severity.OK: "[ok]",
        Severity.INFO: "[info]",
        Severity.WARNING: "[warn]",
        Severity.ERROR: "[ERR]",
        Severity.NOT_RUN: "[not run]",
    }

    for check in checks:
        icon = icons.get(check.severity, "[?]")
        click.echo(f"  {icon} {check.description}")
    # The line the Gate's doctor step prints, naming what measured it (BDL-UX #374).
    click.echo(instrument.measured(f"Doctor: {doctor_summary(checks)}"))

    # An ERROR row fails the command, the rule the Gate's doctor step applies to the same rows.
    # No row read ERROR before BDL-083 S2e, so the git root above the project root (#325) is
    # the first input this exit moves on.
    if any(check.severity is Severity.ERROR for check in checks):
        sys.exit(1)


# beadloom:domain=graph-diff
@main.command("diff")
@click.option("--since", default="HEAD", help="Git ref to compare against.")
@click.option("--json", "as_json", is_flag=True, help="JSON output.")
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def diff_cmd(*, since: str, as_json: bool, project: Path | None) -> None:
    """Show graph changes since a git ref.

    Compares current graph YAML with state at the given ref (default: HEAD).
    Exit code 0 = no changes, 1 = changes detected.
    """
    from beadloom.graph.diff import compute_diff, diff_to_dict, render_diff

    project_root = project or Path.cwd()
    graph_dir = project_root / ".beadloom" / "_graph"

    if not graph_dir.is_dir():
        click.echo("Error: graph directory not found. Run `beadloom init` first.", err=True)
        sys.exit(1)

    try:
        result = compute_diff(project_root, since=since)
    except ValueError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)

    if as_json:
        click.echo(json.dumps(diff_to_dict(result), ensure_ascii=False, indent=2))
    else:
        from rich.console import Console

        console = Console()
        render_diff(result, console)

    if result.has_changes:
        sys.exit(1)


# beadloom:domain=links
_LINK_LABEL_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"github\.com/.+/pull/"), "github-pr"),
    (re.compile(r"github\.com/.+/issues/"), "github"),
    (re.compile(r"(.*\.atlassian\.net/|jira\.)"), "jira"),
    (re.compile(r"linear\.app/"), "linear"),
]


def _detect_link_label(url: str) -> str:
    """Auto-detect tracker label from URL pattern."""
    for pattern, label in _LINK_LABEL_PATTERNS:
        if pattern.search(url):
            return label
    return "link"


@main.command("link")
@click.argument("ref_id")
@click.argument("url", required=False, default=None)
@click.option("--label", default=None, help="Link label (auto-detected if omitted).")
@click.option("--remove", "remove_url", default=None, help="URL to remove.")
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
def link_graph_url(
    ref_id: str,
    url: str | None,
    *,
    label: str | None,
    remove_url: str | None,
    project: Path | None,
) -> None:
    """Manage external tracker links on graph nodes.

    Add a link: beadloom link AUTH-001 https://github.com/org/repo/issues/42

    List links: beadloom link AUTH-001

    Remove a link: beadloom link AUTH-001 --remove https://github.com/org/repo/issues/42

    The graph is read through
    :func:`~beadloom.onboarding.graph_files.each_graph_file`, which is where the
    skip policy is stated: BDL-069 measured that this body reads the directory
    for NODES, so a file it cannot parse must leave the answer "that node is not
    in the graph" rather than a traceback at whoever ran `beadloom link`.
    """
    from beadloom.infrastructure.atomic_io import write_yaml_atomic
    from beadloom.onboarding.graph_files import each_graph_file

    project_root = project or Path.cwd()
    graph_dir = project_root / ".beadloom" / "_graph"

    if not graph_dir.is_dir():
        click.echo("Error: graph directory not found. Run `beadloom init` first.", err=True)
        sys.exit(1)

    # Find the YAML file containing this ref_id.
    target_file: Path | None = None
    target_data: dict[str, object] | None = None
    node_index: int | None = None

    for yml_path, data in each_graph_file(graph_dir):
        for i, node in enumerate(data.get("nodes") or []):
            if node.get("ref_id") == ref_id:
                target_file = yml_path
                target_data = data
                node_index = i
                break
        if target_file is not None:
            break

    if target_file is None or target_data is None or node_index is None:
        click.echo(f"Error: node '{ref_id}' not found in graph YAML files.", err=True)
        sys.exit(1)

    from typing import cast as _cast

    nodes_list: list[dict[str, object]] = _cast(
        "list[dict[str, object]]", target_data.get("nodes") or []
    )
    node = nodes_list[node_index]
    links: list[dict[str, str]] = _cast("list[dict[str, str]]", node.get("links") or [])

    # List links mode.
    if url is None and remove_url is None:
        if not links:
            click.echo(f"No links for {ref_id}.")
        else:
            for lnk in links:
                click.echo(f"  [{lnk.get('label', 'link')}] {lnk['url']}")
        return

    # Remove mode.
    if remove_url is not None:
        original_len = len(links)
        links = [lnk for lnk in links if lnk["url"] != remove_url]
        if len(links) == original_len:
            click.echo(f"Link not found: {remove_url}")
            return
        node["links"] = links if links else None
        if not links and "links" in node:
            del node["links"]
        write_yaml_atomic(target_file, target_data, default_flow_style=False, sort_keys=False)
        click.echo(f"Removed link from {ref_id}.")
        return

    # Add mode — url is guaranteed non-None at this point.
    assert url is not None
    detected_label = label or _detect_link_label(url)
    # Check for duplicates.
    if any(lnk["url"] == url for lnk in links):
        click.echo(f"Link already exists: {url}")
        return

    links.append({"url": url, "label": detected_label})
    node["links"] = links
    write_yaml_atomic(target_file, target_data, default_flow_style=False, sort_keys=False)
    click.echo(f"Added [{detected_label}] {url} to {ref_id}.")
