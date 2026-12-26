"""Offline primary-project profile checks. Every variable pin is synthetic."""
# beadloom:component=work-host

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import TYPE_CHECKING

import pytest
from ops.github_app_vps import managed, merge_host, primary
from ops.workhost_vps.check import inspect_profile, main
from ops.workhost_vps.profile import template
from ops.workhost_vps.verifier import primary_verifier

from beadloom.application.work.policy import read_policy
from beadloom.application.work.tracker import TrackerError

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.verifier import GitHubVerifier

Profile = dict[str, dict[str, object]]


def _pin(name: str) -> str:
    return "sha256:" + hashlib.sha256(name.encode()).hexdigest()


def _enrollment(data: Profile) -> dict[str, object]:
    return dict(
        mode="managed",
        automatic=True,
        project=data["binding"]["project"],
        epoch=data["binding"]["epoch"],
        writer=data["binding"]["writer"],
        policy=data["binding"]["policy"],
        repository=primary.RID,
        branch="main",
        ruleset=1234,
        verifier=primary.APP,
        merger=merge_host.APP,
        checks={key: f"github-app:{value}" for key, value in primary.REQUIRED.items()},
    )


def _writer_pin(public: str) -> str:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

    key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public))
    der = key.public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)
    return "sha256:" + hashlib.sha256(der).hexdigest()


def _rule(data: Profile) -> dict[str, object]:
    rule = dict(merge_host.target("main", 1234).definition(), **data["rule"])
    del rule["snapshot"]
    return rule


def _protected(get, data):
    def read(endpoint):
        if endpoint.endswith("/rulesets/1234"):
            return _rule(data)
        if endpoint.endswith("/rules/branches/main"):
            return [
                dict(
                    type="update",
                    ruleset_id=1234,
                    ruleset_source_type="Repository",
                    ruleset_source=primary.REPO,
                )
            ]
        return get(endpoint)

    return read


@pytest.fixture
def complete() -> Profile:
    data = template()
    data["site"].update(
        provider="test",
        region="test-1",
        operator="operator-a",
        verifier_operator="operator-b",
        host="writer.invalid",
        verifier_host="verifier.invalid",
        recovery_host="archive.invalid",
        retention_days=30,
    )
    data["binding"].update(
        project="synthetic",
        epoch=hashlib.sha256(b"epoch-2").hexdigest(),
        writer="writer-1",
        policy=_pin("policy"),
        conversion=hashlib.sha256(b"conversion").hexdigest(),
        operator_release=_pin("release"),
        issued=int(time.time()) - 120,
        expires=int(time.time()) + 600,
    )
    data["binding"]["enrollment"] = primary.digest(_enrollment(data))
    data["state"].update(
        tracker_uuid="18aa5102-4778-4cb0-a842-25c8af981fd0",
        embedded_identity=_pin("physical-store").split(":")[1],
    )
    data["worker"].update(image=_pin("image"), quota_mib=512, job_policy=_pin("jobs"))
    data["entry"].update(launcher=_pin("launcher"), identities=_pin("identities"))
    data["keys"] = {name: _pin(name) for name in data["keys"]}
    data["definitions"] = {name: _pin(name) for name in primary.DEFINITIONS}
    data["rule"].update(
        id=1234,
        node_id="test-id",
        created_at="2026-01-02T10:00:00Z",
        updated_at="2026-01-02T10:01:00Z",
    )
    data["rule"]["snapshot"] = primary.digest(_rule(data))
    return data


def _write(tmp_path: Path, data: Profile | bytes) -> tuple[Path, str]:
    path = tmp_path.resolve() / "operator.json"
    raw = data if isinstance(data, bytes) else json.dumps(data).encode()
    path.write_bytes(raw)
    path.chmod(0o600)
    return path, hashlib.sha256(raw).hexdigest()


def test_primary_readers_agree_without_enrolling(
    tmp_path: Path, complete: Profile, capsys: pytest.CaptureFixture[str]
) -> None:
    path, pin = _write(tmp_path, complete)
    before = path.read_bytes()
    assert main(["--check", str(path), pin]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "offline_profile_valid"
    assert report["allowed_actions"] == [] and report["activation"] == "blocked"
    assert set(report["controls"].values()) == {"unverified"}
    assert list(tmp_path.iterdir()) == [path] and path.read_bytes() == before

    boundary = merge_host.target("main", 1234)
    expected = _enrollment(complete)
    verifier = _verifier(tmp_path, complete, tmp_path / "candidate")
    policies = verifier.policy
    assert len(policies.required()) == 9
    assert set(dict(policies.definitions)) == {
        primary.FILE,
        ".github/actions/beadloom-gate/action.yml",
    }
    assert policies.workflow_id == primary.WORKFLOW and policies.workflow_path == primary.FILE
    actual = managed._policy(
        verifier,
        SimpleNamespace(issuer=expected["writer"], **complete["binding"]),
        boundary,
        lambda: expected,
    )
    assert primary.digest(actual) == complete["binding"]["enrollment"]
    rule = dict(boundary.definition(), **complete["rule"])
    del rule["snapshot"]
    snapshot = {
        "": {"id": primary.RID, "full_name": primary.REPO},
        "/rulesets/1234": rule,
        "/rules/branches/main": [
            {
                "type": "update",
                "ruleset_id": 1234,
                "ruleset_source_type": "Repository",
                "ruleset_source": primary.REPO,
            }
        ],
    }
    assert boundary.verify(snapshot.__getitem__, rule, observer=True) == rule


@pytest.mark.parametrize(
    ("section", "key", "value"),
    [
        ("binding", "epoch", "other"),
        ("binding", "conversion", _pin("conversion")),
        ("binding", "conversion", "0" * 64),
        ("state", "checkout", "/var/lib/beadloom-workhost/project"),
        ("state", "tracker", "/var/lib/beadloom-workhost/project/.beads/embeddeddolt"),
        ("state", "journal", "/var/lib/beadloom-workhost/journal"),
        ("state", "lock", "/var/lib/beadloom-workhost/journal/writer.lock"),
        ("binding", "issued", True),
        ("binding", "expires", 1),
        ("evidence", "readback_seconds", 31),
        ("evidence", "result_seconds", 600),
        ("evidence", "live_generation", False),
        ("state", "private_keys", ["writer", "merger"]),
        ("binding", "policy", _pin("changed")),
        ("binding", "project", "../other"),
        ("binding", "writer", "github-app:6274449"),
        ("binding", "enrollment", _pin("other")),
        ("site", "verifier_host", "writer.invalid"),
        ("site", "recovery_host", "WRITER.INVALID"),
        ("site", "operator", "operator-b"),
        ("site", "retention_days", True),
        ("state", "tracker_uuid", "bad"),
        ("state", "embedded_identity", "0" * 64),
        ("state", "journal", "/var/lib/beadloom-workers/journal"),
        ("state", "writers", 1.0),
        ("state", "storage", "network"),
        ("worker", "quota_mib", 0),
        ("worker", "image", "latest"),
        ("worker", "network", True),
        ("worker", "socket", "tcp://example.invalid:2375"),
        ("worker", "mounts", ["/", "/work"]),
        ("keys", "writer", _pin("merger")),
        ("keys", "publisher", _pin("verifier")),
        ("entry", "channel", "tcp"),
        ("entry", "shell", 0),
        ("entry", "allow_forwarding", True),
        ("entry", "max_body", 2**30),
        ("target", "branch", "feature"),
        ("target", "repository", 123),
        ("target", "merger", primary.APP),
        ("target", "workflow", 1),
        ("checks", primary.CHECK, "github-app:15368"),
        ("checks", "gate", "github-app:6274449"),
        ("definitions", primary.FILE, "no-digest"),
        ("rule", "id", True),
        ("rule", "updated_at", "2026-01-02T10:01:01Z"),
        ("rule", "node_id", ""),
        ("rule", "snapshot", _pin("other")),
        ("entry", "private_key", "forbidden-value"),
    ],
)
def test_rejects_bad_profile_even_if_pinned(
    tmp_path: Path, complete: Profile, section: str, key: str, value: object
) -> None:
    complete[section][key] = value
    report = inspect_profile(*_write(tmp_path, complete))
    assert report["status"] == "invalid_profile"
    assert report["activation"] == "blocked"
    assert "forbidden-value" not in repr(report)


def test_pins_are_mandatory_and_every_template_field_is_checked(
    tmp_path: Path, complete: Profile
) -> None:
    path, _ = _write(tmp_path, complete)
    assert inspect_profile(path, "")["status"] == "digest_mismatch"
    for group, values in complete.items():
        for key in values:
            data = {**complete, group: {k: v for k, v in values.items() if k != key}}
            assert inspect_profile(*_write(tmp_path, data))["status"] == "invalid_profile"


@pytest.mark.parametrize(
    "raw",
    [b'{"x":4,"x":4}', b'{"a":NaN}', b"\xff", b"[]" * 50000, b"[" * 2000, b"{}"],
)
def test_bad_input_never_escapes(
    tmp_path: Path, raw: bytes, capsys: pytest.CaptureFixture[str]
) -> None:
    path, pin = _write(tmp_path, raw)
    assert main(["--check", str(path), pin]) == 1
    output = capsys.readouterr()
    assert not output.err and str(path) not in output.out
    assert json.loads(output.out)["activation"] == "blocked"


@pytest.mark.parametrize(
    "make_unsafe",
    [
        lambda path: path.chmod(0o644),
        lambda path: path.parent.chmod(0o755),
        lambda path: path.with_suffix(".alias").hardlink_to(path),
        lambda path: (path.parent / ".git").mkdir(),
    ],
)
def test_require_private_operator_custody(
    tmp_path: Path, complete: Profile, make_unsafe: Callable[[Path], object]
) -> None:
    path, pin = _write(tmp_path, complete)
    make_unsafe(path)
    assert inspect_profile(path, pin)["status"] == "unsafe_input"


def test_rejects_link_and_mixed_arguments(
    tmp_path: Path, complete: Profile, capsys: pytest.CaptureFixture[str]
) -> None:
    path, pin = _write(tmp_path, complete)
    link = path.with_suffix(".link")
    link.symlink_to(path)
    assert inspect_profile(link, pin)["status"] == "unsafe_input"
    assert main(["--template", str(path), pin]) == 2
    assert str(path) not in capsys.readouterr().err
    assert main(["--template"]) == 0
    assert json.loads(capsys.readouterr().out) == template()


def test_expiry_is_exclusive(tmp_path: Path, complete: Profile) -> None:
    complete["binding"].update(issued=100, expires=201)
    path, pin = _write(tmp_path, complete)
    for instant in (99, 201):
        assert inspect_profile(path, pin, now=instant)["status"] == "outside_window"
    for instant in (100, 200):
        assert inspect_profile(path, pin, now=instant)["status"] == "offline_profile_valid"


def test_review_copy_tracks_real_project_inputs() -> None:
    from tests.support.repository_root import REPO_ROOT

    displayed = REPO_ROOT / "ops/workhost_vps/profile.example.json"
    assert displayed.read_text(encoding="utf-8") == json.dumps(template(), indent=2) + "\n"
    assert template()["state"]["private_keys"] == ["writer"]
    assert {"app_signer", "verifier", "publisher", "merger"} <= template()["keys"].keys()


def test_repeated_known_keys_and_partial_mismatch_are_invalid(
    tmp_path: Path, complete: Profile
) -> None:
    raw = json.dumps(complete).replace('"writers": 1', '"writers": 1, "writers": 1')
    assert inspect_profile(*_write(tmp_path, raw.encode()))["status"] == "invalid_profile"
    complete["worker"]["image"] = None
    complete["binding"]["epoch"] = hashlib.sha256(b"changed").hexdigest()
    assert inspect_profile(*_write(tmp_path, complete))["status"] == "invalid_profile"


def test_rule_revision_is_checked_even_during_preparation(
    tmp_path: Path, complete: Profile
) -> None:
    complete["site"]["region"] = None
    complete["rule"]["id"] = 5678
    assert inspect_profile(*_write(tmp_path, complete))["status"] == "invalid_profile"


def test_private_file_must_not_live_under_an_untrusted_parent(
    tmp_path: Path, complete: Profile
) -> None:
    area = tmp_path / "area"
    area.mkdir(mode=0o700)
    path, pin = _write(area, complete)
    tmp_path.chmod(0o777)
    assert inspect_profile(path, pin)["status"] == "unsafe_input"


def test_profile_uses_the_migrated_store_in_place(tmp_path: Path, complete: Profile) -> None:
    """Verify real Switch paths, physical identity and journal against a synthetic store."""
    from tests.support.work_migration import session, write

    from beadloom.infrastructure.work_host.journal import Journal, State
    from beadloom.services.bd_seam.work import embedded_identity

    run = session(tmp_path)
    tracker = str(complete["state"]["tracker_uuid"])
    run = replace(run, recipe=replace(run.recipe, tracker_project_id=tracker))
    metadata = dict(backend="dolt", dolt_mode="embedded", dolt_database="shop", project_id=tracker)
    write(run.source, ".beads/metadata.json", json.dumps(metadata))
    write(run.source, ".beads/embeddeddolt/shop/.dolt/repo_state.json", "{}")
    plan = run.preview()
    assert not plan.blockers
    installed = run.apply(plan.digest)
    assert installed == run.active()

    def mapped(key: str) -> Path:
        # Relocate the test vault as a unit, preserving the profile's relative layout.
        return run.vault / Path(str(complete["state"][key])).relative_to(
            "/var/lib/beadloom-workhost"
        )

    assert mapped("vault") == run.vault
    assert mapped("switch_lock") == run.vault / "writer.lock"
    assert mapped("switch_lock").is_file() and mapped("switch_lock") != mapped("lock")
    assert mapped("switch_state") == run.vault / "state.json"
    assert mapped("checkout") == installed.root
    assert mapped("tracker") == installed.root / ".beads/embeddeddolt"
    assert mapped("journal") == run.vault / "authority"
    assert mapped("lock") == mapped("journal") / "writer.lock"
    assert mapped("lock").is_file()
    state = json.loads(mapped("switch_state").read_bytes())
    policy = read_policy(installed.root)
    identity = embedded_identity(installed.root, tracker_id=tracker)
    assert state["tracker"] == identity != embedded_identity(run.source, tracker_id=tracker)
    assert state["approved"] == plan.digest
    journal = Journal(mapped("journal"), run.recipe.project, installed.epoch)
    with journal.locked() as operations:
        assert operations.read("@publication") == State(1, plan.digest)
    complete["binding"].update(
        epoch=installed.epoch, project=policy.project, policy=policy.digest, conversion=plan.digest
    )
    complete["binding"]["enrollment"] = primary.digest(_enrollment(complete))
    complete["state"]["embedded_identity"] = identity
    assert inspect_profile(*_write(tmp_path, complete))["status"] == "offline_profile_valid"
    assert run.active() == installed


@pytest.mark.parametrize("epoch", ["before", _pin("epoch"), "0" * 64])
def test_rejects_non_switch_epoch_even_with_matching_enrollment(
    tmp_path: Path, complete: Profile, epoch: str
) -> None:
    complete["binding"]["epoch"] = epoch
    complete["binding"]["enrollment"] = primary.digest(_enrollment(complete))
    assert inspect_profile(*_write(tmp_path, complete))["status"] == "invalid_profile"


def _candidate(tmp_path: Path, complete: Profile) -> tuple[Path, str]:
    from tests.support.committed_project import commit_project
    from tests.support.work_migration import write

    files = {
        primary.FILE: "jobs:\n  gate:\n    steps: [{uses: ./.github/actions/beadloom-gate}]\n",
        ".github/actions/beadloom-gate/action.yml": "runs: {using: composite, steps: []}\n",
        ".beadloom/config.yml": "work: {version: 1, project_id: synthetic}\n",
        ".beadloom/flow.yml": "{}\n",
    }
    complete["definitions"] = {name: _pin(body) for name, body in files.items()}
    root = tmp_path / "candidate"
    for name, text in files.items():
        write(root, name, text)
    return root, "git:" + commit_project(root)


def _verifier(tmp_path: Path, complete: Profile, root: Path) -> GitHubVerifier:
    from tests.support.flow_controls import control_rig

    from beadloom.application.work.acceptance import GateSource
    from beadloom.application.work.target import GitHubTarget

    pins = complete["binding"]
    binding = replace(
        control_rig(tmp_path).binding,
        root=root,
        project=str(pins["project"]),
        writer=str(pins["writer"]),
        policy=str(pins["policy"]),
        epoch=str(pins["epoch"]),
        verifier=f"github-app:{primary.APP}",
        check=primary.CHECK,
    )
    target = GitHubTarget(
        project=binding.project, repo=primary.REPO, repository_id=primary.RID, get=lambda _: {}
    )
    return primary_verifier(
        *_write(tmp_path, complete),
        binding=binding,
        target=target,
        gate=GateSource(lambda _: None, lambda _: None, lambda _: False),
        number=17,
        read_rule=lambda: _rule(complete),
        enrollment=lambda: _enrollment(complete),
    )


def _bind(complete: Profile, root: Path) -> None:
    complete["binding"]["policy"] = read_policy(root).digest
    complete["binding"]["enrollment"] = primary.digest(_enrollment(complete))


def test_all_four_committed_inputs_share_one_revision(tmp_path: Path, complete: Profile) -> None:
    from beadloom.infrastructure.work_host.tree import TreeError, validate_paths

    root, revision = _candidate(tmp_path, complete)
    _bind(complete, root)
    verifier = _verifier(tmp_path, complete, root)
    verifier._inputs(revision)
    with pytest.raises(TreeError, match="unsafe_path"):
        validate_paths((".beadloom/flow.yml",))
    with pytest.raises(TrackerError):
        verifier._inputs("git:" + "f" * 40)
    with pytest.raises(TrackerError):
        replace(verifier, binding=replace(verifier.binding, policy=_pin("other")))._inputs(
            revision
        )
    (tmp_path / "operator.json").write_text("{}", encoding="utf-8")
    with pytest.raises(TrackerError):
        verifier._inputs(revision)


@pytest.mark.parametrize("name", tuple(primary.DEFINITIONS))
@pytest.mark.parametrize("change", ["wrong-pin", "absent", "link", "directory", "local"])
def test_inputs_are_all_mandatory(
    tmp_path: Path, complete: Profile, name: str, change: str
) -> None:
    from tests.support.committed_project import git

    root, revision = _candidate(tmp_path, complete)
    _bind(complete, root)
    if change == "wrong-pin":
        complete["definitions"][name] = _pin("changed")
    elif change == "local":
        with (root / name).open("a", encoding="utf-8") as file:
            file.write("# equivalent local edit\n")
    else:
        path = root / name
        path.unlink()
        if change == "link":
            path.symlink_to(tmp_path / "operator.json")
        if change == "directory":
            path.mkdir()
            (path / "nested").write_bytes(b"unapproved")
        git(root, "add", "--", name)
        git(
            root,
            "-c",
            "user.name=Test",
            "-c",
            "user.email=t@example.invalid",
            "commit",
            "-qm",
            "change a required input",
        )
        revision = "git:" + git(root, "rev-parse", "HEAD")
    with pytest.raises(TrackerError):
        _verifier(tmp_path, complete, root)._inputs(revision)


def test_policy_is_required_even_when_all_four_raw_bytes_are_approved(
    tmp_path: Path, complete: Profile
) -> None:
    from tests.support.committed_project import git

    root, _ = _candidate(tmp_path, complete)
    _bind(complete, root)
    name = ".beadloom/config.yml"
    (root / name).write_bytes(b"{}\n")
    complete["definitions"][name] = _pin("{}\n")
    git(root, "add", "--", name)
    git(
        root,
        "-c",
        "user.name=Test",
        "-c",
        "user.email=t@example.invalid",
        "commit",
        "-qm",
        "disable policy",
    )
    revision = "git:" + git(root, "rev-parse", "HEAD")
    with pytest.raises(TrackerError):
        _verifier(tmp_path, complete, root)._inputs(revision)


@pytest.fixture
def live_trial(tmp_path: Path, complete: Profile, monkeypatch: pytest.MonkeyPatch):
    """A synthetic forge and journal, a separate clone and the actual managed reader."""
    from ops.github_app_vps.ledger import keys
    from tests.support import independent_verifier as fixture
    from tests.support import plan_authority, transfer_authority
    from tests.support.committed_project import commit_project
    from tests.support.work_migration import write

    from beadloom.infrastructure.work_host.journal import Journal

    epoch = str(complete["binding"]["epoch"])
    original_request = plan_authority.PlanningRig.request

    def request(*args):
        return replace(original_request(*args), authority_epoch=epoch)

    def plan(root, kind, *, issue_log=False):
        rig = plan_authority.planning_rig(root, kind, issue_log=issue_log)
        rig.controls.binding = replace(rig.controls.binding, epoch=epoch)
        rig.journal = Journal.initialise(root.resolve() / "epoch", "shop", epoch)
        return rig

    def commit(root: Path) -> str:
        write(root, ".beadloom/flow.yml", "{}\n")
        workflow = root / primary.FILE
        original = workflow.read_text(encoding="utf-8")
        workflow.write_text(
            original.replace("actions/gate", "actions/beadloom-gate"), encoding="utf-8"
        )
        return commit_project(root)

    # Adapt fixture identities and files. All verifier methods run unmodified.
    monkeypatch.setattr(transfer_authority, "planning_rig", plan)
    monkeypatch.setattr(plan_authority.PlanningRig, "request", request)
    monkeypatch.setattr(fixture, "LOCAL", ".github/actions/beadloom-gate/action.yml")
    monkeypatch.setattr(fixture, "REPO", primary.REPO)
    monkeypatch.setattr(fixture, "APP", primary.APP)
    monkeypatch.setattr(fixture, "commit_project", commit)
    scenario = fixture.candidate_scenario(tmp_path / "source")
    owner = scenario.coordinator()
    certificate = owner.certificate()
    trial = fixture.Trial(
        tmp_path, (scenario.rig.controls.root, owner.controls.binding, certificate)
    )
    trial.api.repo["id"] = primary.RID
    trial.api.run.update(workflow_id=primary.WORKFLOW, pull_requests=[trial.api.pr])
    original = trial.verifier()
    complete["binding"].update(project=certificate.project, writer=certificate.issuer)
    _bind(complete, trial.root)
    for name in complete["definitions"]:
        raw = (scenario.rig.controls.root / name).read_bytes()
        complete["definitions"][name] = "sha256:" + hashlib.sha256(raw).hexdigest()
    from ops.workhost_vps.verifier import primary_attach

    _, secret, public = keys()
    complete["keys"]["writer"] = _writer_pin(public)
    profile, approval = _write(tmp_path, complete)
    verifier = primary_verifier(
        profile,
        approval,
        binding=trial.binding,
        target=replace(
            original.target, repository_id=primary.RID, get=_protected(trial.api, complete)
        ),
        number=original.number,
        gate=original.gate,
        read_rule=lambda: _rule(complete),
        enrollment=lambda: _enrollment(complete),
    )
    packet = managed.export(
        owner, secret, repository=primary.RID, number=17, generation=3, issued=100, expires=200
    )
    live = primary_attach(
        verifier, public=public, generation=3, current=lambda: packet, clock=lambda: 110
    )
    result = live.verify()
    trial.api.runs.append(dict(result, id=733, app={"id": primary.APP}))
    return trial, owner.controls, profile, live, certificate, result, verifier, secret, public


def test_primary_verifier_rechecks_pins_around_real_git_and_all_nine_results(live_trial):
    trial, _, profile, live, certificate, result, *_ = live_trial
    cert, receipt, checks, _ = live.final_evidence(run_id=79)
    assert cert == certificate and receipt == result["external_id"]
    assert len(checks.checks) == 9

    def change(path: str) -> None:
        if "/attempts/" in path:
            profile.write_bytes(b"{}")

    trial.api.change = change
    with pytest.raises(TrackerError, match="operator_profile_changed"):
        live.final_evidence(run_id=79)


@pytest.fixture
def admission(tmp_path: Path, complete: Profile, monkeypatch: pytest.MonkeyPatch):
    """Use two distinct clock domains and an in-memory protected branch."""
    from tests.support import independent_verifier as fixture

    monkeypatch.setattr(fixture, "REPO", primary.REPO)
    monkeypatch.setattr(fixture, "APP", primary.APP)
    now = {"wall": 100.0, "mono": 700.0}
    monkeypatch.setattr(time, "time", lambda: now["wall"])
    complete["binding"].update(issued=100, expires=180)
    complete["keys"]["writer"] = _writer_pin("ab" * 32)
    verifier = _verifier(tmp_path, complete, tmp_path / "candidate")
    api = fixture.Api(SimpleNamespace(base=verifier.binding.base, candidate="git:" + "c" * 40))
    api.repo["id"] = primary.RID
    target = replace(verifier.target, get=_protected(api, complete), clock=lambda: now["mono"])
    return replace(verifier, target=target), api, now, tmp_path / "operator.json"


@pytest.mark.parametrize("event", ["expired", "not-issued", "changed", "withdrawn", "exposed"])
@pytest.mark.parametrize("during", [False, True])
def test_admission_checks_profile_before_and_after_the_read(admission, event, during):
    verifier, api, now, path = admission

    def change(_):
        api.change = None
        if event == "expired":
            now["wall"] = 180.0
        elif event == "not-issued":
            now["wall"] = 99.0
        elif event == "changed":
            path.write_bytes(b"{}")
        elif event == "withdrawn":
            path.rename(path.with_suffix(".retired"))
        else:
            path.chmod(0o644)

    if during:
        api.change = change
    else:
        change("")
    with pytest.raises(TrackerError, match="operator_profile_changed"):
        verifier.observe()
    assert bool(api.calls) is during


@pytest.mark.parametrize(
    ("before", "after", "end"),
    [(100.0, 101.0, 730.0), (178.0, 179.0, 702.0), (178.0, 150.0, 702.0), (110.0, 179.5, 701.5)],
)
def test_admission_uses_the_shorter_remaining_lifetime(admission, before, after, end):
    verifier, api, now, _ = admission
    now["wall"] = before

    def change(_):
        api.change = None
        now.update(wall=after, mono=701.0)

    api.change = change
    observed = verifier.observe()
    assert observed.observation.observed_at == 700.0
    assert observed.observation.expires_at == end
    assert dict(observed.required) == {k: f"github-app:{v}" for k, v in primary.REQUIRED.items()}
    now["mono"] = end
    with pytest.raises(TrackerError, match="stale_protection"):
        verifier._fresh(observed)


def test_admission_does_not_extend_a_spent_window_if_wall_time_moves_back(admission):
    verifier, api, now, _ = admission
    now["wall"] = 179.0

    def change(_):
        now.update(wall=120.0, mono=701.0)

    api.change = change
    with pytest.raises(TrackerError, match="stale_protection"):
        verifier.observe()


def test_admission_still_requires_the_other_eight_issuers(admission):
    verifier, api, _, _ = admission
    api.rules["required_status_checks"]["checks"][0]["app_id"] = primary.APP
    with pytest.raises(TrackerError, match="required_checks_changed"):
        verifier.observe()


@pytest.mark.parametrize("event", ["expired", "changed", "withdrawn", "spent", "valid"])
@pytest.mark.parametrize("when", ["observe", "revalidate", "reuse"])
def test_profile_bounds_squash_readback_and_phase_reuse(
    admission, complete, monkeypatch, event, when
):
    from ops.workhost_vps.verifier import primary_readback

    from beadloom.application.work.protection import (
        ControlChannel,
        Observation,
        Squash,
        SquashReader,
        read_phase,
    )

    verifier, _, now, path = admission
    now.update(channel=29.0, wall=178.0)
    binding = replace(verifier.binding, role="coordinator")
    controls = ControlChannel(
        binding=binding,
        current=lambda: binding,
        transitions=lambda: None,
        isolation=lambda: None,
        integration=verifier.observe,
        clock=lambda: now["channel"],
    )
    calls = []

    def change():
        if event == "expired":
            now["wall"] = 180.0
        elif event == "changed":
            path.write_bytes(b"{}")
        elif event == "withdrawn":
            path.rename(path.with_suffix(".old"))
        elif event == "spent":
            now.update(wall=110.0, channel=31.0)

    def observe():
        calls.append("observe")
        if when == "observe":
            change()
        return Squash(
            observation=Observation(binding, "ref", 29.0, 59.0),
            target=binding.target,
            head=binding.base,
            required=(),
            bypass=frozenset(),
            certificate=None,
            seal=None,
            verified=None,
            decision="original",
        )

    def revalidate(proof):
        calls.append("revalidate")
        assert proof.decision == "original"
        if when == "revalidate":
            change()

    def reader(channel, checked, boundary, **kwargs):
        assert checked.binding == verifier.binding and channel is controls
        return replace(controls, readback=SquashReader(observe, revalidate))

    monkeypatch.setattr(managed, "readback", reader)
    wrapped = primary_readback(
        controls,
        verifier,
        merge_host.target("main", 1234),
        decision=lambda _: None,
        enrollment=lambda: _enrollment(complete),
        pinned=_rule(complete),
        result=managed.ResultSource(public="ab" * 32, current=lambda: None, generation=lambda: 1),
    )
    assert isinstance(wrapped.readback, SquashReader)
    phase = read_phase(wrapped)
    if event != "valid" and when == "observe":
        with pytest.raises(TrackerError):
            phase.readback()
        assert calls == ["observe"]
        return
    first = phase.readback()
    assert first.observation.expires_at == 31.0
    if when == "reuse":
        assert phase.readback() == first
        change()
    if event == "valid":
        assert phase.readback() == first
        assert calls[-1] == "revalidate" and calls.count("observe") == 1
        return
    with pytest.raises(TrackerError):
        phase.readback()
    assert calls == ["observe", "revalidate"]


@pytest.mark.parametrize("route", ["checkpoint", "result"])
def test_real_managed_readback_retains_the_operator_deadline(
    live_trial, complete: Profile, monkeypatch: pytest.MonkeyPatch, route: str
) -> None:
    from dataclasses import asdict

    from ops.github_app_vps.integration import _timestamp
    from ops.workhost_vps.verifier import primary_readback
    from tests.support.committed_project import git

    from beadloom.application.work.protection import SquashReader, read_phase

    trial, controls, profile, live, _, _, detached, secret, public = live_trial
    cert, receipt, _, ids = live.final_evidence(run_id=79)
    boundary = merge_host.target("main", 1234)
    rule = dict(boundary.definition(), **complete["rule"])
    del rule["snapshot"]
    tree = git(trial.root, "rev-parse", "HEAD^{tree}")
    merged = git(
        trial.root,
        "-c",
        "user.name=Integration",
        "-c",
        "user.email=t@example.invalid",
        "commit-tree",
        tree,
        "-p",
        cert.base[4:],
        "-m",
        "Approved squash",
    )
    trial.api.pr.update(
        state="closed",
        merged=True,
        merge_commit_sha=merged,
        merged_by={"type": "Bot", "id": boundary.bot},
    )
    trial.api.branch["commit"]["sha"] = merged
    responses = {
        "/rulesets/1234": rule,
        "/rules/branches/main": [
            dict(
                type="update",
                ruleset_id=1234,
                ruleset_source_type="Repository",
                ruleset_source=primary.REPO,
            )
        ],
        "/git/commits/" + merged: dict(
            sha=merged, tree=dict(sha=tree), parents=[dict(sha=cert.base[4:])]
        ),
        "/git/ref/heads/main": {"object": {"sha": merged}},
    }

    def get(endpoint):
        path = endpoint.removeprefix("repos/" + primary.REPO)
        return responses[path] if path in responses else trial.api(endpoint)

    intent = dict(
        boundary=asdict(boundary),
        number=17,
        rules_version=_timestamp(rule["updated_at"]).timestamp(),
        head=cert.candidate[4:],
        base=cert.base[4:],
        source="change",
        tree=tree,
    )
    decision = managed._decision(cert, *live.journal(), 79, receipt, ids)
    live = replace(live, target=replace(live.target, get=get, clock=lambda: 800.0))
    controls = replace(
        controls,
        clock=lambda: 31.0,
        binding=replace(controls.binding, check=primary.CHECK, verifier=live.binding.verifier),
    )
    expiry = int(str(complete["binding"]["expires"]))
    monkeypatch.setattr(time, "time", lambda: expiry - 3.0)
    source = None
    if route == "result":
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

        body = managed._result_claims((intent, merged, decision), 3, 100)
        writer = Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret))
        signed = writer.sign(managed.RESULT_DOMAIN + primary.canonical(body)).hex()
        source = managed.ResultSource(
            public=public,
            current=lambda: {"claims": body, "signature": signed},
            generation=lambda: 3,
            clock=lambda: 110,
        )
        live = replace(detached, target=live.target)
    current = _enrollment(complete)
    channel = primary_readback(
        controls,
        live,
        boundary,
        pinned=rule,
        decision=lambda _: (intent, merged, decision),
        enrollment=lambda: current,
        result=source,
    )
    assert isinstance(channel.readback, SquashReader)
    phase = read_phase(channel)
    proof = phase.readback()
    assert proof.observation.expires_at == 34.0
    assert phase.readback() == proof
    current["automatic"] = False
    with pytest.raises(TrackerError, match="operator_enrollment_changed"):
        phase.readback()
    current["automatic"] = True
    decision["generation"] += 1
    with pytest.raises(ValueError, match=r"stale_integration|unavailable_merge_history"):
        phase.readback()
    decision["generation"] -= 1
    # The unmodified adapter compares times as instants. This project also pins the
    # exact rule projection, including the text of the administration timestamps.
    responses["/rulesets/1234"] = dict(rule, updated_at="2026-01-02T10:01:00.000Z")
    with pytest.raises(TrackerError, match="operator_rule_changed"):
        channel.readback()
    responses["/rulesets/1234"] = rule
    # Keep the mutable admin copy, live API and decision mutually consistent.
    # An unapproved ruleset update must still refuse both reuse and a new observation.
    rule["updated_at"] = "2026-01-02T10:02:00Z"
    intent["rules_version"] = _timestamp(rule["updated_at"]).timestamp()
    with pytest.raises(TrackerError, match="operator_rule_changed"):
        channel.readback()
    with pytest.raises(TrackerError, match="operator_rule_changed"):
        phase.readback()
    profile.rename(profile.with_suffix(".retired"))
    with pytest.raises(TrackerError, match="operator_profile_changed"):
        phase.readback()


@pytest.mark.parametrize("field", ["read_rule", "enrollment"])
@pytest.mark.parametrize("stage", ["before", "during", "absent"])
def test_admission_requires_independent_rule_and_enrollment(admission, complete, field, stage):
    verifier, api, _, _ = admission
    value = _rule(complete) if field == "read_rule" else _enrollment(complete)
    verifier = replace(verifier, **{field: lambda: value if stage != "absent" else None})

    def change(_):
        if field == "read_rule":
            value["updated_at"] = "2026-01-02T10:02:00Z"
        else:
            value["automatic"] = False

    if stage == "during":
        api.change = change
    else:
        change("")
    with pytest.raises(TrackerError):
        verifier.observe()
    assert bool(api.calls) is (stage == "during")


@pytest.mark.parametrize("field", ["updated_at", "source", "node_id", "bypass_actors"])
def test_admission_checks_the_actual_live_rule(admission, field):
    verifier, _, _, _ = admission
    original = verifier.target.get

    def get(path):
        actual = original(path)
        if path.endswith("/rulesets/1234"):
            actual[field] = [] if field == "bypass_actors" else "2026-01-02T10:02:00Z"
        return actual

    with pytest.raises(TrackerError):
        replace(verifier, target=replace(verifier.target, get=get)).observe()


@pytest.mark.parametrize("problem", ["wrong", "invalid", "raw-digest", "missing"])
def test_checked_attach_refuses_unapproved_writer_before_reading_any_packet(
    admission, complete, problem, tmp_path
):
    from ops.workhost_vps.verifier import primary_attach

    verifier, _, _, _ = admission
    public = {"wrong": "cd" * 32, "invalid": "xy", "missing": None}.get(problem, "ab" * 32)
    if problem == "raw-digest":
        complete["keys"]["writer"] = "sha256:" + hashlib.sha256(bytes.fromhex(public)).hexdigest()
        _, approval = _write(tmp_path, complete)
        verifier = replace(verifier, approval=approval)
    with pytest.raises(TrackerError, match="operator_writer_changed"):
        primary_attach(
            verifier, public=public, generation=1, current=lambda: pytest.fail("unexpected read")
        )


@pytest.mark.parametrize(
    ("field", "new_value"),
    [
        ("repo", "other/beadloom"),
        ("repository", 123),
        ("ruleset", 1235),
        ("branch", "release"),
        ("merger", 100),
        ("bot", 200),
        ("verifier", 300),
    ],
)
def test_all_merge_boundary_fields_are_bound_before_dispatch(
    admission, complete, field, new_value
):
    from ops.workhost_vps.verifier import primary_readback

    verifier, _, _, _ = admission
    boundary = replace(merge_host.target("main", 1234), **{field: new_value})
    current = _enrollment(complete)
    if field in current:
        current[field] = new_value
    with pytest.raises(TrackerError, match="operator_boundary_changed"):
        primary_readback(
            SimpleNamespace(binding=verifier.binding),
            verifier,
            boundary,
            decision=lambda _: pytest.fail("decision read"),
            enrollment=lambda: current,
            pinned=_rule(complete),
            result=managed.ResultSource(
                public="ab" * 32, current=lambda: {}, generation=lambda: 3
            ),
        )


@pytest.mark.parametrize("reason", ["key", "opaque", "pin", "missing", "enrollment"])
def test_secondary_reader_cannot_change_independent_operator_inputs(admission, complete, reason):
    from ops.workhost_vps.verifier import primary_readback

    verifier, _, _, _ = admission
    rule = _rule(complete)
    authorized = _enrollment(complete)
    source = managed.ResultSource(public="ab" * 32, current=lambda: {}, generation=lambda: 3)
    expected = "operator_writer_changed"
    if reason == "key":
        source = replace(source, public="cd" * 32)
    elif reason == "opaque":
        source = None
        verifier = replace(verifier, journal=lambda: pytest.fail("unexpected read"))
    elif reason == "enrollment":
        authorized["policy"] = _pin("unapproved replacement")
        expected = "operator_enrollment_changed"
    elif reason == "pin":
        rule["node_id"] = "new-node"
        expected = "operator_rule_changed"
    else:
        rule = None
        expected = "operator_rule_changed"
    with pytest.raises(TrackerError, match=expected):
        primary_readback(
            SimpleNamespace(binding=verifier.binding),
            verifier,
            merge_host.target("main", 1234),
            decision=lambda _: pytest.fail("decision read"),
            enrollment=lambda: authorized,
            pinned=rule,
            result=source,
        )


@pytest.mark.parametrize("field", ["read_rule", "enrollment"])
def test_revocation_precedes_checkpoint_attachment(admission, field):
    from ops.workhost_vps.verifier import primary_attach

    verifier, _, _, _ = admission
    verifier = replace(verifier, **{field: lambda: None})
    with pytest.raises(TrackerError, match=r"operator_(rule|enrollment)_changed"):
        primary_attach(
            verifier,
            public="ab" * 32,
            generation=3,
            current=lambda: pytest.fail("no checkpoint should be read"),
        )


@pytest.mark.parametrize("role", ["never", "pull_requests_only", "unknown"])
def test_admission_preserves_masked_observer_check(admission, role):
    verifier, _, _, _ = admission
    original = verifier.target.get

    def get(path):
        actual = original(path)
        if path.endswith("/rulesets/1234"):
            del actual["bypass_actors"]
            actual["current_user_can_bypass"] = role
        return actual

    current = replace(verifier, target=replace(verifier.target, get=get))
    if role == "never":
        assert len(current.observe().required) == 9
    else:
        with pytest.raises(TrackerError, match="operator_rule_changed"):
            current.observe()


def test_admission_refuses_an_opaque_journal_even_with_nine_valid_issuers(admission):
    verifier, api, _, _ = admission
    with pytest.raises(TrackerError, match="operator_writer_changed"):
        replace(verifier, journal=lambda: pytest.fail("unknown writer")).observe()
    assert not api.calls
