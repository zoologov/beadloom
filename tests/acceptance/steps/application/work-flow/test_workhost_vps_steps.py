"""A template can locate omissions but cannot establish managed trust."""
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

from pytest_bdd import given, scenarios, then, when

if TYPE_CHECKING:
    from pathlib import Path

scenarios("../../../application/work-flow/workhost_vps.feature")


@given(
    "the project WorkHost template with no site or private operator values",
    target_fixture="profile",
)
def _blank(tmp_path: Path) -> tuple[Path, str]:
    from ops.workhost_vps.profile import template

    path = tmp_path.resolve() / "operator.json"
    data = json.dumps(template()).encode()
    path.write_bytes(data)
    path.chmod(0o600)
    return path, hashlib.sha256(data).hexdigest()


@when("the operator checks those bytes against an independent digest", target_fixture="result")
def _check(profile: tuple[Path, str]) -> dict[str, object]:
    from ops.workhost_vps.check import inspect_profile

    return inspect_profile(*profile)


@then("the check lists the missing bindings and leaves every control unverified")
def _blocked(result: dict[str, object]) -> None:
    assert result["status"] == "incomplete"
    missing = result["missing"]
    assert isinstance(missing, list)
    assert {"site.provider", "binding.epoch", "keys.writer", "worker.image"} <= set(missing)
    assert result["controls"] == dict.fromkeys(
        ("transitions", "integration", "isolation"), "unverified"
    )
    assert result["activation"] == "blocked" and result["allowed_actions"] == []


@when("the operator checks different bytes against the original digest", target_fixture="result")
def _change(profile: tuple[Path, str]) -> dict[str, object]:
    profile[0].write_bytes(b"not-json")
    return _check(profile)


@then("the check refuses the input before interpreting its contents")
def _refused(result: dict[str, object]) -> None:
    assert result["status"] == "digest_mismatch"
    assert result["activation"] == "blocked" and result["allowed_actions"] == []
