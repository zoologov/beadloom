"""Step implementations for BDL-068 S6 — the issue log's number allocator.

Thin by design: every step arranges a real log on disk and calls the real
allocator or the real check. Nothing is doubled, because a scenario that passes
against a double proves the double.

The concurrency scenario runs two OS processes rather than two threads. The
guarantee under test is ``os.open(O_CREAT | O_EXCL)``, which is the
filesystem's, and two threads in one interpreter would exercise the GIL
instead of it.
"""

from __future__ import annotations

import json
import subprocess
import sys
import textwrap
from typing import TYPE_CHECKING, Any

import pytest
from click.testing import CliRunner
from pytest_bdd import given, parsers, scenarios, then, when

from beadloom.doc_sync.issue_numbers import (
    DUPLICATE_NUMBER,
    UNCLAIMED_NUMBER,
    UNWRITTEN_CLAIM,
    allocate_number,
    check_issue_numbers,
)
from beadloom.services.cli import main

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../doc-sync/issue-numbers/issue_numbers.feature")


@pytest.fixture()
def world() -> dict[str, Any]:
    """The one mutable bag the steps share, kept explicit rather than global."""
    return {}


def _project(root: Path, log_body: str, *, declare: bool = True) -> Path:
    """A project root carrying an issue log and the config that declares it."""
    log = root / ".claude" / "development" / "Issues.md"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(log_body, encoding="utf-8")
    (root / ".beadloom").mkdir(exist_ok=True)
    if declare:
        (root / ".beadloom" / "config.yml").write_text(
            "issue_log:\n"
            "  path: .claude/development/Issues.md\n"
            "  ledger: .claude/development/issues\n",
            encoding="utf-8",
        )
    else:
        (root / ".beadloom" / "config.yml").write_text("languages:\n- .py\n", encoding="utf-8")
    return root


# ---------------------------------------------------------------------------
# Given
# ---------------------------------------------------------------------------


@given("an issue log whose highest number is 261")
def _log_at_261(world: dict[str, Any], tmp_path: Path) -> None:
    world["root"] = _project(tmp_path, "## Open Issues\n\n261. [2026-09-09] an entry\n")


@given("an issue log that states 159 in a consolidated heading and in no entry")
def _log_with_heading_only(world: dict[str, Any], tmp_path: Path) -> None:
    world["root"] = _project(
        tmp_path,
        "## Open Issues\n\n"
        "158. [2026-08-20] an entry\n\n"
        "## Closed Issues\n\n"
        "### Import extraction depth — #159 (2026-08-20)\n",
    )


@given("an issue log in which two entries are both numbered 187")
def _log_with_duplicate(world: dict[str, Any], tmp_path: Path) -> None:
    world["root"] = _project(
        tmp_path,
        "## Open Issues\n\n"
        "187. [2026-08-25] the open one\n\n"
        "## Closed Issues\n\n"
        "187. [2026-08-23] the closed one\n",
    )


@given("a ledger holding a claim for 262 and a log with no entry numbered 262")
def _claim_without_entry(world: dict[str, Any], tmp_path: Path) -> None:
    root = _project(tmp_path, "## Open Issues\n\n261. [2026-09-09] an entry\n")
    ledger = root / ".claude" / "development" / "issues"
    ledger.mkdir(parents=True)
    (ledger / "0262.md").write_text("# 262\n\n**Holder:** some-bead\n", encoding="utf-8")
    world["root"] = root


@given("a ledger whose floor is 262 and a log entry numbered 263 that no claim holds")
def _entry_without_claim(world: dict[str, Any], tmp_path: Path) -> None:
    root = _project(
        tmp_path,
        "## Open Issues\n\n262. [2026-09-09] the claimed one\n\n263. [2026-09-09] the bypass\n",
    )
    ledger = root / ".claude" / "development" / "issues"
    ledger.mkdir(parents=True)
    (ledger / "0262.md").write_text("# 262\n\n**Holder:** some-bead\n", encoding="utf-8")
    world["root"] = root


@given("a project that declares no issue log")
def _no_log(world: dict[str, Any], tmp_path: Path) -> None:
    world["root"] = _project(tmp_path, "## Open Issues\n", declare=False)


@given("a project that declares an issue log and misspells the ledger key")
def _misdeclared_log(world: dict[str, Any], tmp_path: Path) -> None:
    """An opt-in with one key mistyped, which is the act #270 read as an opt-out."""
    root = _project(tmp_path, "## Open Issues\n", declare=False)
    (root / ".beadloom" / "config.yml").write_text(
        "issue_log:\n  path: .claude/development/Issues.md\n  ledgr: .claude/development/issues\n",
        encoding="utf-8",
    )
    world["root"] = root


# ---------------------------------------------------------------------------
# When
# ---------------------------------------------------------------------------

_RACE = textwrap.dedent(
    """
    import sys
    from pathlib import Path
    from beadloom.doc_sync.issue_numbers import allocate_number
    claim = allocate_number(Path(sys.argv[1]), holder="racer")
    sys.stdout.write(str(claim.number))
    """
)


@when("two writers allocate a number without either seeing the other")
def _two_writers(world: dict[str, Any]) -> None:
    root = world["root"]
    runs = [
        subprocess.Popen(  # noqa: S603 - fixed argv, no shell, test-local script
            [sys.executable, "-c", _RACE, str(root)],
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
        for _ in range(2)
    ]
    world["numbers"] = [int(run.communicate()[0]) for run in runs]


@when("a number is allocated")
def _allocate_one(world: dict[str, Any]) -> None:
    """The refusal is kept rather than raised through, so a scenario can read it.

    A scenario about what the allocator SAYS when it refuses cannot assert on an
    exception that ended the step, and a second when-step would let the two
    scenarios drift apart on the call they are both about.
    """
    try:
        world["claim"] = allocate_number(world["root"], holder="a-bead")
    except ValueError as refusal:
        world["refusal"] = refusal


@when("the issue numbers are checked")
def _check(world: dict[str, Any]) -> None:
    world["report"] = check_issue_numbers(world["root"])


# ---------------------------------------------------------------------------
# Then
# ---------------------------------------------------------------------------


@then("the two writers hold different numbers")
def _different(world: dict[str, Any]) -> None:
    first, second = world["numbers"]
    assert first != second, f"both writers received {first}"
    assert {first, second} == {262, 263}


@then("each number has a claim file of its own")
def _claim_files(world: dict[str, Any]) -> None:
    ledger = world["root"] / ".claude" / "development" / "issues"
    held = sorted(p.name for p in ledger.glob("*.md"))
    assert held == ["0262.md", "0263.md"], held


@then("the allocated number is not 159")
def _not_159(world: dict[str, Any]) -> None:
    assert world["claim"].number != 159
    assert world["claim"].number == 160


@then("187 is reported as defined twice")
def _duplicate_reported(world: dict[str, Any]) -> None:
    findings = [f for f in world["report"].findings if f.check == DUPLICATE_NUMBER]
    assert [f.number for f in findings] == [187], world["report"].findings


@then("262 is reported as claimed and unwritten")
def _unwritten_reported(world: dict[str, Any]) -> None:
    findings = [f for f in world["report"].findings if f.check == UNWRITTEN_CLAIM]
    assert [f.number for f in findings] == [262], world["report"].findings


@then("263 is reported as unclaimed")
def _unclaimed_reported(world: dict[str, Any]) -> None:
    findings = [f for f in world["report"].findings if f.check == UNCLAIMED_NUMBER]
    assert [f.number for f in findings] == [263], world["report"].findings


@then("the check reports that no issue log is declared")
def _undeclared(world: dict[str, Any]) -> None:
    assert world["report"].declared is False


@then("the check reports no finding")
def _no_findings(world: dict[str, Any]) -> None:
    assert world["report"].findings == ()


# ---------------------------------------------------------------------------
# beadloom-l9ee — the population one leg could not reach
# ---------------------------------------------------------------------------


@given("a ledger whose floor is 262 and a log holding 3 entries below it")
def _log_older_than_its_ledger(world: dict[str, Any], tmp_path: Path) -> None:
    root = _project(
        tmp_path,
        "## Open Issues\n\n"
        "259. [2026-09-01] written before the allocator existed\n\n"
        "260. [2026-09-02] and this one\n\n"
        "261. [2026-09-03] and this one\n\n"
        "262. [2026-09-09] the first allocated entry\n",
    )
    ledger = root / ".claude" / "development" / "issues"
    ledger.mkdir(parents=True)
    (ledger / "0262.md").write_text("# 262\n\n**Holder:** some-bead\n", encoding="utf-8")
    world["root"] = root


@given("a ledger whose floor is the log's own first entry")
def _ledger_covering_the_whole_log(world: dict[str, Any], tmp_path: Path) -> None:
    root = _project(tmp_path, "## Open Issues\n\n262. [2026-09-09] the only entry\n")
    ledger = root / ".claude" / "development" / "issues"
    ledger.mkdir(parents=True)
    (ledger / "0262.md").write_text("# 262\n\n**Holder:** some-bead\n", encoding="utf-8")
    world["root"] = root


@then("the verdict names 3 entries as below the floor and judged by no leg")
def _three_below_the_floor(world: dict[str, Any]) -> None:
    report = world["report"]
    assert report.entries_below_floor == 3, report
    assert report.findings == (), "the qualification is coverage, not a finding"


@then("the verdict names no entry as below the floor")
def _none_below_the_floor(world: dict[str, Any]) -> None:
    assert world["report"].entries_below_floor == 0, world["report"]


@then("the allocation is refused with the key that could not be read")
def _refusal_names_the_key(world: dict[str, Any]) -> None:
    refusal = str(world["refusal"])
    assert "`ledger:`" in refusal, refusal
    assert "`ledgr:`" in refusal, refusal


@then("the refusal is not the sentence a project declaring no log gets")
def _refusal_is_not_the_opt_out(world: dict[str, Any], tmp_path: Path) -> None:
    """Held against the OTHER surface's own words, so rewording one cannot pass it."""
    opt_out = _project(tmp_path / "opted-out", "## Open Issues\n", declare=False)
    with pytest.raises(ValueError) as absent:
        allocate_number(opt_out, holder="a-bead")
    assert str(world["refusal"]) != str(absent.value)


# ---------------------------------------------------------------------------
# beadloom-rqma.9 — a config nobody could read is not an opt-out
# ---------------------------------------------------------------------------


def _unreadable_config(root: Path, body: str) -> Path:
    """A project whose `.beadloom/config.yml` cannot be read, so the key's presence is unknown."""
    (root / ".beadloom").mkdir(parents=True, exist_ok=True)
    (root / ".beadloom" / "config.yml").write_text(body, encoding="utf-8")
    return root


@given("a project whose config file does not parse as YAML")
def _config_that_does_not_parse(world: dict[str, Any], tmp_path: Path) -> None:
    world["root"] = _unreadable_config(tmp_path, "issue_log:\n  - [unclosed\n")


@given("a project whose config file is a list at its top level")
def _config_that_is_a_list(world: dict[str, Any], tmp_path: Path) -> None:
    """The second shape. It parses, so a fix aimed at the parser alone leaves it live."""
    world["root"] = _unreadable_config(tmp_path, "- one\n- two\n")


@when("the issue numbers are checked at the command line")
def _check_at_the_command_line(world: dict[str, Any]) -> None:
    """Both renderings of one run, because the defect is in what each of them says."""
    runner = CliRunner()
    arguments = ["issue-number", "check", "--project", str(world["root"])]
    world["text"] = runner.invoke(main, arguments)
    world["json"] = runner.invoke(main, [*arguments, "--json"])


@then("the check says whether an issue log is declared is unknown")
def _says_it_is_unknown(world: dict[str, Any]) -> None:
    result = world["text"]
    assert "unknown" in result.output, result.output
    assert ".beadloom/config.yml" in result.output, result.output


@then("the check does not print the sentence a project declaring no log gets")
def _not_the_opt_out_sentence(world: dict[str, Any], tmp_path: Path) -> None:
    """Held against the opt-out's OWN output, so rewording either one cannot pass it."""
    opted_out = _project(tmp_path / "opted-out", "## Open Issues\n", declare=False)
    absent = CliRunner().invoke(main, ["issue-number", "check", "--project", str(opted_out)])
    assert absent.exit_code == 0, absent.output
    assert world["text"].output != absent.output


@then("the machine-readable verdict states that the declaration is undetermined")
def _payload_says_undetermined(world: dict[str, Any]) -> None:
    payload = json.loads(world["json"].stdout)
    assert payload["undetermined"] is True, payload
    assert payload["declared"] is None, payload
    assert payload["refusals"], payload


# ---------------------------------------------------------------------------
# beadloom-6xdt — a declared log that cannot be read fails both surfaces
# ---------------------------------------------------------------------------


@given("a project that declares an issue log the tree does not hold")
def _declared_log_absent(world: dict[str, Any], tmp_path: Path) -> None:
    root = _project(tmp_path, "## Open Issues\n")
    (root / ".claude" / "development" / "Issues.md").unlink()
    world["root"] = root


@then("the check exits with code 1")
def _exits_one(world: dict[str, Any]) -> None:
    assert world["text"].exit_code == 1, world["text"].output
    assert world["json"].exit_code == 1, world["json"].output


@then("the Gate's issue-log step on the same project fails")
def _gate_step_fails(world: dict[str, Any]) -> None:
    from beadloom.application.gate import run_ci_gate

    result = run_ci_gate(world["root"], fail_on=None, hub_exports=[], no_reindex=False)
    step = next(step for step in result.steps if step.name == "issue-log")
    assert step.passed is False, step
    world["gate_step"] = step


@then("the check prints the reason the Gate's issue-log step gives")
def _same_reason(world: dict[str, Any]) -> None:
    """Held against the Gate's OWN finding, so rewording one surface cannot pass it."""
    reasons = [finding["why"] for finding in world["gate_step"].findings]
    assert reasons, world["gate_step"]
    for reason in reasons:
        assert reason in world["text"].output, world["text"].output


@given(parsers.parse("the project has {declaration}"))
def _workflow_declaration(world: dict[str, Any], declaration: str) -> None:
    config = world["root"] / ".beadloom"
    binding = "work: {version: 1, project_id: shop}\n"
    if declaration == "conflicting workflow bindings":
        with (config / "config.yml").open("a", encoding="utf-8") as settings:
            settings.write(binding)
    if declaration == "an oversized flow file":
        body = "tools: [unknown]\narchitecture: ddd\nstack: python\n#" + "a" * 1_048_576
    else:
        body = {
            "a workflow binding": binding,
            "conflicting workflow bindings": binding,
            "a binding inside a YAML sequence": "- " + binding,
            "invalid workflow syntax": "tools: [PRIVATE }",
            "an invalid timestamp value": "tools: !!timestamp {=: PRIVATE}",
            "a number that overflows on import": "tools: " + "1:" * 175 + "1.0",
        }[declaration]
    (config / "flow.yml").write_text(body, encoding="utf-8")


@when("the CLI attempts to allocate an issue number")
def _allocate_at_the_command_line(world: dict[str, Any]) -> None:
    runner = CliRunner()
    args = ["issue-number", "allocate", "--holder", "test-123", "--project", str(world["root"])]
    world["json"] = runner.invoke(main, [*args, "--json"])
    world["text"] = runner.invoke(main, args)


@then("both output formats refuse safely without creating the legacy ledger")
def _safe_refusal(world: dict[str, Any]) -> None:
    assert not (world["root"] / ".claude/development/issues").exists()
    for result in (world["text"], world["json"]):
        assert result.exit_code == 2
        assert isinstance(result.exception, SystemExit)
        assert "PRIVATE" not in result.output and "Traceback" not in result.output
    message = json.loads(world["json"].stdout)["refused"]
    assert message and world["text"].stderr.strip() == f"Refused: {message}"
    assert not world["text"].stdout and not world["json"].stderr
