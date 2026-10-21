"""Every verdict names the beadloom that produced it, and the other one when there is one.

BDL-UX #374 (``beadloom-ub74``). Measured on this clone on 2026-10-21: the released 9.0.0,
installed as a tool, sat ahead of ``.venv/bin`` on PATH, and every plain ``beadloom`` call
measured the branch's tree with the released code. ``landing-check`` answered ``No such
command``; a bead's attestations re-ran the defect it was fixing. No line said which
beadloom ran, and the two report one version, so only the import path tells them apart.

The rule: the line that states a verdict or a population ends ``measured by beadloom
<version> from <import path>``; the JSON carries the same under ``instrument``; when the
project's own ``.venv/bin/beadloom`` imports another beadloom, one line on stderr says so
before the verdict, and the exit code does not move.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from click.testing import CliRunner, Result

import beadloom
from beadloom.services.cli import main
from beadloom.services.commands.hook_templates import GATE_VERDICT_PATTERN
from tests.support.committed_project import commit_project
from tests.support.project_environment import fake_project_environment

_RUNNING = f"beadloom {beadloom.__version__} from {Path(beadloom.__file__).resolve().parent}"
_MEASURED = f"measured by {_RUNNING}"


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    """A committed, indexed project of one node, one document and one source file."""
    root = tmp_path / "proj"
    (root / ".beadloom" / "_graph").mkdir(parents=True)
    (root / ".beadloom" / "_graph" / "domains.yml").write_text(
        "nodes:\n"
        "  - ref_id: billing\n"
        "    kind: domain\n"
        '    summary: "Billing"\n'
        "    source: src/billing/\n"
        "    docs:\n"
        "      - docs/billing.md\n",
        encoding="utf-8",
    )
    (root / "docs").mkdir()
    (root / "docs" / "billing.md").write_text("# Billing\n\nCharges.\n", encoding="utf-8")
    (root / "src" / "billing").mkdir(parents=True)
    (root / "src" / "billing" / "core.py").write_text(
        "# beadloom:domain=billing\ndef charge() -> int:\n    return 1\n", encoding="utf-8"
    )
    (root / ".gitignore").write_text(".beadloom/beadloom.db\n.venv/\n", encoding="utf-8")
    commit_project(root)
    reindexed = CliRunner().invoke(main, ["reindex", "--project", str(root)])
    assert reindexed.exit_code == 0, reindexed.output
    return root


def _run(*args: str) -> Result:
    return CliRunner().invoke(main, list(args))


def _line_with(text: str, needle: str) -> str:
    return next(line for line in text.splitlines() if needle in line)


class TestTheVerdictLineNamesTheInstrument:
    def test_ci_names_it_inside_the_line_the_hook_greps(self, project: Path) -> None:
        result = _run("ci", "--format", "rich", "--project", str(project))
        verdict = next(
            line for line in result.stdout.splitlines() if re.search(GATE_VERDICT_PATTERN, line)
        )
        assert _MEASURED in verdict, result.stdout

    def test_ci_json_carries_the_instrument(self, project: Path) -> None:
        result = _run("ci", "--format", "json", "--project", str(project))
        payload = json.loads(result.stdout)
        assert payload["instrument"]["version"] == beadloom.__version__
        assert payload["instrument"]["path"] == str(Path(beadloom.__file__).resolve().parent)
        assert payload["instrument"]["mismatch"] is None

    def test_ci_github_names_it_in_a_notice(self, project: Path) -> None:
        result = _run("ci", "--format", "github", "--project", str(project))
        assert f"::notice::{_MEASURED}" in result.stdout.splitlines()

    def test_sync_check_ends_on_the_instrument(self, project: Path) -> None:
        result = _run("sync-check", "--project", str(project))
        assert result.stdout.splitlines()[-1].endswith(_MEASURED), result.stdout

    def test_sync_check_json_carries_the_instrument(self, project: Path) -> None:
        result = _run("sync-check", "--json", "--project", str(project))
        assert json.loads(result.stdout)["instrument"]["version"] == beadloom.__version__

    def test_the_sync_report_names_it(self, project: Path) -> None:
        result = _run("sync-check", "--report", "--project", str(project))
        assert _MEASURED in result.stdout, result.stdout

    def test_lint_rich_names_it_in_its_summary_line(self, project: Path) -> None:
        result = _run("lint", "--format", "rich", "--project", str(project))
        assert result.stdout.rstrip().splitlines()[-1].endswith(_MEASURED), result.stdout

    def test_lint_porcelain_names_it_in_its_clean_sentence(self, project: Path) -> None:
        result = _run("lint", "--format", "porcelain", "--project", str(project))
        assert _MEASURED in _line_with(result.stdout, "0 violations"), result.stdout

    def test_lint_json_carries_the_instrument(self, project: Path) -> None:
        result = _run("lint", "--format", "json", "--project", str(project))
        assert json.loads(result.stdout)["instrument"]["version"] == beadloom.__version__

    def test_doctor_ends_on_the_instrument(self, project: Path) -> None:
        result = _run("doctor", "--project", str(project))
        assert result.stdout.splitlines()[-1].endswith(_MEASURED), result.stdout

    def test_config_check_names_it_in_its_verdict(self, project: Path) -> None:
        result = _run("config-check", "--project", str(project))
        assert _MEASURED in _line_with(result.output, "Agent-config "), result.output

    def test_docs_quality_names_it_in_its_population_line(self, project: Path) -> None:
        result = _run("docs", "quality", "--project", str(project))
        assert _MEASURED in _line_with(result.stdout, "nothing checked"), result.stdout

    def test_docs_quality_json_carries_the_instrument(self, project: Path) -> None:
        result = _run("docs", "quality", "--json", "--project", str(project))
        assert json.loads(result.stdout)["instrument"]["version"] == beadloom.__version__

    def test_scope_check_names_it_in_both_verdict_forms(self, project: Path) -> None:
        human = _run("scope-check", "--project", str(project))
        porcelain = _run("scope-check", "--porcelain", "--project", str(project))
        assert human.stdout.splitlines()[0].endswith(_MEASURED), human.stdout
        lead = porcelain.stdout.splitlines()[0]
        assert lead.startswith("# ")
        assert lead.endswith(_MEASURED), porcelain.stdout

    def test_scope_check_json_carries_the_instrument(self, project: Path) -> None:
        result = _run("scope-check", "--json", "--project", str(project))
        assert json.loads(result.stdout)["instrument"]["version"] == beadloom.__version__

    def test_landing_check_names_it_in_its_verdict(self, project: Path) -> None:
        result = _run("landing-check", "--project", str(project))
        lead = result.stdout.splitlines()[0]
        assert lead.startswith("Landing lock: ")
        assert lead.endswith(_MEASURED), result.stdout


#: Each verdict command, run with and without a project environment that resolves another
#: beadloom. The exit code is the same both times; only the mismatch line differs.
_COMMANDS = [
    ("ci", "--format", "rich"),
    ("ci", "--format", "json"),
    ("sync-check",),
    ("sync-check", "--json"),
    ("lint", "--format", "rich"),
    ("doctor",),
    ("config-check",),
    ("docs", "quality"),
    ("scope-check",),
    ("landing-check",),
]


class TestAProjectEnvironmentThatResolvesAnotherBeadloom:
    @pytest.mark.parametrize("command", _COMMANDS, ids=" ".join)
    def test_one_line_says_so_before_the_verdict_and_the_exit_code_holds(
        self, project: Path, command: tuple[str, ...]
    ) -> None:
        before = _run(*command, "--project", str(project))
        elsewhere = project.parent / "released" / "beadloom"
        executable = fake_project_environment(project, imports_from=elsewhere)
        after = _run(*command, "--project", str(project))

        assert after.exit_code == before.exit_code, after.output
        said = [line for line in after.stderr.splitlines() if str(executable) in line]
        assert len(said) == 1, after.stderr
        assert str(elsewhere.resolve()) in said[0]
        assert _RUNNING in said[0]
        assert str(executable) not in before.stderr
        if "--json" in command or "json" in command:
            mismatch = json.loads(after.stdout)["instrument"]["mismatch"]
            assert mismatch["executable"] == str(executable)
