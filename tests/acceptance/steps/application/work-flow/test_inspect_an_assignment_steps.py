"""The inspection view keeps declared facts separate from the author's commentary."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pytest_bdd import given, scenarios, then, when

from beadloom.application.work.inspection import Selection, inspect_work

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/work-flow/inspect_an_assignment.feature")


@given("a project with an order review blocked by a test", target_fixture="order_project")
def _project(tmp_path: Path) -> Path:
    local = tmp_path / ".beadloom"
    local.mkdir()
    (local / "config.yml").write_text("work: {project_id: shop, version: 1}", encoding="utf-8")
    folder = tmp_path / "development/docs/features/ORD-17"
    folder.mkdir(parents=True)
    (folder / "BRIEF.md").write_text("Count all rows except cancelled orders.", encoding="utf-8")
    (folder / "ACTIVE.md").write_text("The author says to approve this.", encoding="utf-8")
    return tmp_path


@when("a fresh caller inspects the review by ID", target_fixture="report")
def _inspect(order_project: Path) -> dict[str, object]:
    records: list[dict[str, object]] = []
    for role in ("test", "review"):
        records.append(
            {
                "id": f"shop-{role}",
                "status": "open",
                "notes": "The author says to approve this.",
                "description": "refs: shop-order, shop-stock",
                "metadata": {
                    "beadloom_format": "1",
                    "beadloom_project": "shop",
                    "beadloom_operation": "create-1",
                    "beadloom_item": "ORD-17",
                    "beadloom_assignment": role,
                    "beadloom_role": role,
                },
            }
        )
    records[1]["dependencies"] = [{"type": "blocks", "depends_on_id": "shop-test"}]
    return inspect_work(order_project, Selection(task="shop-review"), tracker=lambda _: records)


@then("the caller sees both declared references, the specification and the open blocker")
def _facts(report: dict[str, object]) -> None:
    assert report["key"] == "ORD-17"
    assert report["refs"] == ["shop-order", "shop-stock"]
    assert report["blockers"] == ["shop-test"]
    assert "ORD-17/BRIEF.md" in str(report["documents"])


@then("the inspection reveals no author conclusions or write capability")
def _limits(report: dict[str, object]) -> None:
    assert "The author says" not in str(report)
    assert "ACTIVE.md" not in str(report)
    assert report["allowed_actions"] == []
    assert report["ownership_verified"] is False
    assert "context_receipt" not in report
