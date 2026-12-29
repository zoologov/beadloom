"""Present the common workflow protocol through Click."""
# beadloom:component=cli-commands

from __future__ import annotations

import json
import shlex
from pathlib import Path
from typing import TYPE_CHECKING

import click

from beadloom.application.work.authority import ReadChannel
from beadloom.application.work.catalog import ENTRIES
from beadloom.application.work.inspection import Selection, refusal
from beadloom.application.work.protection import ControlChannel
from beadloom.application.work.protocol import MAX_BODY, dispatch
from beadloom.services.bd_seam.work import read_assignments
from beadloom.services.commands._root import main

if TYPE_CHECKING:
    from collections.abc import Callable


def _inspect(ctx: click.Context, root: Path, selection: Selection) -> dict[str, object]:
    # Only an embedding host can supply a read channel. An invalid binding cannot
    # silently change to the local tracker or an export.
    reader = ctx.find_root().obj.get("work_reader")
    if reader is not None and not isinstance(reader, ReadChannel):
        return refusal("invalid_reader", "The host did not bind a workflow reader.")
    controls = ctx.find_root().obj.get("work_controls")
    if controls is not None and not isinstance(controls, ControlChannel):
        return refusal("invalid_controls", "The host did not supply trusted control probes.")
    if not selection.valid():
        return refusal("invalid_selection", "Supply exactly one request or a valid read selector.")
    if selection.request:
        raw: object = click.get_binary_stream("stdin").read(MAX_BODY + 1)
    else:
        raw = {
            k: v
            for k, v in vars(selection).items()
            if v is not None
            and k != "request"
            and not (k == "entry" and v == "start" and (selection.key or selection.task))
        }
    return dispatch(
        root,
        raw,
        write=selection.request,
        tracker=read_assignments,
        reader=reader,
        controls=controls,
        entry=selection.entry,
        host=ctx.find_root().obj.get("work_host"),
    )


def _confirmed_lines(report: dict[str, object]) -> list[str]:
    """Format the same filtered fields the host released to the JSON caller."""
    lines = [
        f"Work item: {report['key']} (confirmed read, owner {report['owner']})",
        f"Goal: {report['goal']}",
        f"Approval: {report['approval']} · Roadmap: {report['roadmap_outcome']}",
        f"Base: {report['base']}",
        f"Candidate: {report['candidate']}",
    ]
    for field in (
        "acceptance",
        "allowed_paths",
        "constraints",
        "changed_paths",
        "uncommitted_paths",
        "unrelated_paths",
        "issues",
    ):
        values = report[field]
        if isinstance(values, list) and values:
            lines.append(f"{field.replace('_', ' ').title()}: " + ", ".join(map(str, values)))
    decisions = report["decisions"]
    if isinstance(decisions, list):
        for decision in decisions:
            lines.append(
                f"{decision['id']}: {decision['rule']} {decision['reason']} "
                f"({decision['approved_by']}, {decision['source']})"
            )
    point = report["checkpoint"]
    if isinstance(point, dict):
        lines.append(f"Checkpoint {point['number']} · claim {report['claim_version']}")
        if point["offered_to"]:
            lines.append(f"Offered to: {point['offered_to']}")
        for field in ("done", "questions", "blockers"):
            lines.extend(f"  {field.title()}: {v}" for v in point.get(field, []))
    evidence = report["evidence"]
    if isinstance(evidence, list):
        for check in evidence:
            lines.append(
                f"{check['check']}: {check['outcome']} ({check['reference']}) "
                f"{check['command']} · {check['environment']} · {check['scope']}"
            )
            if check["expected"] is not None or check["actual"] is not None:
                lines.append(f"  Expected {check['expected']}, observed {check['actual']}")
            if check["omission_reason"]:
                lines.append(f"  Skipped: {check['omission_reason']}")
    pending = report["pending"]
    if isinstance(pending, dict):
        lines.extend(f"Pending {name}: {reason}" for name, reason in pending.items())
    return lines


def _managed(report: dict[str, object]) -> str:
    """Summarise the scoped result without printing a write ticket to the terminal."""
    outcome = str(report["outcome"])
    if "request_id" in report:
        lines = [f"{report.get('action', 'Request')} · {report['request_id']} · {outcome}"]
    else:
        lines = [f"{report['key']} · {report['role']} · {report['phase']}"]
    for key in (
        "goal",
        "item",
        "item_status",
        "task",
        "owner",
        "version",
        "claim_version",
        "candidate",
        "checkpoint_number",
        "pending_request",
        "reason",
        "message",
    ):
        if report.get(key) is not None:
            lines.append(f"{key.replace('_', ' ').capitalize()}  {report[key]}")
    effects = report.get("effects")
    if isinstance(effects, list):
        lines.extend(f"Effect  {row['destination']}  {row['state']}" for row in effects)
    point = report.get("checkpoint")
    if isinstance(point, dict) and point.get("author"):
        lines.append(f"Checkpoint author  {point['author']}")
    documents = report.get("documents")
    if isinstance(documents, (list, tuple)):
        lines.extend(f"Document  {path}" for path in documents)
    for field in ("document_paths", "record_digests"):
        mapping = report.get(field)
        if isinstance(mapping, dict):
            lines.extend(f"{name}  {value}" for name, value in mapping.items())
    dependencies = report.get("dependencies")
    if isinstance(dependencies, dict):
        lines.extend(
            f"{task} depends on " + ", ".join(ids) for task, ids in dependencies.items() if ids
        )
    for key in (
        "ready",
        "blocked",
        "blockers",
        "rework_findings",
        "required_resolutions",
        "unresolved_issues",
        "missing",
        "next",
    ):
        values = report.get(key)
        if isinstance(values, (list, tuple)) and values:
            lines.append(f"{key.replace('_', ' ').capitalize()}  " + ", ".join(map(str, values)))
    if report.get("guidance"):
        lines.append(str(report["guidance"]))
    for label in ("roles", "purposes"):
        duties = report.get(label)
        if isinstance(duties, dict):
            lines.extend(f"{name}  {text}" for name, text in duties.items())
    sources = report.get("sources")
    if isinstance(sources, dict):
        lines.extend(f"Project guidance  {source}" for source in sources["project"])
        for layer in ("roles", "commands"):
            lines.extend(
                f"{name} sources  " + ", ".join(paths) for name, paths in sources[layer].items()
            )
    tasks = report.get("tasks")
    if isinstance(tasks, dict):
        lines.extend(f"  {role}  {task}" for role, task in tasks.items())
    issues = report.get("issue_records")
    if isinstance(issues, list):
        for issue in issues:
            lines.append(f"Issue {issue['number']}  {issue['path']}")
            for fact in issue["observations"]:
                lines.append(
                    f"  Expected {fact['expected']}, observed {fact['observed']} "
                    f"at {fact['candidate']}"
                )
    reviews = report.get("reviews")
    if isinstance(reviews, list):
        for review in reviews:
            lines.append(
                f"Review  {review['reviewer']}  {review['decision']}  {review['candidate']}"
            )
    for field, name, result in (
        ("protected_checks", "name", "outcome"),
        ("document_checks", "rule", "result"),
    ):
        checks = report.get(field)
        if isinstance(checks, list):
            lines.extend(
                f"{check[name]}  {check[result]}  {check['candidate']}" for check in checks
            )
    commands = report.get("commands")
    if isinstance(commands, dict) and commands:
        lines.extend(f"  {action}  {command}" for action, command in commands.items())
        lines.append("Repeat this inspection with --json to obtain scoped request templates.")
    return "\n".join(lines)


def _render(report: dict[str, object]) -> str:
    lines = []
    if report.get("request_id") or report.get("trust") == "managed":
        return _managed(report)
    if "controls" in report:
        lines.append(f"Project: {report['project'] or 'unbound'} (read-only)")
        lines.append(f"Planning root: {report['root']}")
        controls = report["controls"]
        if isinstance(controls, dict):
            lines.append("Controls: " + ", ".join(f"{k} {v}" for k, v in controls.items()))
    if report.get("message"):
        lines.append(f"{report['reason']}: {report['message']}")
    if report.get("purpose"):
        lines.append(str(report["purpose"]))
    purposes = report.get("purposes")
    if isinstance(purposes, dict):
        lines.extend(f"  beadloom flow {name}  {text}" for name, text in purposes.items())
    if report.get("guidance"):
        lines.append(str(report["guidance"]))
    if report.get("tasks"):
        if report["ownership_verified"]:
            lines.extend(_confirmed_lines(report))
        else:
            lines.append(f"Work item: {report['key']} (ownership unverified)")
        if report.get("task"):
            lines.append(f"Task: {report['task']}  {report['role']}  {report['status']}")
        if report.get("active_row"):
            lines.append(f"Progress row: {report['active_row']}")
        graph = report.get("graph")
        if isinstance(graph, dict):
            lines.append(f"Graph references: {graph['status']}")
            if graph.get("unresolved"):
                lines.append("Unresolved: " + ", ".join(graph["unresolved"]))
        for field in ("tasks", "refs", "blockers"):
            values = report.get(field)
            if isinstance(values, list) and values:
                lines.append(f"{field.title()}: " + ", ".join(values))
    documents = report.get("documents")
    if report.get("content"):
        lines.append(str(report["content"]))
    elif isinstance(documents, list) and report.get("tasks"):
        lines.extend(f"Specification: {doc['path']} ({doc['digest']})" for doc in documents)
    elif isinstance(documents, list):
        lines.append("Documents: " + ", ".join(documents))
        lines.append("Preview: beadloom flow templates --document <name>")
    missing = report.get("missing")
    if isinstance(missing, list) and missing:
        lines.append("Required: " + ", ".join(missing))
    impact = report.get("impact_argv")
    if isinstance(impact, list):
        lines.append("Inspect: " + shlex.join(impact))
    steps = report.get("next")
    if isinstance(steps, list):
        lines.extend(f"Next: {step}" for step in steps)
    return "\n".join(lines)


def _emit(report: dict[str, object], *, as_json: bool) -> None:
    click.echo(
        json.dumps(report, ensure_ascii=False).encode("utf-8") if as_json else _render(report)
    )
    if report["outcome"] != "ok":
        raise click.exceptions.Exit(
            1 if report["outcome"] in ("refused", "conflict", "partial") else 2
        )


_PROJECT = click.Path(exists=True, file_okay=False, path_type=Path)


@main.group("flow", invoke_without_command=True)
@click.option("--project", type=_PROJECT, help="Project root. Defaults to the current directory.")
@click.option("--json", "as_json", is_flag=True, help="Return the workflow protocol as JSON.")
@click.option("--key", help="Inspect a work item by key.")
@click.option("--task", help="Inspect an assignment by tracker ID.")
@click.pass_context
def flow(
    ctx: click.Context, project: Path | None, as_json: bool, key: str | None, task: str | None
) -> None:
    """Inspect work or send one guarded transition to the bound host."""
    if ctx.invoked_subcommand:
        if key is not None or task is not None:
            _emit(
                refusal("invalid_selection", "Supply selectors after the command name."),
                as_json=as_json,
            )
        return
    root = (project or Path.cwd()).resolve()
    selection = Selection(key=key, task=task)
    _emit(_inspect(ctx, root, selection), as_json=as_json)


def _command(name: str) -> click.Command:
    entry = ENTRIES[name]

    @click.option("--project", type=_PROJECT, help="Project root.")
    @click.option("--json", "as_json", is_flag=True, help="Return JSON without prompting.")
    @click.pass_context
    def invoke(
        ctx: click.Context,
        project: Path | None,
        as_json: bool,
        key: str | None = None,
        task: str | None = None,
        target: str | None = None,
        document: str | None = None,
        request: str | None = None,
    ) -> None:
        parent = ctx.parent.params if ctx.parent else {}
        output_json = as_json or bool(parent.get("as_json"))
        if project is not None and parent.get("project") is not None:
            _emit(refusal("invalid_selection", "Supply --project only once."), as_json=output_json)
        root = (project or parent.get("project") or Path.cwd()).resolve()
        selection = Selection(name, key, task, target, document, request is not None)
        _emit(_inspect(ctx, root, selection), as_json=output_json)

    callback: Callable[..., None] = invoke
    for option in entry.selectors:
        callback = click.option(f"--{option}", help=f"Work {option}.")(callback)
    if entry.actions:
        callback = click.option(
            "--request", type=click.Choice(["-"]), help="Request a managed transition on stdin."
        )(callback)
    if name == "templates":
        callback = click.option("--document", help="Name of the template to preview.")(callback)
    return click.command(name=name, help=entry.purpose)(callback)


for _name in ENTRIES:
    flow.add_command(_command(_name))
