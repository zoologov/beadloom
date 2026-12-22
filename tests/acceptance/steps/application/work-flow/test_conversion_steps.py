"""Exercise the actual offline kit and the installation publication boundary."""

from __future__ import annotations

from dataclasses import replace

import pytest
from migration import MigrationError
from migration.storage import tree
from pytest_bdd import given, parsers, scenarios, then, when
from tests.support.work_migration import session, write

scenarios("../../../application/work-flow/project_conversion.feature")


@given(
    "a disposable project with staged, unstaged, ignored and untracked work",
    target_fixture="conversion",
)
def _fixture(tmp_path):
    run = session(tmp_path)
    return run, run.preview()


@when(parsers.parse("conversion stops at the {phase} boundary"))
def _stop(conversion, phase):
    run, plan = conversion

    def interrupt(point):
        if point == phase:
            raise OSError("simulated failure")

    with pytest.raises(OSError):
        run.apply(plan.digest, checkpoint=interrupt)


@then("no normal writer is active")
def _blocked(conversion):
    assert conversion[0].active() is None


@when("another operator resumes the same approved operation", target_fixture="installation")
def _resume(conversion):
    run, plan = conversion
    return replace(run).apply(plan.digest)


@then("the neutral project has exactly one published epoch")
def _active(conversion, installation):
    run, _ = conversion
    assert run.active() == installation and installation.epoch != run.recipe.old_epoch


@then("the old client bindings are gone and the human rules remain")
def _check(conversion, installation):
    root = installation.root
    assert (root / "development/Issues/0002.md").is_file()
    assert not (root / ".claude/development").exists()
    assert not (root / ".cursor/agents/dev.md").exists()
    assert (root / ".cursor/agents/mentor.md").read_text(encoding="utf-8") == "A private role\n"
    assert (root / "AGENTS.md").read_bytes() == (conversion[0].source / "AGENTS.md").read_bytes()


@then("repeating the conversion does not change any file")
def _repeat(conversion, installation):
    run, plan = conversion
    before = tree(run.vault)
    assert run.apply(plan.digest) == installation
    assert before == tree(run.vault)


@when(
    "the operator verifies the conversion and edits an untracked file",
    target_fixture="installation",
)
def _edit(conversion):
    installation = _resume(conversion)
    write(installation.root, "pending.txt", "new work")
    return installation


@when(
    "the operator restores the verified backup into a separate directory",
    target_fixture="recovered",
)
def _restore(conversion):
    return conversion[0].restore()


@then("the original repository and private recovery material are intact")
def _verify(conversion, recovered):
    run, _ = conversion
    assert tree(run.source) == tree(recovered)
    assert tree(run.private) == tree(recovered.parent / "private")


@then("the newer work remains available for reconciliation")
def _new(installation):
    assert (installation.root / "pending.txt").read_bytes() == b"new work"


@when("a generated role contains an unrecorded human change", target_fixture="before")
def _disputed(conversion):
    source = conversion[0].source
    write(source, ".cursor/agents/dev.md", "edited")
    return tree(source)


@then("the preview reports the owner conflict without changing the source")
def _conflict(conversion, before):
    run, plan = conversion
    assert "modified_managed_file" in {g.reason for g in run.preview().blockers}
    with pytest.raises(MigrationError):
        run.apply(plan.digest)
    assert before == tree(run.source)
