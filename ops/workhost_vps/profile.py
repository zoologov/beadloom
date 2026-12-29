"""An offline operator plan for the primary repository. No runtime grants."""
# beadloom:component=work-host

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from ops.github_app_vps import managed, merge_host, primary
from ops.github_app_vps.integration import Boundary

from beadloom.application.work.protection import (
    CONTROLS,
    REQUIRED_DENIALS,
    REQUIRED_GUARDS,
    REQUIRED_HOOKS,
)
from beadloom.application.work.verifier import CheckPolicy
from beadloom.infrastructure.work_host.channel import MAX_BODY

if TYPE_CHECKING:
    from collections.abc import Mapping

Profile = dict[str, dict[str, object]]
_CHECKS = {name: f"github-app:{app}" for name, app in primary.REQUIRED.items()}
_VAULT = "/var/lib/beadloom-workhost"
_ROOT = _VAULT + "/candidate"
_JOURNAL = _VAULT + "/authority"


def template() -> Profile:
    """Null slots must come from the operator's independently reviewed inventory."""
    return {
        "site": {
            "platform": "dedicated-linux-vps",
            "host": None,
            "operator": None,
            "provider": None,
            "region": None,
            "verifier_host": None,
            "verifier_operator": None,
            "recovery_host": None,
            "retention_days": None,
        },
        "binding": {
            "format": "beadloom-workhost-v1",
            "activation": "blocked",
            "project": None,
            "epoch": None,
            "writer": None,
            "policy": None,
            "conversion": None,
            "operator_release": None,
            "enrollment": None,
            "issued": None,
            "expires": None,
        },
        "state": {
            "storage": "local-posix",
            "writers": 1,
            "vault": _VAULT,
            "switch_state": _VAULT + "/state.json",
            "switch_lock": _VAULT + "/writer.lock",
            "checkout": _ROOT,
            "tracker": _ROOT + "/.beads/embeddeddolt",
            "tracker_uuid": None,
            "embedded_identity": None,
            "journal": _JOURNAL,
            "lock": _JOURNAL + "/writer.lock",
            "private_keys": ["writer"],
            "account": "beadloom-writer",
        },
        "entry": {
            "account": "beadloom-entry",
            "transport": "authenticated-fixed-command",
            "channel": "AF_UNIX/SOCK_STREAM/socketpair",
            "descriptor": "BEADLOOM_WORK_FD",
            "max_body": MAX_BODY,
            "shell": False,
            "allow_forwarding": False,
            "launcher": None,
            "identities": None,
            "bind_each_request": ["principal", "workspace", "role", "generation"],
        },
        "worker": {
            "engine": "/usr/bin/docker",
            "socket": "/run/docker.sock",
            "image": None,
            "network": False,
            "root": "/var/lib/beadloom-workers",
            "mounts": ["private-workspace:/work"],
            "quota_mib": None,
            "job_policy": None,
            "non_root": True,
            "credentials": [],
            "deny": sorted(REQUIRED_DENIALS),
            "revoke_before_seal": True,
        },
        "keys": dict.fromkeys(
            ("writer", "identity", "witness", "app_signer", "verifier", "publisher", "merger")
        ),
        "evidence": {
            "controls": list(CONTROLS),
            "guards": sorted(REQUIRED_GUARDS),
            "hooks": sorted(REQUIRED_HOOKS),
            "live_generation": True,
            "independent_commitments": True,
            "readback_seconds": 30,
            "result_seconds": managed.RESULT_LIFETIME,
        },
        "target": {
            "repo": primary.REPO,
            "repository": primary.RID,
            "owner": primary.OWNER,
            "branch": "main",
            "workflow": primary.WORKFLOW,
            "workflow_path": primary.FILE,
            "verifier": primary.APP,
            "verification_installation": primary.INSTALLATION,
            "merger": merge_host.APP,
            "merge_installation": merge_host.INSTALLATION,
            "bot": merge_host.BOT,
        },
        "checks": dict(_CHECKS),
        # Pin the current reviewed blob bytes. Never inherit owner's pre-switch values.
        "definitions": dict.fromkeys(primary.DEFINITIONS),
        "rule": {
            "source": primary.REPO,
            "source_type": "Repository",
            "id": None,
            "node_id": None,
            "created_at": None,
            "updated_at": None,
            "snapshot": None,
        },
    }


def _digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(primary.canonical(value)).hexdigest()


def _hex(value: str) -> bool:
    return bool(re.fullmatch("[a-f0-9]{64}", value)) and value != "0" * 64


def _pin(value: object) -> bool:
    return isinstance(value, str) and value.startswith("sha256:") and _hex(value[7:])


_CI = (primary.FILE, ".github/actions/beadloom-gate/action.yml")
_POLICY = (".beadloom/config.yml", ".beadloom/flow.yml")


@dataclass(frozen=True, kw_only=True)
class _ProjectChecks(CheckPolicy):
    # The inherited receipt hashes asdict(policy), including these operator-only pins.
    policy_files: tuple[tuple[str, str], ...]


def _checks(definitions: Mapping[str, object]) -> _ProjectChecks:
    """Build the complete policy in a fixed order independent of the JSON key order."""
    if definitions.keys() != set((*_CI, *_POLICY)) or not all(
        _pin(v) for v in definitions.values()
    ):
        raise ValueError("definitions")
    policy = _ProjectChecks(
        check=primary.CHECK,
        app_id=primary.APP,
        actions=primary.ACTIONS,
        workflow_id=primary.WORKFLOW,
        workflow_path=primary.FILE,
        definitions=tuple((name, str(definitions[name])) for name in _CI),
        policy_files=tuple((name, str(definitions[name])) for name in _POLICY),
    )
    if policy.required() != _CHECKS or len(_CHECKS) != 9:
        raise ValueError("checks")
    return policy


def _timestamp(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z", value
    ):
        raise ValueError("rule_timestamp")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def _valid(group: str, name: str, value: object) -> bool:
    if group in {"keys", "definitions"}:
        return _pin(value)
    if name in {"issued", "expires", "id", "retention_days", "quota_mib"}:
        return type(value) is int and 0 < value < 2**63
    if not isinstance(value, str):
        return False
    if group == "site" or name in {"project", "writer", "node_id"}:
        return bool(re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}", value))
    if name == "tracker_uuid":
        return str(UUID(value)) == value and UUID(value).int != 0
    if name in {"conversion", "epoch", "embedded_identity"}:
        return _hex(value)
    if name in {"created_at", "updated_at"}:
        _timestamp(value)
        return True
    return _pin(value)


def _distinct(values: list[object]) -> None:
    present = [v.casefold() for v in values if isinstance(v, str)]
    if len(set(present)) != len(present):
        raise ValueError("authority_overlap")


def _verify_pins(data: Profile) -> None:
    """Compare two independent commitments without emitting an enrolment or rule."""
    rule, binding = data["rule"], data["binding"]
    identifier = rule["id"]
    if type(identifier) is not int:
        return
    boundary = Boundary(
        primary.REPO, primary.RID, "main", identifier, merge_host.APP, merge_host.BOT, primary.APP
    )
    snapshot = {k: v for k, v in rule.items() if k != "snapshot"}
    if (
        None not in rule.values()
        and _digest({**boundary.definition(), **snapshot}) != rule["snapshot"]
    ):
        raise ValueError("rule_pin")
    enrollment = {
        "mode": "managed",
        "automatic": True,
        "project": binding["project"],
        "epoch": binding["epoch"],
        "policy": binding["policy"],
        "writer": binding["writer"],
        "branch": boundary.branch,
        "repository": boundary.repository,
        "verifier": boundary.verifier,
        "merger": boundary.merger,
        "ruleset": boundary.ruleset,
        "checks": _CHECKS,
    }
    if (
        binding["enrollment"]
        and None not in enrollment.values()
        and (_digest(enrollment) != binding["enrollment"])
    ):
        raise ValueError("enrollment_pin")


def validate(data: Profile, now: float) -> tuple[str, list[str]]:
    """Only operator slots vary. Reject extensions, type coercion and partial overrides."""
    expected = template()
    if not isinstance(data, dict) or data.keys() != expected.keys():
        raise ValueError("sections")
    missing: list[str] = []
    for group, fields in expected.items():
        section = data[group]
        if not isinstance(section, dict) or section.keys() != fields.keys():
            raise ValueError("fields")
        for key, fixed in fields.items():
            value = section[key]
            if fixed is not None:
                if primary.canonical(value) != primary.canonical(fixed):
                    raise ValueError("fixed")
            elif value is None:
                missing.append(f"{group}.{key}")
            elif not _valid(group, key, value):
                raise ValueError("value")
    site, binding, rule = data["site"], data["binding"], data["rule"]
    _distinct([site["host"], site["verifier_host"], site["recovery_host"]])
    _distinct([site["operator"], site["verifier_operator"]])
    _distinct(list(data["keys"].values()))
    if (
        rule["created_at"]
        and rule["updated_at"]
        and _timestamp(rule["created_at"]) > _timestamp(rule["updated_at"])
    ):
        raise ValueError("rule_revision")
    issued, expires = binding["issued"], binding["expires"]
    if isinstance(issued, int) and isinstance(expires, int) and issued >= expires:
        raise ValueError("window")
    _verify_pins(data)
    if missing:
        return "incomplete", missing
    _checks(data["definitions"])
    if not (isinstance(issued, int) and isinstance(expires, int) and issued <= now < expires):
        return "outside_window", []
    return "offline_profile_valid", []
