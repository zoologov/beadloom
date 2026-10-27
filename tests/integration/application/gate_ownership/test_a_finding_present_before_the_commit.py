"""A finding that holds at the base is present before the commit, and owned by no bead.

BDL-083 S4, ``beadloom-5hp4`` (BDL-UX #400, with #457 folded in); the owner's rule of
2026-10-25, given again on 2026-10-27 (question 2, variant (a)). The ownership report used
to name the bead whose commits changed a finding's files its owner without asking whether
the finding held before those commits. Measured on 9.0.0 over both shapes rebuilt in
:mod:`tests.support.findings_on_the_base`, each read
``owned by bd-1: 1 finding(s), by the files its commits changed``.

The comparison is one rule over every finding the report attributes:

1. the Gate's steps run over the commit ``<base>..HEAD`` starts from, in a checkout of
   their own that is gone after the run;
2. a finding on a claimed bead's files that holds there too, by its kind, rule, severity,
   node, located files and message, is ``present_before``, and a bead owns only the rest;
3. a base that cannot be read is named on the report and the findings on the beads' files
   are ``not_compared`` — never owned by a guess;
4. nothing about it touches the verdict.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.gate import run_ci_gate
from beadloom.application.gate_ownership import (
    NOT_COMPARED,
    OWNED,
    PRESENT_BEFORE,
    UNATTRIBUTED,
    BaseFindings,
    derive_gate_ownership,
    ownership_payload,
    ownership_sentences,
)
from beadloom.application.guards.contract import ClaimedBead
from tests.support.committed_project import git
from tests.support.findings_on_the_base import (
    FEATURE_NODE,
    INTRODUCED_NODE,
    LINT_RULE,
    README,
    README_NODE,
    SECTION_RULE,
    add_two_lines_to_the_readme,
    build_project,
    drop_the_heading,
    edit_the_feature_spec,
)

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.gate import Finding, GateResult


class _Tracker:
    """A ``WorkTracker`` double that answers with the beads the test claimed."""

    def __init__(self, *bead_ids: str) -> None:
        self._beads = tuple(
            ClaimedBead(id=bead, title=bead, declaration="refs: alpha") for bead in bead_ids
        )

    def claimed_beads(self) -> tuple[ClaimedBead, ...]:
        return self._beads


def _project(tmp_path: Path) -> Path:
    root = tmp_path / "proj"
    root.mkdir()
    return build_project(root)


def _indexed(tmp_path: Path) -> Path:
    """The project with an index, for a report derived without running the gate."""
    from beadloom.application.reindex import reindex

    root = _project(tmp_path)
    reindex(root)
    return root


def _gate(root: Path, *bead_ids: str) -> GateResult:
    return run_ci_gate(
        root, fail_on=None, hub_exports=[], no_reindex=False, tracker=_Tracker(*bead_ids)
    )


def _verdict(result: GateResult, *, rule: str, node: str) -> str:
    assert result.ownership is not None
    rows = [o for o in result.ownership.owners if o.rule == rule and o.node == node]
    assert len(rows) == 1, result.ownership.owners
    return rows[0].verdict


def _claim(result: GateResult, bead: str) -> dict[str, object]:
    assert result.ownership is not None
    claims = ownership_payload(result.ownership)["claims"]
    assert isinstance(claims, list)
    (claim,) = [c for c in claims if c["bead"] == bead]
    assert isinstance(claim, dict)
    return claim


def _counts(result: GateResult, bead: str) -> tuple[object, object, object]:
    claim = _claim(result, bead)
    return (claim["introduced"], claim["present_before"], claim["not_compared"])


class TestTheTwoMeasuredShapes:
    def test_a_lint_warning_on_the_base_is_present_before_a_spec_edit(
        self, tmp_path: Path
    ) -> None:
        """#400: the warning stood on the node before the commit edited the node's SPEC."""
        root = _project(tmp_path)
        edit_the_feature_spec(root, bead="bd-1")
        result = _gate(root, "bd-1")
        assert _verdict(result, rule=LINT_RULE, node=FEATURE_NODE) == PRESENT_BEFORE
        assert _counts(result, "bd-1") == (0, 1, 0)
        assert result.ownership is not None
        assert result.ownership.by_bead() == ()

    def test_a_missing_heading_on_the_base_is_present_before_two_added_lines(
        self, tmp_path: Path
    ) -> None:
        """#457: the README lacked the heading at the base and lacks it after."""
        root = _project(tmp_path)
        add_two_lines_to_the_readme(root, bead="bd-1")
        result = _gate(root, "bd-1")
        assert _verdict(result, rule=SECTION_RULE, node=README_NODE) == PRESENT_BEFORE
        assert _counts(result, "bd-1") == (0, 1, 0)
        assert result.ownership is not None
        assert (
            "bd-1 owns no finding: 0 introduced, 1 present before this commit, by the "
            "files its commits changed"
        ) in ownership_sentences(result.ownership)

    def test_a_finding_the_commit_introduces_stays_owned(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        drop_the_heading(root, bead="bd-1")
        result = _gate(root, "bd-1")
        assert _verdict(result, rule=SECTION_RULE, node=INTRODUCED_NODE) == OWNED
        assert _counts(result, "bd-1") == (1, 0, 0)
        assert result.ownership is not None
        assert result.ownership.by_bead() == (("bd-1", 1),)
        assert (
            "owned by bd-1: 1 finding(s) introduced, 0 present before this commit, by the "
            "files its commits changed"
        ) in ownership_sentences(result.ownership)

    def test_one_bead_both_introduces_one_and_touches_one_that_was_there(
        self, tmp_path: Path
    ) -> None:
        root = _project(tmp_path)
        drop_the_heading(root, bead="bd-1")
        add_two_lines_to_the_readme(root, bead="bd-1")
        result = _gate(root, "bd-1")
        assert _verdict(result, rule=SECTION_RULE, node=INTRODUCED_NODE) == OWNED
        assert _verdict(result, rule=SECTION_RULE, node=README_NODE) == PRESENT_BEFORE
        assert _counts(result, "bd-1") == (1, 1, 0)

    def test_the_report_names_the_commit_it_compared_against(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        fork = git(root, "rev-parse", "--short", "HEAD")
        add_two_lines_to_the_readme(root, bead="bd-1")
        result = _gate(root, "bd-1")
        assert result.ownership is not None
        comparison = ownership_payload(result.ownership)["comparison"]
        assert comparison == {"revision": fork, "compared": True, "reason": None}
        assert (
            f"compared against {fork}, where main..HEAD begins: a finding that holds there "
            "too, by its kind, rule, severity, node, files and message, is present before "
            "this commit and owned by no bead"
        ) in ownership_sentences(result.ownership)


class TestTheBaseRunLeavesNothingBehind:
    def test_the_checkout_of_the_base_is_removed(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        add_two_lines_to_the_readme(root, bead="bd-1")
        before = git(root, "worktree", "list", "--porcelain")
        _gate(root, "bd-1")
        assert git(root, "worktree", "list", "--porcelain") == before

    def test_the_verdict_and_the_steps_are_the_ones_without_a_tracker(
        self, tmp_path: Path
    ) -> None:
        root = _project(tmp_path)
        add_two_lines_to_the_readme(root, bead="bd-1")
        with_tracker = _gate(root, "bd-1")
        without = run_ci_gate(root, fail_on=None, hub_exports=[], no_reindex=False)
        assert with_tracker.ok == without.ok
        assert [s.status for s in with_tracker.steps] == [s.status for s in without.steps]
        assert with_tracker.findings == without.findings

    def test_no_base_run_when_no_finding_is_on_a_claimed_bead_s_files(
        self, tmp_path: Path
    ) -> None:
        root = _indexed(tmp_path)
        (root / "src" / "delta" / "delta.py").write_text("x = 2\n", encoding="utf-8")
        git(root, "add", "src/delta/delta.py")
        git(root, "commit", "-q", "-m", "delta", "-m", "Bead: bd-1")
        asked: list[str] = []

        def at_base(base: str) -> BaseFindings:
            asked.append(base)
            return BaseFindings(revision="x")

        ownership = derive_gate_ownership(
            root,
            findings=[_on(README)],
            tracker=_Tracker("bd-1"),
            findings_at=at_base,
        )
        assert asked == []
        assert [o.verdict for o in ownership.owners] == [UNATTRIBUTED]
        assert ownership_payload(ownership)["comparison"] is None


def _on(path: str, *, why: str = "something", line: int | None = None) -> Finding:
    location: dict[str, object] = {"file": path}
    if line is not None:
        location["line"] = line
    return {
        "kind": "lint",
        "rule": "a-rule",
        "severity": "error",
        "locations": [location],
        "why": why,
        "remediation": None,
    }


def _touched(tmp_path: Path) -> Path:
    root = _indexed(tmp_path)
    add_two_lines_to_the_readme(root, bead="bd-1")
    return root


class TestHowAFindingIsMatched:
    def test_two_alike_at_head_and_one_at_the_base_is_one_of_each(self, tmp_path: Path) -> None:
        root = _touched(tmp_path)
        ownership = derive_gate_ownership(
            root,
            findings=[_on(README), _on(README)],
            tracker=_Tracker("bd-1"),
            findings_at=lambda _base: BaseFindings(revision="abc", findings=(_on(README),)),
        )
        assert sorted(o.verdict for o in ownership.owners) == [OWNED, PRESENT_BEFORE]

    def test_a_line_or_a_count_that_moved_is_the_same_finding(self, tmp_path: Path) -> None:
        root = _touched(tmp_path)
        ownership = derive_gate_ownership(
            root,
            findings=[_on(README, why="12 of 40 read", line=14)],
            tracker=_Tracker("bd-1"),
            findings_at=lambda _base: BaseFindings(
                revision="abc", findings=(_on(README, why="11 of 38 read", line=12),)
            ),
        )
        assert [o.verdict for o in ownership.owners] == [PRESENT_BEFORE]

    def test_a_different_message_on_the_same_file_is_a_new_finding(self, tmp_path: Path) -> None:
        root = _touched(tmp_path)
        ownership = derive_gate_ownership(
            root,
            findings=[_on(README, why="missing — Features, Overview")],
            tracker=_Tracker("bd-1"),
            findings_at=lambda _base: BaseFindings(
                revision="abc", findings=(_on(README, why="missing — Features"),)
            ),
        )
        assert [o.verdict for o in ownership.owners] == [OWNED]

    def test_a_base_that_could_not_be_read_compares_nothing(self, tmp_path: Path) -> None:
        root = _touched(tmp_path)
        ownership = derive_gate_ownership(
            root,
            findings=[_on(README)],
            tracker=_Tracker("bd-1"),
            findings_at=lambda _base: BaseFindings(revision="abc", reason="it could not"),
        )
        assert [o.verdict for o in ownership.owners] == [NOT_COMPARED]
        assert not ownership.none_owned
        sentences = ownership_sentences(ownership)
        assert (
            "not compared against the base: it could not; a finding on a claimed bead's "
            "files may be present before this commit"
        ) in sentences
        assert (
            "bd-1: 1 finding(s) on the files its commits changed, not compared against the base"
        ) in sentences

    def test_no_run_over_the_base_supplied_compares_nothing(self, tmp_path: Path) -> None:
        root = _touched(tmp_path)
        ownership = derive_gate_ownership(root, findings=[_on(README)], tracker=_Tracker("bd-1"))
        assert [o.verdict for o in ownership.owners] == [NOT_COMPARED]
        comparison = ownership_payload(ownership)["comparison"]
        assert comparison == {
            "revision": None,
            "compared": False,
            "reason": "nothing ran the gate's steps over the base",
        }


class TestABaseTheGateCannotRead:
    def test_a_shallow_clone_names_its_base_unread(self, tmp_path: Path) -> None:
        root = _project(tmp_path)
        drop_the_heading(root, bead="bd-1")
        clone = tmp_path / "shallow"
        git(
            tmp_path,
            "clone",
            "-q",
            "--depth",
            "1",
            "--no-single-branch",
            f"file://{root}",
            str(clone),
        )
        result = _gate(clone, "bd-1")
        assert _verdict(result, rule=SECTION_RULE, node=INTRODUCED_NODE) == NOT_COMPARED
        assert result.ownership is not None
        comparison = ownership_payload(result.ownership)["comparison"]
        assert isinstance(comparison, dict)
        assert comparison["compared"] is False
        assert comparison["reason"] == (
            "git names no commit HEAD shares with origin/main, and this clone is shallow"
        )

    def test_a_step_that_raised_over_the_base_compares_nothing(self, tmp_path: Path) -> None:
        from beadloom.application.gate_base_run import findings_at_base
        from beadloom.application.gate_step import GateStep

        root = _touched(tmp_path)

        def raising_steps(_root: Path) -> list[GateStep]:
            return [GateStep("lint", passed=False, error="RuntimeError: boom")]

        found = findings_at_base(root, "main", run_steps=raising_steps)
        assert found.reason is not None
        assert found.reason.startswith("the step(s) lint raised over ")
        assert found.findings == ()
