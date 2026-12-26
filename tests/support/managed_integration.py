"""One changing synthetic forge, separate writer and independent verification ports."""

from __future__ import annotations

from dataclasses import replace

from tests.support.independent_verifier import APP, Trial, candidate_scenario


def _journal(ready, trial):
    from ops.github_app_vps import managed
    from ops.github_app_vps.ledger import keys

    _, secret, public = keys()
    packet = managed.export(
        ready.coordinator(),
        secret,
        repository=42,
        number=17,
        generation=3,
        issued=100,
        expires=200,
    )

    def reissue(claims):
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        signer = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret))
        return signer.sign(managed.DOMAIN + managed.canonical(claims)).hex()

    state = {"current": packet, "now": 110, "public": public, "reissue": reissue}

    def opened():
        return managed.attach(
            trial.verifier(),
            public=public,
            generation=3,
            current=lambda: state["current"],
            clock=lambda: state["now"],
        )

    return state, opened


class Forge:
    def __init__(self):
        from ops.github_app_vps.integration import Boundary

        self.boundary = Boundary("team/shop", 42, "main", 91, 6543, 88, APP)
        self.rules = dict(
            self.boundary.definition(),
            id=91,
            source_type="Repository",
            source="team/shop",
            created_at="2026-12-17T23:23:36.848Z",
            updated_at="2026-12-17T23:23:36.932Z",
            node_id="test-id",
        )
        self.visible = [
            dict(
                type="update",
                ruleset_id=91,
                ruleset_source_type="Repository",
                ruleset_source="team/shop",
            )
        ]
        self.info = dict(id=42, full_name="team/shop")
        self.head, self.base, self.tree, self.merge = ("a" * 40, "b" * 40, "c" * 40, "d" * 40)
        self.pr = dict(
            number=17,
            state="open",
            draft=False,
            merged=False,
            mergeable=True,
            merge_commit_sha="e" * 40,
            head=dict(ref="change", sha=self.head, repo=self.info),
            base=dict(ref="main", sha=self.base, repo=self.info),
        )
        self.tip = self.base
        self.calls = 0
        self.lost = False
        self.offline_after_send = False
        self.before = None

    def get(self, path):
        from copy import deepcopy

        if self.calls and self.offline_after_send:
            raise TimeoutError("read-back offline")
        return deepcopy(
            {
                "": self.info,
                "/rulesets/91": self.rules,
                "/rules/branches/main": self.visible,
                "/git/ref/heads/main": {"object": {"sha": self.tip}},
                "/pulls/17": self.pr,
                f"/commits/{self.head}/pulls?per_page=100": [self.pr],
                f"/git/commits/{self.head}": dict(sha=self.head, tree=dict(sha=self.tree)),
                "/git/commits/" + "e" * 40: dict(
                    sha="e" * 40,
                    tree=dict(sha=self.tree),
                    parents=[dict(sha=self.base), dict(sha=self.head)],
                ),
                f"/git/commits/{self.merge}": dict(
                    sha=self.merge, tree=dict(sha=self.tree), parents=[dict(sha=self.base)]
                ),
            }[path]
        )

    def send(self, number, head):
        self.calls += 1
        assert number == 17 and head == self.head
        if self.before:
            self.before()
        self.pr.update(
            state="closed",
            merged=True,
            merged_by={"id": 88, "type": "Bot"},
            merge_commit_sha=self.merge,
        )
        self.tip = self.merge
        if self.lost:
            raise TimeoutError
        return {"sha": self.merge, "merged": True}


def _merger(tmp_path, forge):
    from ops.github_app_vps.integration import Merger

    return Merger(tmp_path.resolve(), forge.boundary, forge.get, forge.send)


def _managed_path(ready, independent, tmp_path):
    """Run a managed checkout and real Git CAS with a private GitHub observation double."""
    from ops.github_app_vps import managed

    from tests.support.committed_project import git

    trial, _, cert, _ = independent
    state, opened = _journal(ready, trial)
    verified = opened()
    result = verified.verify()
    trial.api.runs.append(dict(result, id=733, app={"id": APP}))
    target = Forge()
    target.head = cert.candidate[4:]
    target.base = target.tip = cert.base[4:]
    target.pr["base"]["sha"] = target.base
    target.pr["head"]["sha"] = target.head
    checkout = trial.root
    target.tree = git(checkout, "rev-parse", "HEAD^{tree}")
    # The disposable forge moves main independently of the verification checkout.
    git(checkout, "checkout", "-q", "--detach", target.head)
    git(checkout, "update-ref", "refs/heads/main", target.base)
    observations = trial.api
    observations.run["status"] = "completed"
    b = target.boundary
    snapshot = dict(
        mode="managed",
        automatic=True,
        project=cert.project,
        epoch=cert.epoch,
        policy=cert.policy,
        writer=cert.issuer,
        branch=b.branch,
        repository=b.repository,
        verifier=APP,
        merger=b.merger,
        ruleset=b.ruleset,
        checks=verified.policy.required(),
    )
    state["policy"] = snapshot
    state["trial"] = trial
    state["forge"] = target
    state["verifier"] = opened

    def squash(number, head):
        assert git(checkout, "rev-parse", "refs/heads/main") == target.base
        sha = git(
            checkout,
            "-c",
            "user.name=Integration",
            "-c",
            "user.email=integration@example.invalid",
            "commit-tree",
            target.tree,
            "-p",
            target.base,
            "-m",
            "Verified ORD-17",
        )
        git(checkout, "update-ref", "refs/heads/main", sha, target.base)
        target.merge = sha
        return target.send(number, head)

    m = replace(_merger(tmp_path, target), send=squash)
    state["merger"] = m

    def integrate():
        return managed.integrate(
            state.get("owner") or ready.coordinator(),
            opened(),
            m,
            run_id=79,
            enrollment=lambda: state["policy"],
        )

    return state, integrate


class ChangingTarget:
    """One PR and Git ref, separately authenticated verifier and writer."""

    def __init__(self, path):
        from beadloom.application.work.publication import external_gate
        from tests.support.committed_project import git
        from tests.support.independent_verifier import CHECK

        self.ready = candidate_scenario(path / "host")
        self.root = self.ready.rig.controls.root
        owner = self.ready.coordinator()
        self.cert = owner.certificate()
        trial = self.trial = Trial(path, (self.root, owner.b, self.cert))
        git(trial.root, "checkout", "--detach", "-q")
        self.state, self.integrate = _managed_path(
            self.ready, (trial, None, self.cert, None), path
        )
        self.forge = self.state["forge"]
        self.path = path
        self.landed = False
        trial.api.pr = self.forge.pr
        trial.api.change = self.sync
        ctl = self.ready.rig.controls
        ctl.binding = replace(ctl.binding, verifier=f"github-app:{APP}", check=CHECK)
        self.ready.channel = external_gate(self.root, trial.vault)
        self.controls = self.ready.controls()
        self.verifier = self._reader()
        owner = self.state["owner"] = self.ready.coordinator()
        owner.controls = self._host(self.controls).controls
        self.initial = self._call(self.controls, {"key": "ORD-17"})
        assert self.initial["trust"] == "managed"
        self.request = dict(self.initial["requests"]["complete"], request_id="land-once")
        assert self.journal_state() == (18, False, 0)

    def sync(self, path):
        self.trial.api.branch["commit"]["sha"] = self.forge.tip

    def _reader(self):
        verifier = self.state["verifier"]()

        def get(endpoint):
            path = endpoint.removeprefix("repos/team/shop")
            if path.startswith(("/git/", "/rules/", "/rulesets/")):
                return self.forge.get(path)
            return self.trial.api(endpoint)

        return replace(verifier, target=replace(verifier.target, get=get))

    def land(self):
        from tests.support.committed_project import git

        proof = self.integrate()
        assert self.forge.calls == 1 and len(proof.verified.checks) == 9
        assert git(self.trial.root, "rev-parse", "refs/heads/main") == proof.commit
        assert git(self.trial.root, "rev-parse", proof.commit + "^") == self.cert.base[4:]
        assert git(self.trial.root, "rev-parse", proof.commit + "^{tree}") == self.forge.tree
        assert self.forge.pr["state"] == "closed" and self.forge.tip == proof.commit
        self.landed = True

    def _host(self, controls):
        from ops.github_app_vps import managed

        from beadloom.application.work.bridge import WorkHost

        verifier = self.trial.verifier()
        provider = replace(
            verifier,
            binding=controls.binding,
            target=replace(verifier.target, clock=controls.clock),
        )
        channel = replace(controls, integration=provider.observe)
        if self.landed:
            reader = self.verifier if controls is self.controls else self._reader()
            channel = managed.readback(
                channel,
                reader,
                self.forge.boundary,
                decision=_merger(self.path, self.forge).managed_decision,
                enrollment=lambda: self.state["policy"],
            )
        return WorkHost(
            replace(self.ready.rig.journal),
            channel,
            self.ready.ports(),
            b"s" * 32,
            rooms=self.ready.rooms,
            gate=self.ready.channel,
            remote=lambda: self.ready.remote,
        )

    def _call(self, controls, body, *, write=False):
        from beadloom.application.work.protocol import dispatch

        return dispatch(
            self.root, body, write=write, tracker=lambda _: (), host=self._host(controls)
        )

    def apply(self):
        return self._call(self.controls, self.request, write=True)

    def fresh_read(self):
        """Only simulate external services, enrolment and a new authentication grant."""
        import os
        from concurrent.futures import ProcessPoolExecutor
        from copy import copy
        from multiprocessing import get_context

        binding = replace(self.controls.binding, generation="fresh-session")
        assert binding.generation != self.controls.binding.generation
        api = copy(self.trial.api)
        api.change = None
        api.calls = []
        with ProcessPoolExecutor(1, mp_context=get_context("spawn")) as pool:
            pid, result = pool.submit(
                _read_in_fresh_process,
                self.path,
                self.request["task"],
                binding,
                self.controls.transitions(),
                self.controls.isolation(),
                self.ready.project.tracker.read(),
                self.ready.records.outcomes,
                self.forge,
                api,
                self.trial.verifier().policy,
                {k: self.state[k] for k in ("current", "public", "policy", "now")},
            ).result(timeout=120)
        assert pid != os.getpid()
        return result

    def journal_state(self):
        with replace(self.ready.rig.journal).locked() as tx:
            markers = sum(str(r).count("WORK COMPLETE") for r in self.ready.project.tracker.read())
            return tx.read("ORD-17").version, tx.pending("ORD-17") is not None, markers


def _read_in_fresh_process(
    path, task, binding, guards, isolation, rows, outcomes, forge, api, policy, authority
):
    """Re-open both private stores, independent reader and writer without a merge response."""
    import os

    from ops.github_app_vps import managed

    from beadloom.application.work.bridge import WorkHost
    from beadloom.application.work.project_records import ProjectBook
    from beadloom.application.work.protection import ControlChannel
    from beadloom.application.work.protocol import dispatch
    from beadloom.application.work.publication import external_gate
    from beadloom.application.work.role_model import RoleSource
    from beadloom.application.work.target import GitHubTarget
    from beadloom.application.work.tracker import WorkflowPorts
    from beadloom.application.work.verifier import GitHubVerifier
    from beadloom.infrastructure.work_host.journal import Journal
    from tests.support.role_authority import Rooms
    from tests.support.transfer_authority import MemoryTracker

    def no_write(*args):
        raise AssertionError("read-back attempted a write")

    def get(endpoint):
        suffix = endpoint.removeprefix("repos/team/shop")
        if suffix.startswith(("/git/", "/rules/", "/rulesets/")):
            return forge.get(suffix)
        api.branch["commit"]["sha"] = forge.tip
        return api(endpoint)

    def measure(probe):
        return replace(probe, observation=replace(probe.observation, subject=binding))

    journal = Journal(path / "host/private", binding.project, binding.epoch)
    target = GitHubTarget(project="shop", repo="team/shop", repository_id=42, get=get)
    root = path / "candidate"
    verifier = managed.attach(
        GitHubVerifier(
            target=target,
            binding=replace(binding, root=root),
            policy=policy,
            number=17,
            gate=external_gate(root, path / "trusted"),
        ),
        public=authority["public"],
        generation=3,
        current=lambda: authority["current"],
        clock=lambda: authority["now"],
    )
    ledger = replace(_merger(path, forge), send=no_write)
    channel = managed.readback(
        ControlChannel(
            binding=binding,
            current=lambda: binding,
            transitions=lambda: measure(guards),
            integration=verifier.observe,
            isolation=lambda: measure(isolation),
            clock=lambda: 50.0,
        ),
        verifier,
        forge.boundary,
        decision=ledger.managed_decision,
        enrollment=lambda: authority["policy"],
    )
    records = ProjectBook(
        journal,
        channel,
        outcomes=outcomes,
        resolve=no_write,
        verify=no_write,
        findings=no_write,
        permit=no_write,
    )
    roles = RoleSource(lambda *_: False, no_write, no_write, no_write, no_write, no_write)
    ports = WorkflowPorts(MemoryTracker(rows=rows), records, no_write, roles)
    host = WorkHost(
        journal,
        channel,
        ports,
        b"s" * 32,
        rooms=Rooms(),
        gate=external_gate(binding.root, path / "trusted"),
    )
    result = dispatch(binding.root, {"task": task}, write=False, tracker=no_write, host=host)
    return os.getpid(), result


class MeasuredReadback:
    """Measure only requests made by the independent reader after the lost reply."""

    def __init__(self, path):
        from threading import local

        from ops.github_app_vps import managed

        from beadloom.application.work.project_records import ProjectBook

        case = self.case = ChangingTarget(path)
        case.land()
        case.ready.project.tracker.lose_after = "comment"
        assert case.apply()["outcome"] == "partial"
        assert case.journal_state() == (18, True, 1)

        old = case.controls.binding
        case.ready.rig.controls.binding = replace(old, generation="lead-replacement")
        controls = case.ready.controls()
        expected = (controls.binding, old.generation, case.request["request_id"])
        controls = replace(controls, replaces=lambda *args: args == expected)
        self.samples = []
        self.active = local()
        self.before_get = None
        verifier = case._reader()

        def get(endpoint):
            batch = self.active.batch
            batch.append(endpoint)
            if self.before_get:
                self.before_get(endpoint, len(batch))
            return verifier.target.get(endpoint)

        channel = managed.readback(
            controls,
            replace(verifier, target=replace(verifier.target, get=get)),
            case.forge.boundary,
            decision=_merger(path, case.forge).managed_decision,
            enrollment=lambda: case.state["policy"],
        )
        host = case._host(controls)
        records = case.ready.records
        book = ProjectBook(
            host.journal,
            channel,
            outcomes=records.outcomes,
            resolve=records.resolve,
            verify=records.verify,
            findings=records.findings,
            permit=records.permit,
        )
        self.host = replace(host, controls=channel, ports=replace(host.ports, records=book))

    def call(self, body=None, *, host=None):
        from beadloom.application.work.protocol import dispatch

        self.active.batch = []
        self.samples.append(self.active.batch)
        return dispatch(
            self.case.root,
            body or {"task": self.case.request["task"]},
            write=body is not None,
            tracker=lambda _: (),
            host=host or self.host,
        )
