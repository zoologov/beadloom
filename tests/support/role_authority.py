"""Independent host providers over a real isolated journal and shared project records."""

from __future__ import annotations

from collections.abc import MutableSet
from dataclasses import replace
from threading import RLock
from weakref import WeakSet

from beadloom.application.waves.models import Wave, WavePlan
from beadloom.application.work.authority import Evidence
from beadloom.application.work.coordinator import Coordinator
from beadloom.application.work.role_model import (
    CompletionGrant,
    Finish,
    Review,
    RoleSource,
    Witness,
)
from beadloom.application.work.transfer_model import Candidate, Take
from tests.support.project_records import book
from tests.support.transfer_authority import Workspaces, checkpoint, executor, prepared

B = "git:" + "b" * 40
C = "git:" + "c" * 40


class Rooms(Workspaces):
    def verify(self, binding, candidate, approval):
        return Candidate(
            candidate,
            ("src/orders.py",),
            tuple(
                Evidence(
                    reference="run-" + check,
                    check=check,
                    policy=binding.policy,
                    candidate=candidate,
                    environment="python",
                    command="pytest",
                    scope="orders",
                    outcome="passed",
                )
                for check in approval.required_checks
            ),
            (),
            ("author",),
        )


class _Withdrawals(MutableSet):
    """The test host owns grants and role changes under the same policy lock."""

    def __init__(self):
        self.items = set()
        self.grants = WeakSet()
        self.lock = RLock()

    def __contains__(self, action):
        with self.lock:
            return action in self.items

    def __iter__(self):
        with self.lock:
            return iter(tuple(self.items))

    def __len__(self):
        with self.lock:
            return len(self.items)

    def add(self, action):
        with self.lock:
            self.items.add(action)
            if action in {"complete", "certify"}:
                for grant in tuple(self.grants):
                    grant.revoke()

    def discard(self, action):
        with self.lock:
            self.items.discard(action)

    def issue(self, binding, request):
        with self.lock:
            if self.items.intersection({"complete", "certify"}):
                return None
            grant = CompletionGrant(binding, request)
            self.grants.add(grant)
            return grant


class Scenario:
    def __init__(self, tmp_path, kind="task", *, extra=False, project=None, activate=True):
        self.project = project or prepared(tmp_path, kind, issues=(), extra_dev=extra)
        self.rig = self.project.rig
        self.records = book(self.rig)
        self.records.initialise()
        self.project.records = self.records
        self.rooms = Rooms()
        self.ids = self.project.activate().tasks if activate else {}
        self.revision = self.rig.controls.binding.base
        self.missing = set()
        self.stale = set()
        self.denied = _Withdrawals()
        self.separated = True
        self.steps = 0
        self.channel = None
        self.remote = None
        self.sources = RoleSource(
            lambda b, a: a not in self.denied,
            self.measure,
            lambda p: p.reference not in self.stale,
            lambda b: self.separated,
            lambda actor, n: self.steps,
            lambda tasks: WavePlan((Wave(1, tasks, tasks[0]),), (), (), (), (), ()),
            completion_grant=self.denied.issue,
        )
        self.number = 0

    def measure(self, subject, rule):
        if rule in self.missing:
            return None
        reference = "proof-" + rule
        outcome = "passed"
        if rule == "review.verdict":
            outcome = self.verdict
        if rule == "documents.failure":
            outcome = "failed"
            reference = self.failure
        if rule == "dev.red":
            outcome = "failed"
        findings = ("R1",) if outcome == "request_changes" or rule == "review.resolved" else ()
        return Witness(
            subject, rule, reference, outcome, 1 if rule == "dev.red" else 2, "orders", findings
        )

    def ports(self):
        return replace(self.project.ports(), roles=self.sources)

    def controls(self, key=None, principal=None, lease=None, claim=1):
        role = {"second": "dev", "peer": "review"}.get(key, key)
        if key:
            return executor(
                self.project,
                self.ids[key],
                name=principal or role,
                role=role,
                generation=lease or "lease-" + key,
                claim=claim,
                candidate=self.revision,
                ports=self.ports(),
                workspaces=self.rooms,
            )._controls
        original = self.rig.controls
        b = replace(original.binding, role="coordinator", principal=principal or "lead")
        current = replace(original, binding=b)
        for name in ("transitions", "integration", "isolation"):
            entry = getattr(original, name)
            if name == "integration":
                entry = replace(entry, required=(*entry.required, ("suite", "runner")))
            setattr(
                current, name, replace(entry, observation=replace(entry.observation, subject=b))
            )
        return current.channel()

    def coordinator(self, key=None, **options):
        return Coordinator(
            self.rig.journal,
            self.controls(key, **options),
            self.ports(),
            self.rooms,
            gate=self.channel,
            remote=lambda: self.remote,
        )

    def request(self):
        self.number += 1
        return f"command-{self.number}"

    def take(self, key, *, principal=None, claim=1, lease=None, at=None):
        from beadloom.application.work.transfer import Transfers

        options = dict(principal=principal, claim=claim, lease=lease)
        actor = Transfers(
            self.rig.journal, self.controls(key, **options), self.ports(), self.rooms
        )
        actor.apply(actor.inspect(), Take(self.revision), self.request())
        self.revision = at or self.revision
        actor.apply(actor.inspect(), checkpoint(self.revision), self.request())
        return self.coordinator(key, **options)

    def finish(self, key, **options):
        session = self.take(key, **options)
        return session.apply(session.inspect(), Finish(self.revision), self.request())

    def through_test(self):
        self.finish("dev", at=B)
        self.finish("test")

    def review(self, verdict="approve", **options):
        self.verdict = verdict
        session = self.take("review", **options)
        cmd = Review(
            self.revision,
            verdict,
            ("R1",) if verdict == "request_changes" else (),
            ("proof-review.verdict",),
        )
        result = session.apply(session.inspect(), cmd, self.request())
        if verdict == "approve":
            session.apply(session.inspect(), Finish(self.revision), self.request())
        return result

    def through_docs(self):
        self.through_test()
        self.review()
        self.finish("tech-writer")
        return self.coordinator().certificate()


def publication(cert, *, current=None, load=None, verified=None):
    from beadloom.application.work.acceptance import GateSource, Target

    target = Target(
        cert.project,
        cert.key,
        cert.epoch,
        cert.issuer,
        cert.sequence,
        cert.base,
        cert.candidate,
        cert.policy,
        cert.fingerprint,
        cert.paths,
        cert.records,
        cert.active,
        cert.required,
    )
    return GateSource(
        current or (lambda root: target),
        load or (lambda pinned: cert),
        verified or (lambda proof: True),
    )


def green(cert):
    from beadloom.application.work.acceptance import Check, ProtectedHead

    return ProtectedHead(
        cert.base,
        cert.candidate,
        (
            Check("workflow", "trusted-ci", cert.candidate, "success"),
            Check("suite", "runner", cert.candidate, "success"),
        ),
    )
