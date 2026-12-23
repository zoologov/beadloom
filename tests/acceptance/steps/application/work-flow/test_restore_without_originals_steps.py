"""Test the offline recovery path using a private disposable fixture."""

from __future__ import annotations

from dataclasses import replace

from migration.storage import tree
from pytest_bdd import given, scenarios, then, when
from tests.support.work_migration import session, write

scenarios("../../../application/work-flow/restore_without_originals.feature")


@given(
    "a verified conversion with a later edit and a separately recorded inventory",
    target_fixture="recovery",
)
def _snapshot(tmp_path):
    run = session(tmp_path)
    expected = tree(run.source), tree(run.private)
    installed = run.apply(run.preview().digest)
    write(installed.root, "pending.txt", "later edit")
    return run, expected, tree(installed.root), tree(run.vault / "authority")


@when("both original directories become unavailable")
def _unavailable(recovery):
    run = recovery[0]
    for path in (run.source, run.private):
        path.rename(path.with_name(path.name + "-offline"))


@when("the fenced operator restores from the surviving vault", target_fixture="recovered")
def _restore(recovery):
    return replace(recovery[0]).restore()


@then("both recovered directories match the independently recorded inventory")
def _verify(recovery, recovered):
    assert (tree(recovered), tree(recovered.parent / "private")) == recovery[1]


@then("neither original directory is recreated and the later edit is intact")
def _preserved(recovery):
    run, _, newer, journal = recovery
    assert not run.source.exists() and not run.private.exists()
    assert tree(run.vault / "candidate") == newer
    assert tree(run.vault / "authority") == journal
