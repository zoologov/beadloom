"""Install only in disposable Git layouts and verify the actual installed hooks."""

from __future__ import annotations

from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.application.gate_boundary import run_bounded
from beadloom.application.gate_workflow import workflow_step
from beadloom.services.cli import main
from tests.support.committed_project import commit_project, git

scenarios("../../../services/cli-commands/enforced_hooks.feature")


@given(parsers.parse("{layout}"), target_fixture="checkout")
def _checkout(tmp_path, layout):
    root = tmp_path / "checkout"
    root.mkdir()
    if layout == "a project with no Git metadata":
        return root, None, {}
    (root / "orders").write_bytes(b"orders\n")
    commit_project(root)
    if layout == "a linked worktree":
        linked = tmp_path / "linked"
        git(root, "worktree", "add", "-q", "--detach", str(linked), "HEAD")
        root = linked
    elif layout == "a repository with a custom hooks directory":
        (root / "local-hooks").mkdir()
        git(root, "config", "core.hooksPath", "local-hooks")
    folder = root / git(root, "rev-parse", "--git-path", "hooks")
    if layout == "a conflicting pre-existing hook":
        (folder / "pre-push").write_bytes(b"#!/bin/sh\nexit 123\n")
        (folder / "pre-push").chmod(0o755)
    before = {p: p.read_bytes() for p in folder.iterdir() if p.is_file()}
    return root, folder, before


@when("hook installation is requested", target_fixture="installation")
def _install(checkout):
    return CliRunner().invoke(main, ["install-hooks", "--project", str(checkout[0])])


@then(parsers.parse("the report shows {result}"))
def _report(checkout, installation, result):
    root, folder, _ = checkout
    if result == "an ownership conflict":
        assert installation.exit_code == 1 and "conflict" in installation.output
        assert not (folder / "pre-commit").exists()
    elif result == "no Git interception available":
        assert installation.exit_code == 1 and "unavailable" in installation.output
    elif result == "the effective path or a named refusal":
        assert "core.hooksPath" in installation.output
        assert installation.exit_code == 1 and str(folder) in installation.output
        assert not (root / ".git/hooks/pre-commit").exists()
        assert git(root, "config", "core.hooksPath") == "local-hooks"
    else:
        assert installation.exit_code == 0, installation.output
        for name in ("pre-commit", "pre-push"):
            assert f"verified {folder / name}" in installation.output
            assert (folder / name).is_file()
            assert "git hook run" in installation.output


@then("an inaccessible hook cannot be reported as verified")
def _accessible(installation, checkout):
    if installation.exit_code:
        assert "verified " not in installation.output
        return
    root, folder, _ = checkout
    assert (folder / "pre-commit").stat().st_mode & 0o100
    assert (folder / "pre-push").stat().st_mode & 0o100
    assert (root / "orders").read_bytes() == b"orders\n"


@then("no user hook is overwritten")
def _preserved(checkout):
    root, _, before = checkout
    for path, body in before.items():
        assert path.read_bytes() == body
    if not checkout[1]:
        assert not (root / ".git").exists()


@then("the protected decision still verifies evidence independently")
def _boundary(checkout):
    step = run_bounded("workflow", lambda: workflow_step(checkout[0], None))
    assert step.status == "ERROR" and "workflow_provider_unavailable" in step.summary
