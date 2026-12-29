"""Apply the release-only decision to path inventories with the original scope checker."""

# beadloom:feature=ci-gate
from __future__ import annotations

from typing import Any

from pytest_bdd import given, scenarios, then, when

from tests.support.package_under_test import SHIPPED_FROM

scenarios("../../../application/ci-gate/delivery_scope.feature")

PAIR = ("src/beadloom/__init__.py", "src/beadloom/doc_sync/surface.py")
ADJACENT = "src/beadloom/doc_sync/nearby.py"


@given("the approved version and flow signature changes", target_fixture="paths")
def _pair() -> list[str]:
    return list(PAIR)


@given("a new file beside the signature reader")
def _adjacent(paths: list[str]) -> None:
    paths.append(ADJACENT)


@when("the release check applies the reviewed scope decision", target_fixture="report")
def _decision(paths: list[str]) -> dict[str, Any]:
    from ops.delivery import check_delivery_scope as delivery

    base = {path: delivery.File("100644", delta.before) for path, delta in delivery.PAIR.items()}
    head = delivery.reference_files(SHIPPED_FROM)
    base.update(head)
    for path in paths:
        head[path] = (
            delivery.File("100644", delivery.PAIR[path].after)
            if path in PAIR
            else delivery.File("100644", "a" * 64)
        )
    return delivery.assess(SHIPPED_FROM, base, head)


@then("the two original findings remain visible")
def _raw(report: dict[str, Any]) -> None:
    assert {row["path"] for row in report["raw_findings"]} >= set(PAIR)
    assert {row["path"] for row in report["verified_deltas"]} == set(PAIR)
    assert report["tables"] == 22
    assert report["doc_sync_exclusions"] == 3


@then("the pair leaves no outstanding finding")
def _clean(report: dict[str, Any]) -> None:
    assert report["remaining_findings"] == []
    assert not report["blocked"]


@then("the adjacent file blocks the delivery")
def _blocked(report: dict[str, Any]) -> None:
    assert [row["path"] for row in report["remaining_findings"]] == [ADJACENT]
    assert report["blocked"]
