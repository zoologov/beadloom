"""Pair the public workflow scenarios with the approved titles and example rows.

The neighbouring suite execution check runs every declared scenario and rejects skips.
This comparison also detects a missing title, a duplicate binding and changed row values
when the total number of passing tests remains unchanged.
"""

from __future__ import annotations

import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest
from pytest_bdd.feature import get_features

from tests.support.repository_root import REPO_ROOT, TESTS_ROOT

Case = tuple[str, str, tuple[tuple[str, str], ...]]


def _cases(*paths: Path) -> Counter[Case]:
    result: Counter[Case] = Counter()
    for feature in get_features([str(path) for path in paths]):
        for scenario in feature.scenarios.values():
            if scenario.templated:
                for examples in scenario.examples:
                    for context in examples.as_contexts():
                        result[scenario.name, scenario.keyword, tuple(context.items())] += 1
            else:
                result[scenario.name, scenario.keyword, ()] += 1
    return result


class _Bindings:
    """Collect actual pytest-bdd rows, including modules outside work-flow."""

    def pytest_collection_finish(self, session: pytest.Session) -> None:
        rows = []
        for item in session.items:
            scenario = getattr(getattr(item, "obj", None), "__scenario__", None)
            if scenario is None:
                continue
            params = getattr(getattr(item, "callspec", None), "params", {})
            rows.append((scenario.name, scenario.keyword, params.get("_pytest_bdd_example", {})))
        Path(sys.argv[1]).write_text(json.dumps(rows), encoding="utf-8")


def _collected(report: Path) -> Counter[Case]:
    # A test selection on the outer process must not hide a missing step module.
    result = subprocess.run(  # noqa: S603 - this module's read-only collection entry point
        [sys.executable, "-m", __name__, str(report)],
        cwd=REPO_ROOT,
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=False,
    )
    assert result.returncode == 0, (result.stdout, result.stderr)
    rows = json.loads(report.read_text(encoding="utf-8"))
    return Counter((name, keyword, tuple(row.items())) for name, keyword, row in rows)


def test_each_approved_workflow_case_is_bound_once(tmp_path: Path) -> None:
    plan = REPO_ROOT / ".claude/development/docs/features/BDL-085"
    delivery = _cases(plan / "hand-off.feature")
    process = _cases(plan / "agent-flow.feature")
    expected = delivery + process
    titles = {name for name, _, _ in expected}
    assert (len(titles), delivery.total(), process.total()) == (54, 21, 116)
    for suite in (_cases(TESTS_ROOT / "acceptance"), _collected(tmp_path / "cases.json")):
        bindings = Counter({case: n for case, n in suite.items() if case[0] in titles})
        assert bindings == expected, {"missing": expected - bindings, "extra": bindings - expected}


if __name__ == "__main__":
    raise SystemExit(
        pytest.main(
            ["--collect-only", "-qq", "-p", "no:cacheprovider", "tests/acceptance"],
            plugins=[_Bindings()],
        )
    )
