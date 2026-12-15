"""The `## Axes` family: derive a work item's axes, read them back, judge a commit.

Three commands over one subject. `impact` derives what a change touches from the
source and renders the section; `axes` reads a section back and generates the
bead's `refs:` from it; `scope-check` compares the paths a commit stages against
the section the work item declared. One document, written by the first, read by
the second and enforced by the third.
"""
# beadloom:component=cli-commands

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import click

from beadloom.services.commands._root import announce_instrument, main

if TYPE_CHECKING:
    from beadloom.application.declared_scope import ScopeRun


@main.command()
@click.argument("target")
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root, which supplies the boundary (default: current directory).",
)
@click.option(
    "--root",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Source tree to derive over (default: derived from the target).",
)
@click.option("--json", "as_json", is_flag=True, help="JSON output.")
@click.option(
    "--section",
    "as_section",
    is_flag=True,
    help="Render the answer as the `## Axes` section a work item's document carries.",
)
def impact(
    target: str,
    *,
    project: Path | None,
    root: Path | None,
    as_json: bool,
    as_section: bool,
) -> None:
    """Who else writes this, who else calls it, and how many branches it has.

    TARGET is a path or a symbol name. The seed the answer is computed over is
    DERIVED from it and named in the output, together with the rule that derived
    it: the same derivation reports two writers under one seed and none under
    another, so an answer that does not say what it was seeded with cannot be
    checked. A target no rule finds a sink for is reported as unresolved rather
    than answered over an empty set.
    """
    from beadloom.application.impact import (
        NoSuchTargetError,
        answer_to_dict,
        impact_of,
        render_impact,
    )

    project_root = project or Path.cwd()
    try:
        answer = impact_of(target, project_root=project_root, root=root)
    except NoSuchTargetError as exc:
        click.echo(f"Error: {exc}", err=True)
        sys.exit(1)

    if as_json:
        click.echo(json.dumps(answer_to_dict(answer), ensure_ascii=False, indent=2))
    elif as_section:
        from beadloom.application.impact.section import render_axes_section

        click.echo(render_axes_section(answer))
    else:
        click.echo(render_impact(answer))


@main.command()
@click.argument(
    "document", type=click.Path(exists=True, dir_okay=False, path_type=Path)
)
@click.option(
    "--refs",
    "as_refs",
    is_flag=True,
    help=(
        "Print only the `refs:` line, generated from the rows kept in scope. "
        "The unit is the WORK ITEM, so this is the ceiling for every bead of it "
        "and not any one bead's scope."
    ),
)
@click.option("--json", "as_json", is_flag=True, help="JSON output.")
def axes(*, document: Path, as_refs: bool, as_json: bool) -> None:
    """Read a work item's `## Axes` section back: what it declares, and its refs.

    DOCUMENT is a BRIEF or an RFC. The section records the derivation's output
    and the person's scope decision; this reads it back, so a bead's `refs:` is
    GENERATED from the document rather than written beside it. Two authored
    homes for one fact are two things that can disagree, which is the class this
    epic exists to remove.

    THE UNIT IS THE WORK ITEM, and `--refs` renders one line for the whole of
    it. A work item's axes are the UNION of its slices'; a bead's scope is a
    SUBSET chosen for that bead, derived with `beadloom impact` over the files
    that bead changes. Giving every bead this line would make every pair share a
    node and collapse every wave to a wave of one (BDL-UX #245), so it is the
    CEILING a bead's own scope sits inside and never that scope itself.
    """
    from beadloom.doc_sync.axes_section import read_axes_section, refs_line

    section = read_axes_section(document.read_text(encoding="utf-8"))
    if section is None:
        click.echo(
            f"Error: {document} carries no `## Axes` section — run "
            f"`beadloom impact <path|symbol> --section` and record its answer there",
            err=True,
        )
        sys.exit(1)

    if as_json:
        click.echo(
            json.dumps(
                {
                    "seed": section.seed,
                    "derived_by": section.derived_by,
                    "unresolved": section.unresolved,
                    "refs": [axis.node for axis in section.kept if axis.node],
                    "axes": [
                        {
                            "axis": axis.axis,
                            "node": axis.node,
                            "sites": axis.sites,
                            "in_scope": axis.in_scope,
                            "why": axis.why,
                            "line": axis.line,
                        }
                        for axis in section.axes
                    ],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return
    if as_refs:
        click.echo(refs_line(section))
        return

    click.echo(f"Seed: {section.seed or 'NOT STATED'}")
    click.echo(f"Unresolved: {section.unresolved or 'NOT STATED'}")
    click.echo("")
    for axis in section.axes:
        decision = {True: "in", False: "out", None: "UNDECIDED"}[axis.in_scope]
        click.echo(f"  [{decision}] {axis.axis} — {axis.node or '—'}: {axis.sites}")
    click.echo("")
    click.echo(refs_line(section))


#: What a bare ``--base`` stands for: the base derived by the rule, not one named.
_DERIVED_BASE = ""


@main.command(name="scope-check")
@click.option(
    "--project",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Project root (default: current directory).",
)
@click.option(
    "--since",
    default=None,
    metavar="REF",
    help="Judge every path this branch changes against REF, not only the staged ones.",
)
@click.option(
    "--base",
    is_flag=False,
    flag_value=_DERIVED_BASE,
    default=None,
    metavar="[REF]",
    help=(
        "Judge the branch, not the staged paths: against REF, or without one against "
        "the merge-base with the branch it was cut from, else the trunk."
    ),
)
@click.option(
    "--branch",
    default=None,
    help="Name the work item's branch instead of reading the checked-out one.",
)
@click.option(
    "--porcelain", is_flag=True, help="One finding per line, for a hook to read."
)
@click.option("--json", "as_json", is_flag=True, help="JSON output.")
def scope_check(
    *,
    project: Path | None,
    since: str | None,
    base: str | None,
    branch: str | None,
    porcelain: bool,
    as_json: bool,
) -> None:
    """Does this commit stay inside the axes its work item declared?

    The work item is the one the checked-out branch names, and its `## Axes`
    section is the scope a human approved. A bead may narrow freely inside it; a
    commit that LEAVES it means the approval no longer covers the change, which
    is the re-plan trigger. Exit code 2 when a path falls outside, 0 otherwise —
    and a run that could not find a branch, a work item, an index or a section
    says so rather than reporting a clean sheet.

    `--base` judges the branch instead of the staged paths, against the
    merge-base with the branch it was cut from (the trunk when there is none), or
    against the REF it names; the header prints the base and how many files it
    attributed to the parent branch. In CI the branch comes from the pull or merge
    request (`GITHUB_HEAD_REF`, `CI_MERGE_REQUEST_SOURCE_BRANCH_NAME`).
    """
    from beadloom.application.declared_scope import VERDICT_MARKER
    from beadloom.application.declared_scope import scope_check as run_scope_check
    from beadloom.application.scope_base import scope_base

    root = project or Path.cwd()
    instrument = announce_instrument(root)
    # `--since REF` is `--base REF` under its older name; neither judges the staged index.
    judged_against = (
        None
        if since is None and base is None
        else scope_base(root, explicit=since or base or None, branch=branch)
    )
    run = run_scope_check(root, branch=branch, base=judged_against)

    if as_json:
        payload = {**_scope_payload(run), "instrument": instrument.payload()}
        click.echo(json.dumps(payload, ensure_ascii=False, indent=2))
    elif porcelain:
        # The verdict leads, on STDOUT, whether or not anything fell outside.
        # It used to be a `NOT CHECKED` line on stderr, and the pre-commit hook
        # reads this command as `2>/dev/null`: a run that found nothing outside
        # and a run that could attribute no work item were both the empty string
        # there, so the gate printed the same nothing for both and an
        # unattributable commit read as clean. One stream, one statement, and a
        # marker the reader splits on.
        click.echo(f"{VERDICT_MARKER}{instrument.measured(run.describe())}")
        for finding in run.verdict.findings:
            click.echo(f"{finding.path}:{finding.line}\t{finding.check}\t{finding.excerpt}")
    else:
        click.echo(instrument.measured(run.describe()))
        for finding in run.verdict.findings:
            click.echo("")
            click.echo(f"  {finding.path}: {finding.excerpt}")
            click.echo(f"    why: {finding.why}")
            click.echo(f"    fix: {finding.remediation}")

    if run.verdict.findings:
        sys.exit(2)


def _scope_payload(run: ScopeRun) -> dict[str, object]:
    """The run as JSON: the verdict, the population, and the reason for neither."""
    return {
        "checked": run.checked,
        "reason": run.reason,
        "work_item": run.work_item,
        "document": run.document,
        "scope": run.scope,
        "base": run.base.payload() if run.base is not None else None,
        "judged": run.verdict.judged,
        "unowned": run.verdict.unowned,
        "undecided": run.verdict.undecided,
        "axes_read": {
            "tables": run.verdict.tables,
            "rows": run.verdict.rows,
            "approved": run.verdict.approved,
        },
        "findings": [
            {
                "check": finding.check,
                "path": finding.path,
                "excerpt": finding.excerpt,
                "why": finding.why,
                "remediation": finding.remediation,
            }
            for finding in run.verdict.findings
        ],
    }
