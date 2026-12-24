"""One real candidate, a separate trusted directory and in-memory GitHub GETs."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict, replace
from unittest.mock import patch

from beadloom.application.work.plan_model import canonical
from beadloom.application.work.projection import digest
from tests.support.committed_project import commit_project, git
from tests.support.role_authority import Scenario, publication
from tests.support.transfer_authority import prepared

ACTIONS = (
    "gate",
    "tests (3.10)",
    "tests (3.11)",
    "tests (3.12)",
    "tests (3.13)",
    "site-build",
    "tests-locale (C)",
    "tests-locale (en_US.ISO-8859-1)",
)
WORKFLOW = ".github/workflows/ci.yml"
LOCAL = ".github/actions/gate/action.yml"
CHECK = "beadloom/workflow"
APP = 87654321  # fictitious, never used against GitHub
REPO = "team/shop"


def candidate_scenario(path):
    def commit(root):
        workflow = root / WORKFLOW
        workflow.parent.mkdir(parents=True)
        workflow.write_text(
            "name: CI\non: pull_request\njobs:\n  gate:\n    runs-on: ubuntu-latest\n"
            "    steps:\n      - uses: ./.github/actions/gate\n",
            encoding="utf-8",
        )
        action = root / LOCAL
        action.parent.mkdir(parents=True)
        action.write_text(
            "name: Gate\ndescription: Check work\nruns:\n  using: composite\n"
            "  steps:\n    - shell: bash\n      run: beadloom ci\n",
            encoding="utf-8",
        )
        return commit_project(root)

    with patch("tests.support.committed_project.commit_project", commit):
        project = prepared(path, versioned=True, issues=())
    scenario = Scenario(path, project=project)
    root = project.rig.controls.root
    (root / "src/orders.py").write_text(
        "def count(rows): return len(set(rows))\n", encoding="utf-8"
    )
    git(root, "add", "--", "src/orders.py")
    git(
        root,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=t@example.invalid",
        "commit",
        "-q",
        "-m",
        "count orders once",
    )
    revision = "git:" + git(root, "rev-parse", "HEAD")
    scenario.finish("dev", at=revision)
    scenario.finish("test")
    scenario.review()
    scenario.finish("tech-writer")
    return scenario


def real_candidate(path):
    scenario = candidate_scenario(path)
    owner = scenario.coordinator()
    return scenario.rig.controls.root, owner.controls.binding, owner.certificate()


class Trial:
    def __init__(self, path, original):
        root, binding, self.cert = original
        self.root = path / "candidate"
        # No writer journal or tracker accompanies the independent check.
        git(path, "clone", "-q", "--no-local", str(root), str(self.root))
        self.vault = path / "trusted"
        self.vault.mkdir(mode=0o700)
        self.binding = replace(binding, root=self.root, verifier=f"github-app:{APP}", check=CHECK)
        self.approved = asdict(publication(self.cert).current(root))
        self.proofs = [
            digest(canonical(asdict(w)).encode())
            for w in (*self.cert.obligations, *(w for e in self.cert.finished for w in e.evidence))
        ]
        self.publish()
        self.api = Api(self.cert)
        self.definition = digest((root / WORKFLOW).read_bytes())
        self.action = digest((root / LOCAL).read_bytes())

    def publish(self):
        for name, value in (
            ("current", {"target": self.approved, "witnesses": self.proofs}),
            ("certificate", asdict(self.cert)),
        ):
            file = self.vault / (name + ".json")
            file.write_text(canonical(value), encoding="utf-8")
            file.chmod(0o600)

    def verifier(self):
        from beadloom.application.work.publication import external_gate
        from beadloom.application.work.target import GitHubTarget
        from beadloom.application.work.verifier import CheckPolicy, GitHubVerifier

        target = GitHubTarget(project="shop", repo=REPO, repository_id=42, get=self.api)
        policy = CheckPolicy(
            check=CHECK,
            app_id=APP,
            actions=ACTIONS,
            workflow_id=88,
            workflow_path=WORKFLOW,
            definitions=((WORKFLOW, self.definition), (LOCAL, self.action)),
        )
        return GitHubVerifier(
            target=target,
            binding=self.binding,
            policy=policy,
            number=17,
            gate=external_gate(self.root, self.vault),
        )

    def publish_check(self):
        body = self.verifier().verify()
        self.api.runs.append({**body, "id": 733, "app": {"id": APP}})
        return body


class Api:
    def __init__(self, cert):
        self.calls = []
        self.repo = {"id": 42, "full_name": REPO}
        sha = cert.candidate[4:]
        self.branch = {"name": "main", "protected": True, "commit": {"sha": cert.base[4:]}}
        self.pr = {
            "number": 17,
            "state": "open",
            "merged": False,
            "base": {"ref": "main", "repo": self.repo, "sha": cert.base[4:]},
            "head": {"sha": sha, "repo": self.repo, "ref": "change"},
        }
        self.rules = {
            "enforce_admins": {"enabled": True},
            "allow_force_pushes": {"enabled": False},
            "allow_deletions": {"enabled": False},
            "required_pull_request_reviews": {},
            "required_status_checks": {
                "strict": True,
                "contexts": [*ACTIONS, CHECK],
                "checks": [{"context": n, "app_id": 15368} for n in ACTIONS]
                + [{"context": CHECK, "app_id": APP}],
            },
        }
        self.run = dict(
            id=79,
            repository=self.repo,
            workflow_id=88,
            path=WORKFLOW,
            event="pull_request",
            head_sha=sha,
            run_attempt=1,
            check_suite_id=66,
            head_repository=self.repo,
            head_branch="change",
            status="in_progress",
            pull_requests=[deepcopy(self.pr)],
        )
        self.jobs = []
        self.runs = []
        for i, name in enumerate(ACTIONS, 1):
            result = dict(name=name, status="completed", head_sha=sha, conclusion="success")
            self.runs.append(dict(result, id=i, app={"id": 15368}, check_suite={"id": 66}))
            self.jobs.append(
                dict(
                    result,
                    id=i,
                    run_id=79,
                    run_attempt=1,
                    check_run_url=f"https://api.github.com/repos/{REPO}/check-runs/{i}",
                )
            )
        self.extra = 0
        self.change = None

    def __call__(self, endpoint):
        prefix = f"repos/{REPO}"
        assert endpoint.startswith(prefix)
        path = endpoint[len(prefix) :]
        self.calls.append(path)
        if self.change:
            self.change(path)
        data = {
            "": self.repo,
            "/branches/main": self.branch,
            "/branches/main/protection": self.rules,
            "/pulls/17": self.pr,
            "/actions/runs/79": self.run,
            f"/actions/runs/79/attempts/{self.run.get('run_attempt')}/jobs?per_page=100": dict(
                total_count=len(self.jobs), jobs=self.jobs
            ),
            f"/commits/{self.run['head_sha']}/check-runs?filter=latest&per_page=100": dict(
                total_count=len(self.runs) + self.extra, check_runs=self.runs
            ),
        }
        return deepcopy(data[path])
