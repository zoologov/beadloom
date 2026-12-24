"""Acceptance driver for an installed distribution in disposable Git projects."""

from __future__ import annotations

import json
from functools import partial
from pathlib import Path

from tests.support.order_journey import Orders
from tests.support.work_process import console_request, stdio_request


def exercise(directory: Path, executable: Path, route: str):
    """Call a new CLI or MCP process for every read and every guarded action."""
    directory.mkdir()
    api = {"cli": console_request, "mcp": stdio_request}[route]
    js = route == "mcp"
    case = Orders(
        directory,
        language="javascript" if js else "python",
        first="bob" if js else "alice",
        second="alice" if js else "bob",
        custom_hooks=js,
        linked=js,
        transport=partial(api, executable=executable),
    )
    try:
        case.resume(case.handoff())
        for label in ("B", "C"):
            case.implement(label)
            case.review(label)
        receipt = case.complete()
        assert receipt["outcome"] == "ok"
    finally:
        report = {
            "route": route,
            "tasks": case.case.ids,
            "actors": [case.first, case.second],
            "versions": case.versions,
            "measurements": case.results,
            "trace": case.trace,
        }
        (directory / "trace.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def decisions(report):
    """Compare decisions, including refusals, independently of checkouts and identities."""
    return [{k: v for k, v in row.items() if k != "actor"} for row in report["trace"]]


if __name__ == "__main__":
    import argparse
    import sys

    import beadloom

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--console", type=Path, default=Path(sys.executable).with_name("beadloom"))
    options = parser.parse_args()
    base = options.directory.resolve()
    base.mkdir(exist_ok=False)
    sys.stdout.write(f"Library {beadloom.__file__}\n")
    runs = [exercise(base / route, options.console.resolve(), route) for route in ("cli", "mcp")]
    left, right = runs
    assert left["tasks"] == right["tasks"]
    assert left["actors"] == right["actors"][::-1]
    assert left["measurements"] == right["measurements"]
    assert decisions(left) == decisions(right)
    sys.stdout.write(f"Matching decisions per transport {len(decisions(left))}\n")
