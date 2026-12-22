"""A verdict concerns the work on the blocking edges of a dedicated review."""

from __future__ import annotations

from itertools import permutations

import pytest

from beadloom.application import review_brief as review


def test_refusal_retains_the_known_assignee_without_the_account() -> None:
    outcome = review.release_notes([review.AuthorNote("CHECKPOINT: withheld")], bead_author="Lee")
    assert outcome.refused_reason
    assert not outcome.released
    assert outcome.bead_assignee == "Lee"


def _row(task: str, role: str, actor: object, *links: str) -> dict[str, object]:
    return {
        "id": task,
        "assignee": actor,
        "description": f"epic: sample\nrole: {role}",
        "dependencies": [{"id": key, "dependency_type": "blocks"} for key in links],
    }


def _release(*rows: dict[str, object], author: str = "Lee") -> review.ReleaseOutcome:
    by_id = {row["id"]: row for row in rows}
    work = review.resolve_reviewed_work(rows[0], lambda ids: [by_id[i] for i in ids if i in by_id])
    owner = rows[0]["assignee"]
    return review.release_notes(
        [review.AuthorNote("REVIEW PASSED: independent of Sam", author)],
        bead_author=owner if isinstance(owner, str) else "",
        reviewed_work=work,
    )


def test_direct_review_uses_structured_role_and_stops_at_the_developer() -> None:
    assignment = _row("r", "review", "Lee", "d")
    assignment.update(description="Check the result", metadata={"beadloom_role": "review"})
    outcome = _release(assignment, _row("d", "dev", "Sam", "unrelated"), author=" LEE ")
    assert outcome.independence_note is None
    assert outcome.reviewed_work is not None
    assert [row.bead_id for row in outcome.reviewed_work.assignments] == ["d"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("metadata", '{"beadloom_role":"test"}'),
        ("metadata", {"beadloom_project": None}),
        ("metadata", {"beadloom_item": False}),
        ("metadata", {"beadloom_role": 3}),
        ("description", {"role": "dev"}),
        ("dependency_count", False),
        ("dependencies", {}),
    ],
)
def test_linked_assignments_must_carry_valid_fields(field: str, value: object) -> None:
    dev = _row("d", "dev", "Pat")
    dev[field] = value
    outcome = _release(_row("r", "review", "Lee", "d"), dev)
    assert outcome.independence_note


def test_bd_list_edge_metadata_is_not_assignment_metadata() -> None:
    root = _row("r", "review", "Lee", "t")
    test = _row("t", "test", "Sam")
    test["dependencies"] = [
        {"issue_id": "t", "depends_on_id": "d", "type": "blocks", "metadata": "{}"}
    ]
    assert _release(root, test, _row("d", "dev", "Pat")).independence_note is None


@pytest.mark.parametrize("kind", ["blocks ", " Blocks", "BLOCKS", "blocks\n"])
def test_a_malformed_link_cannot_be_ignored_beside_a_valid_blocker(kind: str) -> None:
    root = _row("r", "review", "Lee")
    root["dependencies"] = [
        {"id": "d", "dependency_type": "blocks"},
        {"id": "other", "dependency_type": kind},
    ]
    assert _release(root, _row("d", "dev", "Pat")).independence_note


def test_legitimate_nonblocking_links_do_not_define_the_review_subject() -> None:
    root = _row("r", "review", "Lee")
    root["dependencies"] = [
        {"id": "d", "dependency_type": "blocks"},
        {"id": "p", "dependency_type": "parent-child"},
        {"id": "x", "dependency_type": "related"},
    ]
    assert _release(root, _row("d", "dev", "Pat")).independence_note is None


def test_each_level_reads_only_its_explicit_blockers_once() -> None:
    root = _row("r", "review", "Lee", "t", "u")
    rows = {
        "t": _row("t", "test", "Alex", "d", "s"),
        "u": _row("u", "test", "Sam", "d"),
        "d": _row("d", "dev", "Pat", "unrelated"),
        "s": _row("s", "dev", "Robin"),
    }
    calls: list[tuple[str, ...]] = []

    def lookup(ids: tuple[str, ...]) -> list[dict[str, object]]:
        calls.append(ids)
        return [rows[key] for key in reversed(ids)]

    work = review.resolve_reviewed_work(root, lookup)
    assert work and not work.finding
    assert {row.bead_id for row in work.assignments} == set(rows)
    assert calls == [("t", "u"), ("d", "s")]


@pytest.mark.parametrize("ids", [("d",), ("d", "d"), ("d", "x"), ("d", "s", "x")])
def test_the_exact_set_of_assignments_must_match(ids: tuple[str, ...]) -> None:
    root = _row("r", "review", "Lee", "d", "s")
    work = review.resolve_reviewed_work(root, lambda _: [_row(i, "dev", "Pat") for i in ids])
    assert work and work.finding


@pytest.mark.parametrize(
    ("tester", "other", "author"),
    [
        ("Lee", "Robin", "Lee"),
        ("Sam", "lee ", "Lee"),
        ("Sam", "Robin", "Pat"),
        ("Sam", "Robin", "stranger"),
        ("Sam", "Robin", ""),
        (None, "Robin", "Lee"),
        ("Sam", " ", "Lee"),
        ("Sam", 123, "Lee"),
    ],
)
def test_all_assignments_must_name_distinct_parties_from_the_actual_reviewer(
    tester: object, other: object, author: str
) -> None:
    outcome = _release(
        _row("r", "review", "Lee", "t"),
        _row("t", "test", tester, "d", "other"),
        _row("d", "dev", "Pat"),
        _row("other", "dev", other),
        author=author,
    )
    assert outcome.released
    assert outcome.independence_note


@pytest.mark.parametrize(
    "rows",
    [
        [_row("r", "review", "Lee")],
        [_row("r", "review", None, "d"), _row("d", "dev", "Sam")],
        [_row("r", "review", "Lee", "d", "missing"), _row("d", "dev", "Sam")],
        [_row("r", "review", "Lee", "d", "d"), _row("d", "dev", "Sam")],
        [_row("r", "review", "Lee", "t"), _row("t", "test", "Sam")],
        [_row("r", "review", "Lee", "t"), _row("t", "test", "Sam", "r")],
        [_row("r", "review", "Lee", "d"), _row("d", "dev", "Sam", "r")],
        [
            _row("r", "review", "Lee", "d", "s"),
            _row("d", "dev", "Sam", "s"),
            _row("s", "dev", "Al", "d"),
        ],
        [
            dict(_row("r", "review", "Lee", "d"), dependency_count=2),
            _row("d", "dev", "Al"),
        ],
        [_row("r", "review", "Lee", "x"), _row("x", "other", "Sam")],
        [_row("r", "review", "Lee", "x"), _row("x", "dev\nrole: test", "Sam")],
        [dict(_row("r", "review", "Lee"), metadata={"beadloom_role": "dev"})],
        [dict(_row("r", "review", "Lee"), dependencies=[{"id": "p", "type": "parent-child"}])],
    ],
)
def test_incomplete_or_conflicting_links_cannot_confirm_independence(
    rows: list[dict[str, object]],
) -> None:
    outcome = _release(*rows)
    assert outcome.independence_note
    assert outcome.reviewed_work is not None
    assert outcome.reviewed_work.finding or rows[0]["assignee"] is None


@pytest.mark.parametrize("position", [0, 1])
def test_an_unassigned_verdict_cannot_hide_behind_another_round(position: int) -> None:
    work = review.resolve_reviewed_work(
        _row("r", "review", "Lee", "d"), lambda _: [_row("d", "dev", "Pat")]
    )
    actors = ["Lee", "Lee"]
    actors[position] = "stranger"
    outcome = review.release_notes(
        [
            review.AuthorNote("REVIEW ISSUES: first", actors[0], "2026-01-03T10:00:00Z"),
            review.AuthorNote("REVIEW PASSED: second", actors[1], "2026-01-03T11:00:00Z"),
        ],
        bead_author="Lee",
        reviewed_work=work,
    )
    assert outcome.independence_note
    assert outcome.latest_verdict_marker == "REVIEW PASSED"
    assert outcome.latest_verdict_author == actors[1]


def test_no_review_inferred_from_title_epic_notes_or_assignee() -> None:
    row = _row("r", "dev", "codex:review:s", "d")
    row.update(title="Review", notes="role: review")
    assert _release(row).independence_note is None


@pytest.mark.parametrize(
    "description",
    ["A reviewer can mention role: review in prose", "role: dev", "role: coordinator"],
)
def test_ordinary_work_stays_on_the_direct_route(description: str) -> None:
    row = _row("r", "dev", "Lee", "d")
    row.update(description=description)
    outcome = _release(row, author="Alice")
    assert outcome.reviewed_work is None
    assert outcome.independence_note is None


@pytest.mark.parametrize("key", ["beadloom_project", "beadloom_item", "beadloom_operation"])
@pytest.mark.parametrize("direct", [True, False])
def test_explicit_context_conflicts_across_the_whole_path_disable_independence(
    key: str, direct: bool
) -> None:
    root = _row("r", "review", "Lee", "d" if direct else "t")
    root["metadata"] = {key: "sample"}
    test = _row("t", "test", "Sam", "d")
    dev = _row("d", "dev", "Pat")
    dev["metadata"] = {key: "second"}
    result = _release(root, test, dev)
    assert result.independence_note and key in result.independence_note
    dev["metadata"] = {key: "sample"}
    assert _release(root, test, dev).independence_note is None
    if not direct:
        test["metadata"] = {key: "second"}
        assert _release(root, test, dev).independence_note


@pytest.mark.parametrize("position", [0, 1, 2])
@pytest.mark.parametrize("field", ["description", "design", "notes"])
@pytest.mark.parametrize("declaration", ["epic", "feature"])
def test_formal_key_conflicts_on_any_assignment_are_reported(
    position: int, field: str, declaration: str
) -> None:
    rows = [
        _row("r", "review", "Lee", "t"),
        _row("t", "test", "Sam", "d"),
        _row("d", "dev", "Pat"),
    ]
    row = rows[position]
    row["metadata"] = {"beadloom_item": "sample"}
    row[field] = f"{row.get(field, '')}\n{declaration}: OTHER-02"
    outcome = _release(*rows)
    assert outcome.independence_note and "beadloom_item" in outcome.independence_note


def test_legacy_declarations_cannot_name_different_work_even_without_metadata() -> None:
    root = _row("r", "review", "Lee", "d")
    dev = _row("d", "dev", "Pat")
    dev["description"] = "feature: other\nrole: dev"
    assert _release(root, dev).independence_note


@pytest.mark.parametrize(
    ("field", "bad"),
    [
        ("beadloom_project", "invalid value"),
        ("beadloom_assignment", "a/b"),
        ("beadloom_assignment", 2),
        ("beadloom_operation", 1),
        ("beadloom_operation", "hidden token"),
        ("beadloom_format", 1),
        ("beadloom_format", "2"),
        ("beadloom_role", "DEV"),
        ("beadloom_role", "dev "),
        ("beadloom_item", "a.b"),
    ],
)
def test_present_tracker_markers_follow_the_snapshot_schema(field: str, bad: object) -> None:
    root = _row("r", "review", "Lee", "d")
    dev = _row("d", "dev", "Pat")
    root["description"] = "role: review"
    dev.update(description="role: dev", metadata={field: bad})
    outcome = _release(root, dev)
    assert outcome.independence_note
    assert "hidden token" not in repr(outcome)


def test_assignment_ids_are_unique_per_task_and_may_recur_on_a_shared_path() -> None:
    root = _row("r", "review", "Lee", "t", "d")
    test = _row("t", "test", "Sam", "d", "s")
    dev = _row("d", "dev", "Pat")
    second = _row("s", "dev", "Pat")
    rows = [root, test, dev, second]
    for row in rows:
        row["metadata"] = {
            "beadloom_project": "proj.name",
            "beadloom_item": "sample",
            "beadloom_format": "1",
            "beadloom_assignment": f"logical.{row['id']}",
            "beadloom_operation": "private.op",
        }
    valid = _release(*rows)
    assert valid.independence_note is None
    assert "private.op" not in repr(valid)
    second["metadata"] = {"beadloom_assignment": "logical.d"}
    assert _release(*rows).independence_note


def test_expanded_snapshot_and_record_for_one_task_must_name_one_assignment() -> None:
    root = _row("r", "review", "Lee", "d")
    root["dependencies"] = [
        {"id": "d", "dependency_type": "blocks", "metadata": {"beadloom_assignment": "old"}}
    ]
    dev = _row("d", "dev", "Pat")
    dev["metadata"] = {"beadloom_assignment": "new"}
    assert _release(root, dev).independence_note


def test_verdict_order_uses_instants_and_the_latest_decision_can_be_negative() -> None:
    outcome = review.release_notes(
        [
            review.AuthorNote("REVIEW FINDINGS: blocked", "dev", "2026-01-03T10:00:00Z"),
            review.AuthorNote("REVIEW PASSED: old", "Sam", "2026-01-03T11:00:00+02:00"),
            review.AuthorNote("COMPLETED: REVIEW PASSED: old", "Sam"),
        ],
        bead_author="dev",
    )
    assert outcome.verdict_marker == "REVIEW PASSED"
    assert outcome.verdict_author == "Sam"
    assert outcome.latest_verdict_marker == "REVIEW FINDINGS"
    assert outcome.latest_verdict_author == "dev"
    assert outcome.independence_note


@pytest.mark.parametrize("times", [(10, 10, 11), (10, 11, 11), (10, 11, 11, 12), (10, 10, 11, 11)])
def test_ties_only_hide_the_affected_endpoint_in_every_permutation(times: tuple[int, ...]) -> None:
    notes = [
        review.AuthorNote(
            "REVIEW ISSUES: latest" if i == len(times) - 1 else "REVIEW PASSED: old",
            f"reviewer-{i}",
            f"2026-01-03T{hour}:00:00Z",
            f"id-{i}",
        )
        for i, hour in enumerate(times)
    ]
    first = notes[0] if times.count(min(times)) == 1 else None
    last = notes[-1] if times.count(max(times)) == 1 else None
    for ordering in permutations(notes):
        outcome = review.release_notes(ordering, bead_author="dev")
        assert outcome.independence_note
        assert outcome.verdict_marker == ("REVIEW PASSED" if first else None)
        assert outcome.verdict_author == (first.author if first else "")
        assert outcome.verdict_created == (first.created if first else "")
        assert outcome.verdict_comment_id == (first.comment_id if first else "")
        assert outcome.latest_verdict_marker == ("REVIEW ISSUES" if last else None)
        assert outcome.latest_verdict_author == (last.author if last else "")
        assert outcome.latest_verdict_created == (last.created if last else "")
        assert outcome.latest_verdict_comment_id == (last.comment_id if last else "")


@pytest.mark.parametrize(
    "time", ["", "invalid", "2026-01-03T10:00:00", "2026-01-03T11:00:00+01:00"]
)
def test_no_decision_order_invented_for_a_tie_or_unknown_time(time: str) -> None:
    outcome = review.release_notes(
        [
            review.AuthorNote("REVIEW PASSED: old", "Sam", "2026-01-03T10:00:00Z"),
            review.AuthorNote("REVIEW ISSUES: newer?", "Sam", time),
        ],
        bead_author="dev",
    )
    assert outcome.released
    assert outcome.independence_note
    assert outcome.latest_verdict_marker is None
