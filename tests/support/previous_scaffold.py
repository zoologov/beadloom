"""Former scaffold from 2f71bfa4 for pre-conversion fixtures only.

Invoke only with an explicit disposable project. This command is absent
from the distribution and is never registered on Beadloom's CLI. Tests
of the installed surface use services.cli.main directly.
"""

from __future__ import annotations

from pathlib import Path

import click

from beadloom.services.commands.setup import _echo_scaffold_findings


@click.command("previous-scaffold")
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    required=True,
    help="Project root (default: current directory).",
)
@click.option(
    "--force",
    is_flag=True,
    default=False,
    help=(
        "Overwrite hand-edited scaffolded flow files (default: preserve them). "
        "Applies to every artifact this command writes: the role adapters, the "
        "slash commands and CLAUDE.md."
    ),
)
@click.option(
    "--tool",
    "tools",
    multiple=True,
    type=click.Choice(["claude", "cursor"]),
    help="Tool adapter set(s) to generate (repeatable). Default: flow.yml or claude.",
)
@click.option(
    "--architecture",
    "architecture",
    type=click.Choice(["ddd", "fsd"]),
    default=None,
    help="Architecture methodology overlay. Default: flow.yml or ddd.",
)
@click.option(
    "--stack",
    "stack",
    default=None,
    help=(
        "Comma-separated stack overlays "
        "(python,fastapi,javascript,typescript,vuejs). Default: flow.yml or "
        "auto-detected."
    ),
)
def previous_scaffold(
    *,
    project: Path | None,
    force: bool,
    tools: tuple[str, ...],
    architecture: str | None,
    stack: str | None,
) -> None:
    """Scaffold Beadloom's proven multi-agent dev flow into this repo (BDL-048/052).

    In the setup-* family (alongside setup-rules / setup-mcp). Composes the role
    subagents from CORE + the selected architecture overlay (``ddd``/``fsd``) +
    the selected stack overlays, then writes the per-tool adapter set(s) — for
    ``claude`` to ``.claude/agents/*`` (+ ``.claude/commands/*`` + a per-project
    ``.claude/CLAUDE.md``), for ``cursor`` to ``.cursor/agents/*`` plus the same
    core and the four commands as ``alwaysApply`` rules under ``.cursor/rules/``
    (BDL-UX #356). Selection comes from ``.beadloom/flow.yml`` (or the
    ``--tool``/``--architecture``/``--stack`` flags, which override it; defaults
    are ``claude`` / ``ddd`` / auto-detected stack). A drift-guard test keeps
    every generated adapter byte-identical to its composition.

    ONE POLICY FOR EVERY ARTIFACT IT WRITES. A body the flow manifest cannot
    prove Beadloom wrote — a role adapter, a slash command or ``CLAUDE.md`` —
    is left exactly as it is and reported with the project-layer file the edit
    belongs in. Everything Beadloom did write is recomposed, so an upgrade
    lands. ``--force`` is the one door that adopts the composed body over a hand
    edit. Until BDL-068 `.67` the role adapters were the exception and were
    recomposed over silently (BDL-UX #191).
    """
    from beadloom.application.guards.checks import GUARD_NAMES
    from beadloom.onboarding.agentic_flow_setup import scaffold
    from beadloom.onboarding.config_sync import declined_adapter_rewrites
    from beadloom.onboarding.flow_config import FlowConfigError, resolve_flow_config
    from beadloom.onboarding.guard_hooks import scaffold_guard_hooks
    from beadloom.onboarding.ignore_block import ensure_ignore_block
    from beadloom.onboarding.role_adapters import generate_adapters

    project_root = project or Path.cwd()
    stack_tuple = (
        tuple(s.strip() for s in stack.split(",") if s.strip()) if stack is not None else ()
    )
    try:
        config = resolve_flow_config(
            project_root,
            tools=tools,
            architecture=architecture,
            stack=stack_tuple,
        )
    except FlowConfigError as exc:
        raise click.ClickException(str(exc)) from exc

    click.echo(
        f"Composing roles: architecture={config.architecture}, "
        f"stack={','.join(config.stack)}, tools={','.join(config.tools)}"
    )
    # ONE POLICY FOR ALL THREE ARTIFACT KINDS (BDL-UX #191). A body Beadloom
    # cannot prove it wrote is left alone and reported, exactly as the commands
    # and CLAUDE.md already were; `--force` is the one explicit door, which is
    # what its own help has promised since it shipped. The declined set is the
    # one `config-check --fix` reads, so the sentence the check prints about a
    # file and the decision this command takes about it cannot disagree.
    declined = () if force else declined_adapter_rewrites(project_root)
    adapters = generate_adapters(
        config, project_root, preserve=frozenset(entry.file for entry in declined)
    )
    for tool, files in adapters.agents.items():
        for rel in files:
            click.echo(f"Wrote {rel} ({tool})")
    for rel in adapters.extra:
        click.echo(f"Wrote {rel}")
    for rel in adapters.preserved:
        click.echo(f"Skipped {rel} (hand-edited)")

    result = scaffold(project_root, force=force, include_agents=False, config=config)

    if result.flow_config_written is not None:
        click.echo(
            f"Wrote {result.flow_config_written.relative_to(project_root)} "
            "(the selection above, recorded; yours to edit, never rewritten)"
        )
    for name in result.commands_written:
        click.echo(f"Wrote .claude/commands/{name}.md")
    for name in result.commands_skipped:
        click.echo(f"Skipped .claude/commands/{name}.md (hand-edited)")
    if result.claude_md is not None:
        relpath = result.claude_md.relative_to(project_root)
        verb = "Skipped" if result.claude_md_skipped else "Wrote"
        suffix = " (hand-edited)" if result.claude_md_skipped else ""
        click.echo(f"{verb} {relpath}{suffix}")
    for rel in result.cursor_rules_written:
        click.echo(f"Wrote {rel} (cursor)")
    for rel in result.cursor_rules_skipped:
        click.echo(f"Skipped {rel} (hand-edited)")
    _echo_scaffold_findings(result, declined)

    # The guard hook adapter: the harness binding for the tool-agnostic
    # `beadloom guard` primitive. The names come from the registry, so a guard
    # shipped by a later release is wired by re-running this command.
    # Same whole-working-set call `init` makes, repeated here for a project that was
    # initialised by a Beadloom older than the block: the guards' firing record is one
    # entry in that set, not a special case owned by the guard scaffolder.
    ignore = ensure_ignore_block(project_root)
    if ignore.added:
        click.echo(
            f"Wrote .gitignore ({len(ignore.added)} generated path(s); "
            "yours to edit, never rewritten)"
        )

    hooks = scaffold_guard_hooks(project_root, guard_names=GUARD_NAMES)
    if hooks.script is not None:
        click.echo(f"Wrote {hooks.script.relative_to(project_root)} (guard hook adapter)")
    for name in hooks.guards_registered:
        click.echo(f"Registered guard hook: {name}")
    if hooks.settings_skipped_reason:
        click.echo(f"Skipped guard-hook registration: {hooks.settings_skipped_reason}")

    click.echo(
        "\nHonest boundary: the coordinator + Agent-spawn are Claude-Code-native "
        "(orchestration stays in the harness). The Beadloom MCP process-tools are "
        "the deterministic, tool-agnostic substrate the flow calls — MCP serves "
        "tools, not orchestration. The single source of TRUE enforcement remains "
        "`beadloom ci` in CI (lint/sync-check/config-check/doctor); the in-flow "
        "gates are advisory-strong, not a substitute for CI."
    )
    click.echo(
        "Next: 1) `beadloom config-check` keeps the scaffolded flow + CLAUDE.md "
        "auto-regions honest, 2) `beadloom setup-mcp` wires the process-tools for "
        "your IDE, 3) start work with `/task-init` then `/coordinator`."
    )
