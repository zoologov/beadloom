"""Mandatory, writer-owned project records sharing the assignment journal and lock."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import json
from copy import copy
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from urllib.parse import quote

from beadloom.application.work.plan_model import canonical
from beadloom.application.work.policy import project_file, read_policy
from beadloom.application.work.project_documents import render
from beadloom.application.work.project_model import (
    OPEN,
    Book,
    IssueFact,
    IssueRecord,
    Observation,
    Report,
    Resolution,
    Verdict,
    identifier,
)
from beadloom.application.work.projection import digest, publish_exact, read_exact
from beadloom.application.work.protection import SquashReader, assess, read_phase
from beadloom.application.work.tracker import ProjectChange, TrackerError
from beadloom.infrastructure.work_host.journal import ABSENT, Request

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from beadloom.application.work.project_model import Historical, Outcome
    from beadloom.application.work.protection import ControlChannel, HostBinding, Squash
    from beadloom.application.work.tracker import ProjectRecords
    from beadloom.application.work.transfer_model import Issue
    from beadloom.infrastructure.work_host.journal import Absent, Journal, Operations

_KEY = "@project-records"


def _request_id(origin: str, token: str) -> str:
    if not token.strip():
        raise TrackerError("invalid_request")
    return f"{_KEY}/{origin}/" + digest(token.encode())


def record_reads(
    records: ProjectRecords, controls: ControlChannel, phase: ControlChannel
) -> ProjectRecords:
    """Keep independent record providers independent, even with an equal binding."""
    if phase is controls or type(records) is not ProjectBook or records.controls is not controls:
        return records
    local = copy(records)
    local.controls = phase
    return local


def snapshot_report(
    records: ProjectRecords,
    controls: ControlChannel,
    phase: ControlChannel,
    tx: Operations,
    key: str,
) -> Report:
    """Recheck a separate book's grant without borrowing the reader's authority."""
    provider = record_reads(records, controls, phase)
    if not isinstance(provider, ProjectBook) or provider.controls is phase:
        return provider.report(tx, key)
    source = provider.controls
    result = provider.report(tx, key)
    if provider.controls is not source or source.current() != provider.binding:
        raise TrackerError("authority_mismatch")
    if source.readback is None:
        provider._guard(tx)
    return result


@dataclass(frozen=True)
class ClosureReads:
    """Read the initial report and check closure, then read the final report."""

    opening: ProjectRecords
    closing: ProjectRecords


def closure_reads(
    records: ProjectRecords, controls: ControlChannel, phase: ControlChannel
) -> ClosureReads:
    """Bracket one closure check without borrowing another channel's authority."""
    if phase is controls or type(records) is not ProjectBook or records.controls is controls:
        shared = record_reads(records, controls, phase)
        return ClosureReads(shared, shared)

    source = records.controls
    reader = source.readback
    if not isinstance(reader, SquashReader):
        return ClosureReads(records, records)

    def current() -> HostBinding | None:
        return source.current() if records.controls is source else None

    # Keep both the grant and the authenticated observation with this book.
    # These views live only for one evaluation, never across journal effects.
    bound = replace(source, current=current)
    opening = read_phase(bound)
    first = opening.readback
    assert first is not None

    def close() -> Squash:
        expected = first()
        latest = reader()
        if not latest.matches(expected):
            raise TrackerError("protection_changed")
        return latest

    closing = replace(bound, readback=close)
    return ClosureReads(
        record_reads(records, source, opening), record_reads(records, source, closing)
    )


class ProjectBook:
    """Construct only on the host with independent outcome, observation and decision sources."""

    def __init__(
        self,
        journal: Journal,
        controls: ControlChannel,
        *,
        outcomes: tuple[Outcome, ...],
        resolve: Callable[[str, Issue, str], str | None],
        verify: Callable[[Resolution], bool],
        findings: Callable[[str, str], frozenset[str] | None],
        permit: Callable[[str, str], bool],
    ) -> None:
        self.store = journal
        self.controls = controls
        self.binding = controls.binding
        self.outcomes = outcomes
        self.resolve = resolve
        self.verify = verify
        self.findings = findings
        self.permit = permit
        planning = read_policy(self.binding.root).root
        self.home, _, features = planning.partition("/")
        if not features or features.split("/")[0].casefold() in {
            "issues",
            "issues.md",
            "roadmap.md",
        }:
            raise TrackerError("ambiguous_root")
        self.features = quote(features)
        if len({o.id for o in outcomes}) != len(outcomes) or any(
            not identifier(o.id) or not all(s.strip() for s in (o.title, o.priority, o.decision))
            for o in outcomes
        ):
            raise TrackerError("invalid_outcome")

    def _guard(self, tx: Operations) -> None:
        b = self.binding
        if (
            tx.journal != self.store
            or b.project != self.store.project
            or b.epoch != self.store.epoch
            or any(
                self.store.directory.is_relative_to(p) or p.is_relative_to(self.store.directory)
                for p in (b.root, b.workspace)
            )
            or not assess(self.controls).eligible
            or self.controls.current() != b
        ):
            raise TrackerError("authority_mismatch")
        policy = read_policy(b.root)
        if b.project != policy.project or policy.digest != b.policy:
            raise TrackerError("policy_changed")

    def _path(self, name: str) -> Path:
        return project_file(self.binding.root, f"{self.home}/{name}")

    def _state(self, tx: Operations) -> Book:
        state = tx.read(_KEY)
        if not state.version:
            raise TrackerError("missing_project_records")
        book = Book.unpack(state.payload)
        if book.policy != self.binding.policy or tuple(book.outcomes) != self.outcomes:
            raise TrackerError("outcome_conflict")
        return book

    def _inspect(self, files: dict[str, bytes], *, target: dict[str, bytes] | None = None) -> None:
        """Require the complete old view, allowing only confirmed recovery images."""
        directory = self._path("Issues")
        if directory.exists():
            if not directory.is_dir() or any(
                f"Issues/{p.name}" not in (target or files) for p in directory.iterdir()
            ):
                raise TrackerError("unexpected_issue")
        elif "Issues.md" in files:
            raise TrackerError("missing_collection")
        for name in target or files:
            actual = read_exact(self._path(name))
            if actual != files.get(name) and (target is None or actual != target[name]):
                raise TrackerError("project_record_conflict")

    def _current(self, tx: Operations) -> Book:
        return self._verified_files(tx)[0]

    def _verified_files(self, tx: Operations) -> tuple[Book, dict[str, bytes]]:
        self._guard(tx)
        if tx.pending(_KEY):
            raise TrackerError("incomplete_project_records")
        book = self._state(tx)
        files = render(book, self.features)
        self._inspect(files)
        return book, files

    def preflight(self, tx: Operations, change: ProjectChange) -> None:
        book = self._current(tx)
        self._apply(book, change, "preflight")

    def _apply(self, book: Book, change: ProjectChange | Resolution, day: str) -> None:
        if isinstance(change, Resolution):
            if self.verify(change) is not True:
                raise TrackerError("unverified_disposition")
            book.decide(change, day)
        else:
            if change.project != self.binding.project or change.key != self.binding.key:
                raise TrackerError("binding_mismatch")
            book.reconcile(change, day, self.resolve)
            if change.action in {"checkpoint", "offer", "accept"}:
                self._check_findings(book, change.key, change.candidate)

    def _check_findings(self, book: Book, key: str, candidate: str) -> None:
        required = self.findings(key, candidate)
        if required is None:
            raise TrackerError("findings_unavailable")
        seen = {
            event.issue.evidence_id
            for number in book.linked(key)
            for event in book.entries[number].history
            if isinstance(event, Observation) and event.key == key and event.candidate == candidate
        }
        if not required <= seen:
            raise TrackerError("missing_finding")

    def observe(self, tx: Operations, token: str, change: ProjectChange) -> str | Absent:
        self._guard(tx)
        record = tx.recorded(_KEY, self.binding.writer, _request_id("workflow", token))
        if not record:
            return ABSENT
        if json.loads(record.request.intent)["input"] != digest(
            canonical(asdict(change)).encode()
        ):
            raise TrackerError("intent_mismatch")
        if not record.receipt:
            return ABSENT
        self._current(tx)
        return record.receipt

    def publish(
        self, tx: Operations, token: str, change: ProjectChange, authorise: Callable[[], bool]
    ) -> None:
        self._publish(tx, _request_id("workflow", token), change, authorise)

    def write(self, name: str, old: bytes | None, new: bytes) -> None:
        publish_exact(self._path(name), old, new)

    def _publish(
        self,
        tx: Operations,
        request_id: str,
        change: ProjectChange | Resolution | Book,
        authorise: Callable[[], bool],
    ) -> None:
        def check() -> bool:
            self._guard(tx)
            return authorise() is True

        if not check():
            raise TrackerError("not_authorised")
        prior = tx.recorded(_KEY, self.binding.writer, request_id)
        fingerprint = digest(canonical(asdict(change)).encode())
        day = datetime.now(timezone.utc).date().isoformat()
        if prior:
            reserved = json.loads(prior.request.intent)
            if reserved["input"] != fingerprint:
                raise TrackerError("intent_mismatch")
            if prior.receipt:
                self._current(tx)
                return
            day = reserved["day"]
        elif tx.pending(_KEY):
            raise TrackerError("incomplete_project_records")
        before = tx.read(_KEY)
        if isinstance(change, Book):
            if before.version:
                raise TrackerError("already_initialised")
            book = change
            old: dict[str, bytes] = {}
            if book.strategy:
                old["ROADMAP.md"] = book.strategy.encode()
                if not self._path("ROADMAP.md").exists() or (
                    prior and not json.loads(prior.request.intent)["existing"]
                ):
                    old = {}
        else:
            book = self._state(tx)
            old = render(book, self.features)
            self._apply(book, change, day)
        new = render(book, self.features)
        self._inspect(old, target=new if prior else None)
        if not prior:
            for name in new.keys() - old.keys():
                if read_exact(self._path(name)) is not None:
                    raise TrackerError("project_record_conflict")
        payload = book.pack()
        proof = digest(payload.encode())
        intent = canonical(
            {
                "input": fingerprint,
                "day": day,
                "existing": bool(old),
                "numbers": sorted(book.entries),
                "result": proof,
            }
        )
        request = Request(request_id, _KEY, self.binding.writer, before.version, intent)
        steps = tuple(name for name in new if new[name] != old.get(name)) or ("unchanged",)
        # Reserve every number and the full target digest before any filesystem effect.
        tx.reserve(request, steps)
        if not check():
            raise TrackerError("not_authorised")
        if isinstance(change, Book):
            self._path("Issues").mkdir(parents=True, exist_ok=True)

        def observe(_: str, name: str) -> str | Absent:
            if name == "unchanged":
                self._inspect(new)
                return proof
            actual = read_exact(self._path(name))
            if actual == new[name]:
                return digest(actual)
            if actual == old.get(name):
                return ABSENT
            raise TrackerError("project_record_conflict")

        tx.recover(
            request,
            steps,
            authorise=check,
            observe=observe,
            write=lambda _, name: self.write(name, old.get(name), new[name]),
        )
        self._inspect(new)
        tx.commit(request, payload, proof, authorise=check)

    def initialise(self, strategy: str = "", *, history: tuple[Historical, ...] = ()) -> None:
        if "<!-- managed:roadmap -->" in strategy:
            raise TrackerError("ambiguous_root")
        book = Book(self.binding.policy, strategy, list(self.outcomes))
        book.restore(history)
        with self.store.locked() as tx:
            self._publish(
                tx,
                _request_id("setup", "initialise"),
                book,
                lambda: self.permit("setup", self.binding.key),
            )

    def intake(self, token: str, change: ProjectChange) -> None:
        if change.action != "intake" or change.tasks or change.task or not change.observations:
            raise TrackerError("invalid_intake")
        with self.store.locked() as tx:
            if tx.pending(change.key):
                raise TrackerError("item_busy")
            bound = replace(change, candidate=self.binding.base)
            self._publish(
                tx, _request_id("intake", token), bound, lambda: self.permit("intake", change.key)
            )

    def decide(self, token: str, decision: Resolution) -> None:
        with self.store.locked() as tx:
            self._guard(tx)
            if tx.pending(self.binding.key):
                raise TrackerError("item_busy")
            if self.binding.key not in self._state(tx).get(decision.number).keys:
                raise TrackerError("unlinked_observation")
            self._publish(
                tx,
                _request_id("decision", token),
                decision,
                lambda: self.permit("decision", self.binding.key) and self.verify(decision),
            )

    def check(self, key: str | None = None) -> Report:
        with self.store.locked() as tx:
            return self.report(tx, key)

    def report(self, tx: Operations, key: str | None) -> Report:
        book, files = self._verified_files(tx)
        if key is not None and key not in book.work:
            raise TrackerError("unknown_work")
        numbers = book.linked(key) if key else tuple(sorted(book.entries))
        blocking = tuple(
            n
            for n in numbers
            if book.entries[n].status != "retired" and book.chain(n)[-1].status in OPEN
        )
        versions = tuple((name, digest(files[name])) for name in ("ROADMAP.md", "Issues.md"))
        records = []
        # Report only observations for this item, never the source text, disposition
        # narrative, unrelated work, environment or a path supplied by a caller.
        if key is not None:
            for n in numbers:
                name = f"Issues/{n:04d}.md"
                facts = tuple(
                    IssueFact(
                        event.issue.observed,
                        event.issue.expected,
                        event.candidate,
                        event.issue.evidence_id if identifier(event.issue.evidence_id) else None,
                    )
                    for event in book.entries[n].history
                    if isinstance(event, Observation) and event.key == key
                )
                records.append(IssueRecord(n, f"{self.home}/{name}", digest(files[name]), facts))
        return Report(
            numbers,
            blocking,
            digest(book.pack().encode()),
            versions,
            tuple(records),
            self._item_digest(book, files, key, numbers) if key is not None else "",
        )

    @staticmethod
    def _item_digest(
        book: Book, files: dict[str, bytes], key: str, numbers: tuple[int, ...]
    ) -> str:
        """Pin the milestone, shared history and every reachable duplicate target."""
        relevant = set(numbers)
        for n in numbers:
            if book.entries[n].status == "duplicate":
                relevant.update(entry.number for entry in book.chain(n))
        item = replace(
            book, work={key: book.work[key]}, entries={n: book.entries[n] for n in relevant}
        )
        # Rendered bodies also bind the task IDs of other work sharing an issue.
        bodies = [digest(files[f"Issues/{n:04d}.md"]) for n in sorted(relevant)]
        return digest(canonical((asdict(item), bodies)).encode())

    def require_close(self, key: str, candidate: str) -> None:
        with self.store.locked() as tx:
            if tx.pending(key):
                raise TrackerError("item_busy")
            self.verify_closure(tx, key, candidate)

    def verify_closure(self, tx: Operations, key: str, candidate: str) -> None:
        book = self._current(tx)
        if key != self.binding.key or key not in book.work or not book.work[key].tasks:
            raise TrackerError("unknown_work")
        self._check_findings(book, key, candidate)
        if book.work[key].status == "blocked":
            raise TrackerError("blocked_work")
        for number in book.obligations(key):
            for entry in book.chain(number):
                if entry.status in OPEN:
                    raise TrackerError("unresolved_issues")
                if not entry.history:
                    raise TrackerError("unverified_disposition")
                last = entry.history[-1]
                if (
                    not isinstance(last, Verdict)
                    or not self.verify(last.decision)
                    or (entry.status == "fixed" and last.decision.candidate != candidate)
                ):
                    raise TrackerError("unverified_disposition")
