"""Tests guarding the BDL-059 S4 decomposition outcome (behavior-preserving).

S4 split the ``services/cli.py`` monolith into cohesive command modules under
``services/commands/`` and moved the ``status`` command's data-gathering down to
``application/status.py``. These tests pin the externally observable contract:

1. ``TestCliSurfaceStability`` — the console-script entry ``main`` and every
   private helper imported from ``beadloom.services.cli`` still resolve via the
   OLD import path; the full command set is unchanged.
2. ``TestGoldenHelp`` — golden ``--help`` text for representative commands is
   byte-stable across the split (command name + usage + options preserved).
3. ``TestStatusLogicLayering`` — the status read-side lives in the application
   layer and returns the same figures the command renders.
"""

from __future__ import annotations

import sqlite3
from typing import TYPE_CHECKING

import click
import pytest
from click.testing import CliRunner

from beadloom.services.cli import (
    _bd_statuses_from_list,
    _detect_link_label,
    _format_gate_github,
    _format_markdown,
    _has_active_table,
    _jsonl_is_tracked,
    _parse_fail_on,
    _query_bd_statuses,
    main,
)

if TYPE_CHECKING:
    from pathlib import Path

# The complete, ordered command set the CLI exposes (the S4 split must not add,
# drop, or rename any command — registration is behavior-preserving). A LATER
# slice may add one, and then this literal moves with it: `impact` joined in
# BDL-068 `.2`.
EXPECTED_COMMANDS = {
    "active-sync",
    # BDL-068 S5, `beadloom-0mdo.51`: the derived `bd` call-site population.
    # CONTEXT Q4 answers an External `bd` finding by deriving our own call
    # sites and stating what each assumes, never by a wrapper.
    "bd-calls",
    # BDL-068 S1.4: reads a work item's `## Axes` section back, so a bead's
    # `refs:` is generated from the document rather than written beside it.
    "axes",
    # BDL-068 S1.6: the third command of the `## Axes` family — the section
    # `impact` renders and `axes` reads back is what this one judges a commit against.
    "scope-check",
    "ci",
    # BDL-068 S6, `beadloom-0mdo.37` (BDL-UX #235, #243): the clean room a bead
    # measures in, derived from that bead and created rather than entered.
    "clean-room",
    "config-check",
    "ctx",
    "flow",
    # BDL-083 S2g, `beadloom-89gm` (BDL-UX #354): the pre-push hook's check that a push
    # does not land an export holding the slot for a bead it carries.
    "landing-check",
    "diff",
    "docs",
    "doctor",
    "export",
    "federate",
    "graph",
    "guard",
    "impact",
    "init",
    "install-hooks",
    # BDL-068 S6, `beadloom-0mdo.66` (BDL-UX #187, #211, #253 and the two of
    # 2026-09-09): the issue log's numbers, allocated by an exclusive create
    # rather than read off the end of a shared file.
    "issue-number",
    "link",
    "lint",
    "mcp-serve",
    # BDL-068 S3.1: the score a mutation run produced over the declared scope —
    # the half `mutation-scope` shipped without, which is why a claimed mutation
    # check was indistinguishable from a performed one.
    "mutation",
    "prime",
    "reindex",
    "review-brief",
    # BDL-068 S3.2: the rooms this project declares, the one a run is in, and the
    # ones it did not enter — so a completion checklist can name rooms without
    # spelling a list that goes stale the first time a leg changes.
    "rooms",
    "search",
    "setup-ai-techwriter",
    "setup-branch-protection",
    "snapshot",
    "status",
    "sync-check",
    "sync-update",
    "tui",
    # BDL-068 S4 (BDL-UX #231): the files this project declares type-checked, so
    # the commit gate scopes its type check to the surface the project claims
    # rather than to everything staged.
    "typed-surface",
    "ui",
    # BDL-069 S3 (BDL-UX #281): every place this project states its own version,
    # what checks each, and the places checked by nothing -- the union four
    # individually correct instruments left unnamed while cutting 4.0.0.
    "version-surface",
    "watch",
    "waves",
    "why",
}


class TestCliSurfaceStability:
    """Public + private CLI surface still imports from ``beadloom.services.cli``."""

    def test_full_command_set_preserved(self) -> None:
        assert set(main.commands) == EXPECTED_COMMANDS

    def test_private_helpers_still_importable(self) -> None:
        # All are callables re-exported from the registration shell.
        for fn in (
            _bd_statuses_from_list,
            _detect_link_label,
            _format_gate_github,
            _format_markdown,
            _has_active_table,
            _jsonl_is_tracked,
            _parse_fail_on,
            _query_bd_statuses,
        ):
            assert callable(fn)

    def test_console_script_entry_is_main(self) -> None:
        # The pyproject console-script ``beadloom.services.cli:main`` resolves.
        import importlib

        module = importlib.import_module("beadloom.services.cli")
        assert module.main is main

    def test_workflow_subgroup_commands(self) -> None:
        group = main.commands["flow"]
        assert isinstance(group, click.Group)
        assert set(group.commands) == set(_SUBGROUPS["flow"])

    def test_docs_subgroup_commands(self) -> None:
        assert set(main.commands["docs"].commands) == {  # type: ignore[attr-defined]
            "generate",
            "polish",
            "site",
            "audit",
            "quality",
            "spaces",
        }

    def test_snapshot_subgroup_commands(self) -> None:
        assert set(main.commands["snapshot"].commands) == {  # type: ignore[attr-defined]
            "save",
            "list",
            "compare",
        }


class TestGoldenHelp:
    """Golden ``--help`` for representative commands across the cohesive groups."""

    def _help(self, *args: str) -> str:
        result = CliRunner().invoke(main, [*args, "--help"])
        assert result.exit_code == 0, result.output
        return result.output

    def test_status_help(self) -> None:
        out = self._help("status")
        assert "Show project index statistics with health trends." in out
        assert "--debt-report" in out
        assert "--fail-if" in out
        assert "--category" in out

    def test_ci_help(self) -> None:
        out = self._help("ci")
        assert "Run the unified CI gate" in out
        assert "--hub" in out
        assert "--fail-on" in out

    def test_ci_help_points_at_the_verdict_rather_than_copying_the_step_list(self) -> None:
        # The copy "reindex -> lint -> sync-check -> config-check -> federate" went
        # stale as steps were added (BDL-083 S1R pass 3); the verdict names every step
        # that ran, so the help points there instead of keeping a second list.
        out = self._help("ci")
        assert " -> " not in out
        assert "the verdict names every step" in " ".join(out.split())

    def test_sync_check_help(self) -> None:
        out = self._help("sync-check")
        assert "Check doc-code synchronization status." in out
        assert "--porcelain" in out
        assert "--since" in out

    def test_ctx_help(self) -> None:
        out = self._help("ctx")
        assert "Get context bundle for one or more ref_ids." in out
        assert "--depth" in out

    def test_link_help(self) -> None:
        out = self._help("link")
        assert "Manage external tracker links on graph nodes." in out


# Every command + documented subcommand, so the parametrized --help stability
# test below exercises the WHOLE registered surface (not just the 5 spot-checks
# above). A command whose module failed to wire up cleanly after the S4 split
# fails its --help render here even if it still appears in ``main.commands``.
_SUBGROUPS = {
    "docs": ("generate", "polish", "site", "audit", "quality"),
    "flow": ("task-init", "coordinator", "checkpoint", "templates"),
    "snapshot": ("save", "list", "compare"),
}
_ALL_HELP_INVOCATIONS = sorted(
    [(cmd,) for cmd in EXPECTED_COMMANDS]
    + [(group, sub) for group, subs in _SUBGROUPS.items() for sub in subs]
)


class TestEveryCommandHelpStable:
    """Each command's (and subcommand's) ``--help`` renders cleanly (exit 0)."""

    @pytest.mark.parametrize(
        "invocation", _ALL_HELP_INVOCATIONS, ids=lambda inv: " ".join(inv)
    )
    def test_help_renders_for_every_command(
        self, invocation: tuple[str, ...]
    ) -> None:
        result = CliRunner().invoke(main, [*invocation, "--help"])
        assert result.exit_code == 0, result.output
        # A rendered Click help always carries a Usage line naming the command.
        assert "Usage:" in result.output
        assert invocation[-1] in result.output


class TestStatusLogicLayering:
    """The status read-side lives in the application layer (logic moved down)."""

    def test_gather_status_in_application_layer(self) -> None:
        from beadloom.application import status as status_mod

        assert hasattr(status_mod, "gather_status")
        assert hasattr(status_mod, "compute_context_metrics")
        assert hasattr(status_mod, "StatusData")

    def test_gather_status_reads_counts(self, tmp_path: Path) -> None:
        from beadloom.application.status import gather_status
        from beadloom.infrastructure.db import create_schema

        conn = sqlite3.connect(":memory:")
        conn.row_factory = sqlite3.Row
        create_schema(conn)
        conn.execute(
            "INSERT INTO nodes (ref_id, kind, summary) VALUES ('a', 'domain', 'x')"
        )
        conn.commit()

        data = gather_status(conn, tmp_path)  # a named root, not the cwd (BDL-074 A1)
        assert data.nodes_count == 1
        assert data.coverage_pct == 0.0
        conn.close()
