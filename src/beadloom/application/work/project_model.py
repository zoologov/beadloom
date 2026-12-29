"""Project-local outcomes, issue numbers and append-only disposition history."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from typing import TYPE_CHECKING

from beadloom.application.work.plan_model import canonical
from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.transfer_model import Issue

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.tracker import ProjectChange

OPEN = {"open", "reopened"}
DECISIONS = {"fixed", "excluded", "deferred", "duplicate", "reopened"}
MAX_NUMBER = 999999


def identifier(text: str) -> bool:
    return bool(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", text))


@dataclass(frozen=True)
class Outcome:
    id: str
    title: str
    priority: str
    decision: str


@dataclass(frozen=True)
class Historical:
    number: int
    title: str
    severity: str
    status: str
    body: str
    keys: tuple[str, ...] = ()


@dataclass(frozen=True)
class Resolution:
    number: int
    status: str
    reason: str
    owner: str
    evidence: str
    candidate: str
    revisit: str = ""
    duplicate_of: int | None = None


@dataclass(frozen=True)
class Observation:
    day: str
    key: str
    task: str
    candidate: str
    environment: str
    issue: Issue


@dataclass(frozen=True)
class Verdict:
    day: str
    decision: Resolution


@dataclass
class Entry:
    number: int
    title: str
    severity: str
    status: str
    original: str = ""
    keys: list[str] = field(default_factory=list)
    history: list[Observation | Verdict] = field(default_factory=list)

    def link(self, key: str) -> None:
        if key not in self.keys:
            self.keys.append(key)
            self.keys.sort()


@dataclass
class Milestone:
    outcome: str
    tasks: list[str]
    status: str


@dataclass(frozen=True)
class IssueFact:
    observed: str
    expected: str
    candidate: str
    evidence_id: str | None


@dataclass(frozen=True)
class IssueRecord:
    number: int
    path: str
    digest: str
    observations: tuple[IssueFact, ...]


@dataclass(frozen=True)
class Report:
    numbers: tuple[int, ...]
    blocking: tuple[int, ...]
    digest: str
    versions: tuple[tuple[str, str], ...] = ()
    records: tuple[IssueRecord, ...] = ()
    item_digest: str = ""


@dataclass
class Book:
    policy: str
    strategy: str
    outcomes: list[Outcome]
    entries: dict[int, Entry] = field(default_factory=dict)
    work: dict[str, Milestone] = field(default_factory=dict)

    def pack(self) -> str:
        return canonical(asdict(self))

    @classmethod
    def unpack(cls, payload: str) -> Book:
        try:
            raw = json.loads(payload)
            result = cls(raw["policy"], raw["strategy"], [Outcome(**v) for v in raw["outcomes"]])
            result.work = {k: Milestone(**v) for k, v in raw["work"].items()}
            for number, record in raw["entries"].items():
                history = record.pop("history")
                entry = Entry(**record)
                for event in history:
                    if "decision" in event:
                        entry.history.append(
                            Verdict(event["day"], Resolution(**event["decision"]))
                        )
                    else:
                        event["issue"] = Issue(**event["issue"])
                        entry.history.append(Observation(**event))
                result.entries[int(number)] = entry
            if result.pack() != payload:
                raise TrackerError("invalid_project_records")
            return result
        except (KeyError, ValueError, TypeError, AttributeError) as exc:
            raise TrackerError("invalid_project_records") from exc

    def restore(self, history: tuple[Historical, ...]) -> None:
        for old in history:
            if (
                type(old.number) is not int
                or not 1 <= old.number <= MAX_NUMBER
                or old.number in self.entries
                or old.status not in OPEN | {"closed", "retired", "excluded", "deferred"}
                or not all(s.strip() for s in (old.title, old.body, old.severity))
                or not all(identifier(k) for k in old.keys)
            ):
                raise TrackerError("invalid_history")
            self.entries[old.number] = Entry(
                old.number, old.title, old.severity, old.status, old.body, sorted(set(old.keys))
            )

    def linked(self, key: str) -> tuple[int, ...]:
        return tuple(sorted(n for n, e in self.entries.items() if key in e.keys))

    def obligations(self, key: str) -> tuple[int, ...]:
        """Retired numbers keep their history but cannot be claimed or resolved."""
        return tuple(n for n in self.linked(key) if self.entries[n].status != "retired")

    def get(self, number: int) -> Entry:
        if (
            type(number) is not int
            or number not in self.entries
            or self.entries[number].status == "retired"
        ):
            raise TrackerError("unknown_issue")
        return self.entries[number]

    def chain(self, number: int) -> list[Entry]:
        result = []
        seen: set[int] = set()
        while number not in seen:
            seen.add(number)
            entry = self.get(number)
            result.append(entry)
            if entry.status != "duplicate":
                return result
            last = entry.history[-1]
            if not isinstance(last, Verdict) or last.decision.duplicate_of is None:
                break
            number = last.decision.duplicate_of
        raise TrackerError("invalid_duplicate")

    def decide(self, decision: Resolution, day: str) -> None:
        entry = self.get(decision.number)
        if (
            decision.status not in DECISIONS
            or not all(
                v.strip()
                for v in (decision.owner, decision.reason, decision.evidence, decision.candidate)
            )
            or (decision.status == "deferred" and not decision.revisit.strip())
            or ((decision.status == "duplicate") != (decision.duplicate_of is not None))
        ):
            raise TrackerError("invalid_disposition")
        entry.history.append(Verdict(day, decision))
        entry.status = decision.status
        self.chain(decision.number)

    def reconcile(
        self, change: ProjectChange, day: str, resolve: Callable[[str, Issue, str], str | None]
    ) -> None:
        key = change.key
        item = self.work.get(key)
        if (
            not identifier(key)
            or change.outcome not in {v.id for v in self.outcomes}
            or (item and item.outcome != change.outcome)
        ):
            raise TrackerError("outcome_conflict")
        if change.action == "create" and not set(self.obligations(key)) <= set(change.issues):
            raise TrackerError("unlinked_observations")
        if change.action not in {"create", "intake"} and (
            not item
            or not item.tasks
            or change.task not in item.tasks
            or list(change.tasks) != item.tasks
        ):
            raise TrackerError("task_conflict")
        for number in change.issues:
            self.get(number).link(key)
        if change.action == "create":
            if item and item.tasks:
                raise TrackerError("task_conflict")
            self.work[key] = Milestone(change.outcome, list(change.tasks), "planned")
        elif change.action == "intake":
            self.work.setdefault(key, Milestone(change.outcome, [], "proposed"))
        elif item:
            item.status = "blocked" if change.blocked else "in progress"
        for issue in change.observations:
            validate_issue(issue)
            environment = resolve(key, issue, change.candidate)
            if not environment or not environment.strip() or not change.candidate:
                raise TrackerError("unverified_observation")
            if issue.number is None:
                if any(
                    e.title.casefold() == issue.summary.casefold() and e.status != "retired"
                    for e in self.entries.values()
                ):
                    raise TrackerError("explicit_match_required")
                number = max(self.entries, default=0) + 1
                if number > MAX_NUMBER:
                    raise TrackerError("number_exhausted")
                entry = Entry(number, issue.summary, issue.severity, "open")
                self.entries[number] = entry
            else:
                entry = self.get(issue.number)
                if key not in entry.keys:
                    raise TrackerError("unlinked_observation")
                if entry.status not in OPEN:
                    entry.status = "reopened"
                entry.severity = issue.severity
            entry.link(key)
            entry.history.append(
                Observation(day, key, change.task or "", change.candidate, environment, issue)
            )


def validate_issue(issue: Issue) -> None:
    if (
        issue.severity not in {"low", "medium", "high", "critical"}
        or (issue.number is not None and (type(issue.number) is not int or issue.number < 1))
        or not all(
            v.strip()
            for v in (
                issue.summary,
                issue.surface,
                issue.observed,
                issue.expected,
                issue.impact,
                issue.evidence_id,
            )
        )
    ):
        raise TrackerError("invalid_observation")
