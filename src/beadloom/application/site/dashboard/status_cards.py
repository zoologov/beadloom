# beadloom:domain=application
# beadloom:feature=site-generation
"""Dashboard status cards — compact, threshold-colored per metric group (BEAD-10).

Thresholds live here in Python (the card ``status`` is data); the frontend only
paints the color. Card values are taken verbatim from the gate figures already
computed — no new metric is invented.
"""

from __future__ import annotations

from beadloom.application.doctor import not_run_clauses
from beadloom.application.site.dashboard._common import (
    _DEBT_ALERT_SEVERITY,
    _as_float,
    _as_int,
)
from beadloom.infrastructure.repository import StaleCount


def _card(
    group: str, label: str, status: str, value: str, detail: str
) -> dict[str, object]:
    """Build one status card; ``status`` is the deterministic severity (color)."""
    return {
        "group": group,
        "label": label,
        "status": status,
        "value": value,
        "detail": detail,
    }


def _lint_card(d: dict[str, object]) -> dict[str, object]:
    errors = _as_int(d.get("errors", 0))
    warnings = _as_int(d.get("warnings", 0))
    status = "error" if errors else ("warn" if warnings else "ok")
    return _card(
        "lint",
        "Lint",
        status,
        str(d.get("violations", 0)),
        f"{errors} errors, {warnings} warnings",
    )


def _debt_card(d: dict[str, object]) -> dict[str, object]:
    sev = str(d.get("severity", ""))
    status = "error" if sev in _DEBT_ALERT_SEVERITY else (
        "warn" if sev == "medium" else "ok"
    )
    return _card(
        "debt",
        "Debt",
        status,
        f"{d.get('debt_score', 0)} / 100",
        sev or "clean",
    )


def _docs_card(d: dict[str, object]) -> dict[str, object]:
    stale = _as_int(d.get("stale", 0))
    coverage = _as_float(d.get("coverage_pct", 0.0))
    status = "warn" if stale else ("warn" if coverage < 80.0 else "ok")
    # Recorded: `gate_metrics` reads the count from the index (`beadloom-r9t5`).
    tally = StaleCount.of_pairs(stale, recorded=True)
    return _card(
        "docs",
        "Docs",
        status,
        f"{coverage}% covered",
        # The noun the alert beside it and `sync-check` both use: these are
        # doc-code pairs, and the card printed the number with none.
        f"{tally.count} {tally.stale_word} of {d.get('tracked_pairs', 0)} tracked "
        f"{tally.noun}(s)",
    )


def _doctor_card(d: dict[str, object]) -> dict[str, object]:
    """The Gate's verdict on doctor's run, with the checks it did not run, or ran in part.

    A check not run fails nothing, so the verdict stays ``PASS`` over it, and it is no
    clean result either, so the card is not ``ok``: the value carries the Gate's word
    beside the verdict and the detail names the checks, as ``beadloom ci`` prints its
    doctor step (BDL-UX #384, ``beadloom-zw6d``). A check partly run is counted the same
    way beside it, after the checks not run, and the detail's clauses are the closing
    line's own text, written by :func:`~beadloom.application.doctor.not_run_clauses`
    (BDL-UX #387, ``beadloom-2hd2``).
    """
    errors = _as_int(d.get("errors", 0))
    warnings = _as_int(d.get("warnings", 0))
    not_run = _as_int(d.get("not_run", 0))
    partly_run = _as_int(d.get("partly_run", 0))
    status = "error" if errors else ("warn" if warnings or not_run or partly_run else "ok")
    verdict = "PASS" if d.get("passed") else "FAIL"
    if not_run:
        verdict += f", {not_run} not run"
    if partly_run:
        verdict += f", {partly_run} partly run"
    detail = f"{errors} errors, {warnings} warnings" + not_run_clauses(
        _names(d.get("not_run_checks")), _names(d.get("partly_run_checks"))
    )
    return _card("doctor", "Doctor", status, verdict, detail)


def _names(value: object) -> list[str]:
    """The names a figure lists; none for a value that is no list."""
    return [str(name) for name in value] if isinstance(value, list) else []


def _federated_card(rollup: dict[str, object]) -> dict[str, object]:
    verdicts = rollup.get("contract_verdicts", {})
    counts = verdicts if isinstance(verdicts, dict) else {}
    breaking = int(counts.get("breaking", 0))
    drift = int(counts.get("drift", 0))
    status = "error" if breaking else ("warn" if drift else "ok")
    return _card(
        "federated",
        "Contracts",
        status,
        f"{rollup.get('contract_count', 0)} contracts",
        f"{breaking} breaking, {drift} drift",
    )


def _build_status_cards(
    lint_data: dict[str, object],
    debt_data: dict[str, object],
    docs_data: dict[str, object],
    doctor_data: dict[str, object],
    rollup: dict[str, object] | None,
) -> list[dict[str, object]]:
    """Compact, threshold-colored cards per metric group (deterministic order).

    Thresholds live here in Python (the card ``status`` is data); the frontend
    only paints the color. Card values are taken verbatim from the gate figures
    already computed — no new metric is invented.
    """
    cards = [
        _lint_card(lint_data),
        _debt_card(debt_data),
        _docs_card(docs_data),
        _doctor_card(doctor_data),
    ]
    if rollup is not None:
        cards.append(_federated_card(rollup))
    return cards
