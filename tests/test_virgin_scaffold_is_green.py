"""A first `setup-agentic-flow` must not hand the adopter four errors (BDL-UX #187).

Measured on a fresh TypeScript project: `beadloom setup-agentic-flow` with no
flags composed the four role adapters from an auto-detected config it never
wrote down, and the very next command the scaffold's own closing advice
recommends — `beadloom config-check` — exited 1 with one error per role, each
advising the reader to "add a flow.yml (`beadloom setup-agentic-flow`)". That is
the command they had just run.

It is also the shape this slice exists to prevent, arrived at from the other
end: an untouched repository that is red on first contact.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from click.testing import CliRunner

from beadloom.onboarding.flow_config import FLOW_CONFIG_RELPATH, load_flow_config
from beadloom.services.cli import main
from tests.support.adopter_project import typescript_project
from tests.support.previous_scaffold import previous_scaffold

if TYPE_CHECKING:
    from pathlib import Path


def _scaffolded(project_root: Path, *extra: str) -> CliRunner:
    runner = CliRunner()
    init = runner.invoke(
        main, ["init", "--yes", "--mode", "bootstrap", "--project", str(project_root)]
    )
    assert init.exit_code == 0, init.output
    result = runner.invoke(
        previous_scaffold, ["--project", str(project_root), *extra]
    )
    assert result.exit_code == 0, result.output
    return runner


class TestAVirginScaffoldIsGreen:
    def test_config_check_is_clean_straight_after_the_first_scaffold(
        self, tmp_path: Path
    ) -> None:
        project = typescript_project(tmp_path / "orders-web")
        runner = _scaffolded(project.root)

        result = runner.invoke(main, ["config-check", "--project", str(project.root)])

        assert result.exit_code == 0, result.output

    def test_the_scaffold_writes_down_the_configuration_it_resolved(
        self, tmp_path: Path
    ) -> None:
        """The selection was real; it was simply never recorded anywhere."""
        project = typescript_project(tmp_path / "orders-web")
        _scaffolded(project.root)

        assert (project.root / FLOW_CONFIG_RELPATH).is_file()
        config = load_flow_config(project.root)
        assert config.stack == ("typescript",)

    def test_an_explicit_flag_reaches_the_composed_claude_md_too(
        self, tmp_path: Path
    ) -> None:
        """`--architecture fsd` used to reach the roles and not `CLAUDE.md`.

        `scaffold()` re-resolved the config from disk without the flags, so a
        flagged run composed the role adapters for one architecture and the
        commands + `CLAUDE.md` for another.
        """
        project = typescript_project(tmp_path / "shop-front")
        _scaffolded(project.root, "--architecture", "fsd")

        assert load_flow_config(project.root).architecture == "fsd"
        dev = (project.root / ".claude" / "agents" / "dev.md").read_text(
            encoding="utf-8"
        )
        assert "Feature-Sliced Design" in dev or "FSD" in dev

    def test_an_existing_flow_yml_is_never_overwritten(self, tmp_path: Path) -> None:
        """It is the adopter's policy file — language and suppressions live there."""
        project = typescript_project(tmp_path / "orders-web")
        (project.root / ".beadloom").mkdir(parents=True, exist_ok=True)
        declared = "tools: [claude]\narchitecture: [ddd]\nstack: [typescript]\nlanguage: de\n"
        (project.root / FLOW_CONFIG_RELPATH).write_text(declared, encoding="utf-8")

        _scaffolded(project.root)

        assert (project.root / FLOW_CONFIG_RELPATH).read_text(encoding="utf-8") == declared


class TestAVirginScaffoldSurvivesItsOwnGate:
    """The assertion this file did not make, and BDL-UX #192 lived in the gap.

    Everything above runs the real ``init --yes --mode bootstrap`` on exactly the
    fixture that reproduced #192 — ``typescript_project``, a Node manifest and a
    single flat ``src/index.ts`` — and then asks ``config-check`` whether the
    *agent configuration* is in sync. Nothing ever linted the *graph*. So the
    suite bootstrapped a self-contradicting graph on every CI run for two major
    releases and could not see it: ``init`` exited 0, ``config-check`` exited 0,
    and the one command that disagreed was never invoked.

    Measured on the pre-BDL-067 code with this fixture: ``init`` rc 0 printing
    ``Graph: 2 nodes, 0 edges``, then ``lint --strict`` rc 1 on
    ``domain-needs-parent`` and ``ci`` rc 1. The same run is now ``1 edges`` and
    rc 0 / rc 0 / rc 0.
    """

    def test_lint_strict_is_clean_straight_after_the_first_scaffold(
        self, tmp_path: Path
    ) -> None:
        """``--strict``, because bare ``lint`` cannot fail on an error violation.

        Without the flag the command keeps exit code 0 when error-severity
        violations are found and only prints a warning
        (``services/commands/federation.py``). It is therefore not a gate, and a
        test that used it here would re-create the false green this slice removes
        from ``test_integration_onboarding.py``.
        """
        project = typescript_project(tmp_path / "orders-web")
        runner = _scaffolded(project.root)

        result = runner.invoke(main, ["lint", "--strict", "--project", str(project.root)])

        assert result.exit_code == 0, result.output

    def test_the_whole_gate_is_green_straight_after_the_first_scaffold(
        self, tmp_path: Path
    ) -> None:
        """``beadloom ci``, not one step of it — the verdict the adopter meets next.

        The check above says the rules pass. This says the whole Gate does, which
        is the claim #192 falsified and the one the BRIEF asks to be measured end
        to end rather than asserted about a part. It also covers the opposite
        defect: any gate step that turns red on a project holding nothing but a
        fresh scaffold.
        """
        project = typescript_project(tmp_path / "orders-web")
        runner = _scaffolded(project.root)

        result = runner.invoke(main, ["ci", "--project", str(project.root)])

        assert result.exit_code == 0, result.output
