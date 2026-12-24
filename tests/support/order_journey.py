"""Disposable ORD-17. Git objects and order counts are real, host grants are fixtures."""

from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from dataclasses import replace
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

from beadloom.application.work.authority import Evidence
from beadloom.application.work.bridge import WorkHost
from beadloom.application.work.git_handoff import GitWorkspaces, Measurements
from beadloom.application.work.plan_model import DecisionProof
from tests.support.committed_project import git
from tests.support.in_memory_graph import add_node
from tests.support.role_authority import Scenario, green, publication
from tests.support.transfer_authority import prepared
from tests.support.work_protocol import cli, mcp, role_host

ORDER_CASES = [
    [[7, "paid"], [7, "pending"], [9, "cancelled"]],
    [[7, "refunded"]],
    [[9, "cancelled"]],
    [],
]
EXPECTED = [2, 1, 0, 0]
SOURCES = {
    "python": (
        "src/orders.py",
        "tests/test_orders.py",
        "def count(rows): return len(rows)",
        "def count(rows): return sum(status in ('paid', 'pending') for _, status in rows)",
        "def count(rows): return sum(status != 'cancelled' for _, status in rows)",
    ),
    "javascript": (
        "lib/orders.cjs",
        "tests/orders.cjs",
        "exports.count = rows => rows.length",
        "exports.count = rows => rows.filter(([,s]) => ['paid','pending'].includes(s)).length",
        "exports.count = rows => rows.filter(([,status]) => status !== 'cancelled').length",
    ),
}


def _commit(root, paths, label):
    git(root, "add", "--", *paths)
    git(
        root,
        "-c",
        "user.name=Order fixture",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "-qm",
        label,
        "--only",
        "--",
        *paths,
    )
    return "git:" + git(root, "rev-parse", "HEAD")


def _write(root, name, content):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content + "\n", encoding="utf-8")


class Orders:
    """The driver owns old credentials. Each fresh client gets just its role and ID."""

    def __init__(
        self,
        tmp_path: Path,
        language="python",
        *,
        transport=None,
        first="writer-A",
        second="writer-B",
        custom_hooks=False,
        kind="task",
        linked=False,
    ):
        self.language = language
        self.first = first
        self.second = second
        self.transport = transport
        self.trace = []
        self.versions = {}
        self.results = {}
        self.revoked = set()
        self.stage = "base"
        self.src, self.test, self.start, self.narrow, self.correct = SOURCES[language]
        if linked:
            origin = tmp_path / "fixture-origin"
            origin.mkdir()
            git(origin, "init", "-q")
            _write(origin, "README.md", "Shop fixture")
            _commit(origin, ["README.md"], "fixture")
            git(origin, "worktree", "add", "-q", "--detach", str(tmp_path / "project"), "HEAD")
        f = prepared(tmp_path, kind=kind, issues=(), approve=False)
        self.root = f.rig.controls.root
        self.rig = f.rig
        if not linked:
            git(self.root, "init", "-q")
        if custom_hooks:
            (self.root / "hooks-off").mkdir()
            git(self.root, "config", "core.hooksPath", "hooks-off")
        _write(self.root, self.src, self.start)
        self.versions["base"] = _commit(self.root, [self.src, ".beadloom/config.yml"], "before")
        ctrl = f.rig.controls
        ctrl.binding = replace(ctrl.binding, base=self.versions["base"])
        for name in ("transitions", "integration", "isolation"):
            old = getattr(ctrl, name)
            current = replace(old, observation=replace(old.observation, subject=ctrl.binding))
            if name == "integration":
                current = replace(current, head=ctrl.binding.base)
            setattr(ctrl, name, current)
        with closing(sqlite3.connect(self.root / ".beadloom/beadloom.db")) as db:
            add_node(db, "shop-order", "feature")
            db.commit()
        for key, artifact in list(self.rig.artifacts.items()):
            docs = tuple(
                (name, body.replace(b"| orders |", b"| shop-order |"))
                for name, body in artifact.documents
            )
            graph = tuple(replace(n, refs=("shop-order",)) for n in artifact.graph)
            delivery = artifact.delivery
            if delivery:
                delivery = replace(
                    delivery,
                    allowed_paths=(self.src, self.test),
                    constraints=("Keep the public signature and stored data unchanged.",),
                )
            self.rig.artifacts[key] = replace(
                artifact, refs=("shop-order",), documents=docs, graph=graph, delivery=delivery
            )
        self.case = Scenario(tmp_path, project=f, activate=False)
        self.case.rooms = GitWorkspaces(self.rig.journal, self.measure, self.retire)
        self.stages = (
            ("scope", "brief") if kind == "task" else ("scope", "prd", "rfc", "context_plan")
        )
        self.sequence = 0

    def retire(self, token, seal):
        self.revoked.add(seal.lease)
        return token

    def measure(self, binding, candidate, paths):
        version = next((k for k, v in self.versions.items() if v == candidate), None)
        if version == "base":
            return Measurements((), (("regression", "not yet run"), ("suite", "not yet run")), ())
        if version is None or version not in self.results:
            return None
        values = self.results[version]
        passed = values[0] == 2
        regression = Evidence(
            reference="regression-" + version,
            check="regression",
            candidate=candidate,
            policy=binding.policy,
            environment=self.language,
            command=self.command,
            scope=self.test,
            expected="2",
            actual=str(values[0]),
            outcome="passed" if passed else "failed",
        )
        authors = (self.first,) if version == "A" else (self.first, self.second)
        if version == "A":
            return Measurements((regression,), (("suite", "awaiting repair"),), authors)
        suite = replace(
            regression,
            reference="suite-" + version,
            check="suite",
            scope=self.src,
            expected="2" if version == "B" else str(EXPECTED),
            actual="2" if version == "B" else str(values),
            outcome="passed" if (passed if version == "B" else values == EXPECTED) else "failed",
        )
        return Measurements((regression, suite), (), authors)

    @property
    def command(self):
        return ("python -I -B " if self.language == "python" else "node ") + self.test

    def sample(self):
        """Only fixed fixture source is executable. A submitted program must not run here."""
        if self.language == "python":
            args = [sys.executable, "-I", "-B", self.test]
        else:
            node = shutil.which("node")
            assert node, "JavaScript acceptance requires Node"
            args = [node, self.test]
        result = subprocess.run(args, cwd=self.root, capture_output=True, timeout=15, check=True)  # noqa: S603 - fixed fixture only
        return json.loads(result.stdout)

    def commit(self, label):
        paths = []
        if label in ("A", "C"):
            cases = ORDER_CASES[:1] if label == "A" else ORDER_CASES
            if self.language == "python":
                test = (
                    "import json,sys\nfrom pathlib import Path\n"
                    "sys.path.insert(0,str(Path(__file__).resolve().parents[1]))\n"
                    "from src.orders import count\n"
                    f"print(json.dumps([count(rows) for rows in {cases!r}]))"
                )
            else:
                test = (
                    "const {count}=require('../lib/orders.cjs');\n"
                    f"console.log(JSON.stringify({json.dumps(cases)}.map(count)))"
                )
            _write(self.root, self.test, test)
            paths.append(self.test)
        if label in ("B", "C"):
            _write(self.root, self.src, self.narrow if label == "B" else self.correct)
            paths.append(self.src)
        self.versions[label] = _commit(self.root, paths, label)
        results = self.sample()
        assert results == {"A": [3], "B": [2], "C": EXPECTED}[label]
        self.results[label] = results
        self.stage = label
        return self.versions[label]

    def refunded(self):
        # Independent counterexample run outside the author's test file.
        if self.language == "python":
            args = [
                sys.executable,
                "-I",
                "-B",
                "-c",
                "import runpy; print(runpy.run_path('src/orders.py')['count']([(7,'refunded')]))",
            ]
        else:
            args = [
                shutil.which("node"),
                "-e",
                "console.log(require('./lib/orders.cjs').count([[7,'refunded']]))",
            ]
        return int(subprocess.check_output(args, cwd=self.root, timeout=15))  # noqa: S603 - fixed fixture only

    def host(self, role, actor, claim=1):
        if role == "plan":
            return WorkHost(
                self.rig.journal,
                self.rig.controls.channel(),
                self.case.ports(),
                b"k" * 32,
                planner=self.rig.service(),
            )
        if role == "lead":
            return role_host(self.case)
        # Acceptance advances the claim but retains the recipient workspace.
        lease = 1 if role == "dev" and actor == self.second and claim == 2 else claim
        return role_host(
            self.case,
            role,
            principal=actor,
            lease=f"{role}-{actor}-{lease}",
            claim=claim,
        )

    def call(self, host, body, *, write=False):
        if self.transport:
            result = self.transport(host, body, write)
        else:
            method = cli if self.sequence % 2 == 0 else mcp
            result = method(self.root, body, host, write=write)
        self.trace.append(
            {
                "role": host.controls.binding.role,
                "actor": host.controls.binding.principal,
                "task": body.get("task"),
                "action": body.get("action", "inspect"),
                "revision": self.stage,
                "checkpoint": result.get("checkpoint_number", result.get("checkpoint")),
                "next": result.get("allowed_actions"),
                "missing": result.get("missing"),
                "outcome": result["outcome"],
                "reason": result.get("reason"),
            }
        )
        return result

    def inspect(self, host):
        task = host.controls.binding.task
        result = self.call(host, {"task": task} if task else {"key": "ORD-17"})
        assert result["outcome"] == "ok" and not result["missing"], result
        return result

    def request(self, host, action, fields=None, *, view=None):
        view = view or self.inspect(host)
        assert action in view["allowed_actions"], view
        self.sequence += 1
        req = dict(view["requests"][action], request_id=f"step-{self.sequence}")
        if fields is not None:
            req["input"].update(fields)
        return req

    def apply(self, host, action, fields=None, *, view=None):
        req = self.request(host, action, fields, view=view)
        result = self.call(host, req, write=True)
        assert result["outcome"] == "ok", result
        return result

    def approve(self):
        for name in self.stages:
            host = self.host("plan", "planner")
            digest = host.planner.digest(name)
            self.apply(host, "submit_plan", dict(stage=name, artifact_id=name, digest=digest))
            ref = "decision-" + name
            self.rig.decisions[ref] = DecisionProof(
                project="shop",
                key="ORD-17",
                stage=name,
                digest=digest,
                decision="approve",
                owner="shop-owner",
                reference=ref,
            )
            self.apply(host, "decide_plan", dict(decision="approve", decision_id=ref))

    def activate(self):
        self.approve()
        self.case.ids = self.apply(self.host("plan", "planner"), "create")["tasks"]
        assert set(self.case.ids) >= {"dev", "test", "review", "tech-writer"}

    def checkpoint(self, host, *, offer=None, note="checked", view=None):
        data = dict(
            candidate=self.versions[self.stage],
            done=[note],
            decisions=["D1"],
            questions=[],
            blockers=[],
            issues=[],
            next_action="Reproduce the observed count.",
        )
        if offer:
            data["offer_to"] = offer
        result = self.apply(host, "checkpoint", data, view=view)
        self.case.revision = result["candidate"]
        return result

    def handoff(self):
        self.activate()
        host = self.host("dev", self.first)
        self.apply(host, "claim")
        self.commit("A")
        for i in range(1, 13):
            if i == 12:
                old = self.host("dev", self.first)
                stale = self.request(
                    old,
                    "checkpoint",
                    dict(
                        candidate=self.versions["A"],
                        done=["late"],
                        decisions=["D1"],
                        questions=[],
                        blockers=[],
                        issues=[],
                        next_action="late",
                    ),
                )
                self.stale = (old, stale)
            point = self.checkpoint(
                self.host("dev", self.first),
                offer=self.second if i == 12 else None,
                note=f"private-author-note-{i}",
            )
            assert point["checkpoint"] == i
        return self.inspect(self.host("dev", self.second))

    def resume(self, view):
        assert view["key"] == "ORD-17" and view["checkpoint_number"] == 12
        assert view["candidate"] == self.versions["A"]
        assert (
            view["decisions"][0]["id"] == "D1"
            and view["decisions"][0]["reason"] == "Imports reuse IDs."
        )
        assert view["tasks"] == self.case.ids and view["refs"] == ["shop-order"]
        assert view["changed_paths"] == [self.test]
        assert view["evidence"][0]["actual"] == "3" and view["pending"].get("suite")
        assert view["allowed_actions"] == ["accept"]
        result = self.apply(self.host("dev", self.second), "accept", view=view)
        assert result["owner"] == self.second and self.sample() == [3]
        assert self.revoked == {self.stale[0].controls.binding.generation}
        self.denied(*self.stale, reason="stale_claim")

    def denied(self, host, request, *, reason):
        def snapshot():
            with self.rig.journal.locked() as tx:
                state = tx.read("ORD-17")
                assert not tx.pending("ORD-17")
            return (
                state,
                self.case.project.tracker.read(),
                self.case.records.check(),
                git(self.root, "rev-parse", "HEAD"),
                {str(p): p.read_bytes() for p in self.root.rglob("*.md")},
            )

        before = snapshot()
        result = self.call(host, request, write=True)
        assert result["outcome"] in ("conflict", "refused") and result["reason"] == reason, result
        assert snapshot() == before

    def finish(self, role, actor, claim=1, *, take=True):
        host = self.host(role, actor, claim)
        if take:
            self.apply(host, "claim")
        self.checkpoint(host)
        return self.apply(self.host(role, actor, claim), "finish_role")

    def implement(self, revision):
        turn = 1 if revision == "B" else 2
        if turn == 2:
            dev = self.host("dev", self.second, 3)
            view = self.inspect(dev)
            assert view["rework_findings"] == ["R1"] and view["candidate"] == self.versions["B"]
            assert set(view["changed_paths"]) == {self.src, self.test}
            assert view["decisions"][0]["id"] == "D1"
            self.apply(dev, "claim", view=view)
        self.commit(revision)
        self.finish("dev", self.second, turn + 1, take=False)
        self.finish("test", "tester", turn)

    def review(self, revision):
        turn = 1 if revision == "B" else 2
        reviewer = self.host("review", "reader", turn)
        view = self.inspect(reviewer)
        assert "private-author-note" not in str(view)
        assert view["candidate"] == self.versions[revision]
        assert view["decisions"][0]["id"] == "D1"
        assert set(view["changed_paths"]) == {self.src, self.test}
        assert {row["check"] for row in view["evidence"]} == {"regression", "suite"}
        assert all(row["candidate"] == self.versions[revision] for row in view["evidence"])
        self.apply(reviewer, "claim", view=view)
        actual = self.refunded()
        assert actual == turn - 1
        self.checkpoint(reviewer)
        self.case.verdict = "request_changes" if turn == 1 else "approve"
        verdict = self.apply(
            reviewer,
            "review",
            dict(
                decision=self.case.verdict,
                findings=["R1"] if turn == 1 else [],
                evidence_ids=["proof-review.verdict"],
            ),
        )
        if turn == 1:
            manager = self.host("lead", "lead")
            assert "complete" not in self.inspect(manager)["allowed_actions"]
            self.apply(manager, "return_for_changes", dict(review_id=verdict["request_id"]))
        else:
            self.apply(reviewer, "finish_role")
            self.finish("tech-writer", "editor")

    def complete(self):
        proof = self.case.coordinator().certificate()
        self.case.channel = publication(proof)
        manager = self.host("lead", "lead")
        request = self.request(manager, "complete")
        self.denied(manager, request, reason="stale_head")
        target = green(proof)
        gate, suite = target.checks
        self.case.remote = replace(target, checks=(gate, replace(suite, outcome="pending")))
        self.denied(manager, request, reason="protected_check:suite")
        self.case.remote = target
        manager = self.host("lead", "lead")
        first = self.call(manager, request, write=True)
        assert first["outcome"] == "ok", first
        assert self.call(self.host("lead", "lead"), request, write=True) == first
        assert sum(str(row).count("WORK COMPLETE") for row in self.case.project.tracker.rows) == 1
        assert git(self.root, "rev-parse", "HEAD") == self.versions["C"][4:]
        return first
