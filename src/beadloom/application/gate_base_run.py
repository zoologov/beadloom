# beadloom:domain=application
# beadloom:feature=ci-gate
"""The findings the Gate's steps produce over the commit a branch's work starts from.

**The defect this serves (BDL-083 S4, BDL-UX #400 and #457).** The ownership report named a
bead the owner of a finding because the bead's commits changed the finding's files, without
asking whether the finding held before those commits. Measured twice on 9.0.0: a lint
warning on a node whose SPEC the commit edited, and a missing heading on a README the commit
added two lines to — both present at the base as well. The owner's rule (2026-10-25, again
2026-10-27): the report compares each finding against the commits' base.

**The base is the commit ``<base>..HEAD`` starts from**, where ``<base>`` is the ref the
report lists the branch's commits against — ``scope_base``, the one the ``scope-check`` step
judges against — and the commit is the merge-base of that ref and ``HEAD``. It is checked out
as a detached worktree in a temporary directory, the same steps run there over a fresh
index, and the worktree is removed before the report is written. A working tree's
uncommitted changes are not part of the base, because the base is a commit.

**A base that cannot be read is named, never guessed.** No merge-base (a shallow clone holds
no common history, and this says when the clone is shallow), a checkout git refused, and a
step that raised over the base each give a :class:`BaseFindings` whose ``reason`` the report
prints; no finding is then called owned or present before.

Federation is not run over the base: its findings locate no file and name no node, so the
report never attributes one, and its exports are paths given to this run only.
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import TYPE_CHECKING

from beadloom.application.gate_ownership import BaseFindings
from beadloom.doc_sync.git_baseline import merge_base, short_commit

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Sequence

    from beadloom.application.gate_step import Finding, GateStep

#: No merge-base of ``HEAD`` and the base ref; formatted with the ref.
NO_FORK = "git names no commit HEAD shares with {base}"

#: Appended to :data:`NO_FORK` when the clone is shallow, the usual cause.
SHALLOW = ", and this clone is shallow"

#: Git refused to check the base out; formatted with the commit and git's first line.
NO_CHECKOUT = "git could not check {revision} out beside this tree: {detail}"

#: A step raised over the base; formatted with the step names and the commit.
CRASHED = "the step(s) {steps} raised over {revision}, so what they find there is unknown"

#: The prefix of the temporary directory the base is checked out under.
_PREFIX = "gate-base-"


def findings_at_base(
    project_root: Path,
    base: str,
    *,
    run_steps: Callable[[Path], Sequence[GateStep]],
) -> BaseFindings:
    """Run *run_steps* over the commit ``<base>..HEAD`` starts from and return its findings.

    The findings are returned in the project's frame: a path naming the temporary
    checkout is rewritten to name *project_root*, so a message that quotes the root
    reads alike on both sides.
    """
    fork = merge_base(project_root, "HEAD", base)
    if fork is None:
        shallow = SHALLOW if _is_shallow(project_root) else ""
        return BaseFindings(reason=NO_FORK.format(base=base) + shallow)
    revision = short_commit(project_root, fork) or fork
    with _checkout(project_root, fork) as (checkout, refusal):
        if checkout is None:
            return BaseFindings(
                revision=revision, reason=NO_CHECKOUT.format(revision=revision, detail=refusal)
            )
        steps = run_steps(checkout / _subdirectory(project_root))
        crashed = [step.name for step in steps if step.error is not None]
        if crashed:
            return BaseFindings(
                revision=revision,
                reason=CRASHED.format(steps=", ".join(crashed), revision=revision),
            )
        roots = {str(checkout), str(checkout.resolve())}
        findings = tuple(
            _rerooted_finding(finding, roots, str(project_root))
            for step in steps
            for finding in step.findings
        )
    return BaseFindings(revision=revision, findings=findings)


@contextmanager
def _checkout(project_root: Path, commit: str) -> Iterator[tuple[Path | None, str]]:
    """A detached worktree of *commit* in a temporary directory, removed on exit.

    Yields the checkout and ``""``, or ``None`` and git's first line of refusal.
    """
    holder = Path(tempfile.mkdtemp(prefix=_PREFIX))
    checkout = holder / "base"
    refusal = _git(project_root, "worktree", "add", "--detach", "--quiet", str(checkout), commit)
    try:
        yield (None, refusal) if refusal is not None else (checkout, "")
    finally:
        if refusal is None:
            _git(project_root, "worktree", "remove", "--force", str(checkout))
        shutil.rmtree(holder, ignore_errors=True)


def _git(project_root: Path, *args: str) -> str | None:
    """Run git in *project_root*; ``None`` on success, else the first line it gave."""
    done = _run_git(project_root, args)
    if isinstance(done, str):
        return done
    if done.returncode == 0:
        return None
    lines = (done.stderr or done.stdout).strip().splitlines()
    return lines[0] if lines else f"git exited {done.returncode}"


def _read_git(project_root: Path, *args: str) -> str:
    """What git prints for *args* in *project_root*, stripped; ``""`` when it fails."""
    done = _run_git(project_root, args)
    if isinstance(done, str) or done.returncode != 0:
        return ""
    return done.stdout.strip()


def _run_git(project_root: Path, args: Sequence[str]) -> subprocess.CompletedProcess[str] | str:
    """The finished git process, or why it could not be started."""
    try:
        return subprocess.run(  # noqa: S603 - fixed git arguments built by this module
            ["git", *args],  # noqa: S607 - the git on PATH, as every reader of git here
            cwd=project_root,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as exc:
        return f"git could not be run ({exc.__class__.__name__})"


def _is_shallow(project_root: Path) -> bool:
    return _read_git(project_root, "rev-parse", "--is-shallow-repository") == "true"


def _subdirectory(project_root: Path) -> str:
    """Where *project_root* sits below the repository's top, so the checkout matches it."""
    return _read_git(project_root, "rev-parse", "--show-prefix").rstrip("/")


def _rerooted_finding(finding: Finding, roots: set[str], project_root: str) -> Finding:
    """*finding* with every path naming the checkout rewritten to name *project_root*."""
    return {key: _rerooted(item, roots, project_root) for key, item in finding.items()}


def _rerooted(value: object, roots: set[str], project_root: str) -> object:
    """*value* with every string naming a checkout root rewritten to name *project_root*."""
    if isinstance(value, str):
        for root in roots:
            value = value.replace(root, project_root)
        return value
    if isinstance(value, dict):
        return {key: _rerooted(item, roots, project_root) for key, item in value.items()}
    if isinstance(value, list):
        return [_rerooted(item, roots, project_root) for item in value]
    return value
