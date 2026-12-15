"""The hub reads the same UTC instant in both the clock and satellite provenance."""

from __future__ import annotations

import pytest

from beadloom.graph.federation import aggregate_exports


@pytest.mark.parametrize("clock", ["2026-10-21T00:00:00Z", "2026-10-21T02:00:00+02:00"])
def test_utc_suffixes_give_the_same_age_and_preserve_the_original_text(clock: str) -> None:
    timestamps = {
        "utc": "2026-10-20T23:59:30.000000Z",
        "offset": "2026-10-21T01:59:30+02:00",
    }
    graph = aggregate_exports(
        [{"repo": repo, "exported_at": stamp} for repo, stamp in timestamps.items()],
        now=clock,
    )

    assert {row["repo"]: row["age_seconds"] for row in graph.repos} == {
        "utc": 30,
        "offset": 30,
    }
    assert {row["repo"]: row["exported_at"] for row in graph.repos} == timestamps


@pytest.mark.parametrize(
    "bad",
    [
        "2026-10-21Z",
        "2026-10-21T00:00:00+02:00Z",
        "2026-10-21T00:00:00ZZ",
        "2026-10-21T00:00:00XZ",
        "2026-10-21T00:00:00.Z",
        "invalidZ",
    ],
)
def test_a_malformed_timestamp_does_not_acquire_an_age(bad: str) -> None:
    graph = aggregate_exports([{"repo": "web", "exported_at": bad}], now="2026-10-21T01:00:00")
    assert graph.repos[0]["age_seconds"] is None
