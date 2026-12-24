"""One configured repository and pinned issuer. No network or project credentials."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from typing import TYPE_CHECKING

import pytest
from tests.support.flow_controls import control_rig

from beadloom.application.work.target import GitHubTarget

if TYPE_CHECKING:
    from pathlib import Path


def _protection() -> dict[str, object]:
    return {
        "enforce_admins": {"enabled": True},
        "allow_force_pushes": {"enabled": False},
        "allow_deletions": {"enabled": False},
        "required_pull_request_reviews": {},
        "required_status_checks": {
            "strict": True,
            "contexts": ["workflow", "lint"],
            "checks": [
                {"context": "workflow", "app_id": 765},
                {"context": "lint", "app_id": None},
            ],
        },
    }


class HostApi:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.repo = {"id": 11, "full_name": "team/shop"}
        self.branch = {"name": "release/v2", "protected": True, "commit": {"sha": "a" * 40}}
        self.protection = _protection()

    def __call__(self, endpoint: str) -> dict[str, object]:
        self.calls.append(endpoint)
        if endpoint == "repos/team/shop":
            return deepcopy(self.repo)
        if endpoint == "repos/team/shop/branches/release%2Fv2":
            return deepcopy(self.branch)
        assert endpoint == "repos/team/shop/branches/release%2Fv2/protection"
        return deepcopy(self.protection)


def _target(api: HostApi) -> GitHubTarget:
    return GitHubTarget(project="shop", repo="team/shop", repository_id=11, get=api)


def _binding(tmp_path: Path):
    return replace(
        control_rig(tmp_path).binding,
        target="refs/heads/release/v2",
        verifier="github-app:765",
    )


def test_a_live_observation_brackets_rules_with_head_and_identity(tmp_path: Path) -> None:
    binding = _binding(tmp_path)
    api = HostApi()
    observed = _target(api).observe(binding)
    assert observed.target == binding.target and observed.head == binding.base
    assert observed.required == (("workflow", "github-app:765"), ("lint", ""))
    assert not observed.bypass
    assert observed.observation.subject == binding
    assert observed.observation.reference.startswith("github:11:")
    assert len(api.calls) == 5 and api.calls == api.calls[::-1]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("enforce_admins", {"enabled": False}),
        ("allow_force_pushes", {"enabled": True}),
        ("allow_deletions", {"enabled": True}),
        ("required_pull_request_reviews", None),
        ("required_pull_request_reviews", {"bypass_pull_request_allowances": {"teams": ["ops"]}}),
        ("required_status_checks", {"strict": True, "contexts": ["workflow"]}),
        (
            "required_status_checks",
            {"strict": False, "checks": [{"context": "workflow", "app_id": 765}]},
        ),
    ],
)
def test_weakened_or_incomplete_rules_never_supply_proof(
    tmp_path: Path, field: str, value: object
) -> None:
    api = HostApi()
    api.protection[field] = value
    with pytest.raises(ValueError):
        _target(api).observe(_binding(tmp_path))


@pytest.mark.parametrize("issuer", [None, 0, -1, 123, True, "765"])
def test_a_check_name_alone_is_not_an_independent_verifier(tmp_path: Path, issuer: object) -> None:
    api = HostApi()
    api.protection["required_status_checks"] = {
        "strict": True,
        "checks": [{"context": "workflow", "app_id": issuer}],
    }
    with pytest.raises(ValueError, match="issuer"):
        _target(api).observe(_binding(tmp_path))


@pytest.mark.parametrize(
    "change", ["new_head", "transferred", "unprotected", "aliased", "duplicate"]
)
def test_ambiguous_or_changing_target_is_unusable(tmp_path: Path, change: str) -> None:
    class Moving(HostApi):
        def __call__(self, endpoint: str) -> dict[str, object]:
            if change == "new_head" and len(self.calls) == 3:
                self.branch["commit"] = {"sha": "b" * 40}
            if change == "transferred" and len(self.calls) == 4:
                self.repo["id"] = 12
            return super().__call__(endpoint)

    api = Moving()
    if change == "unprotected":
        api.branch["protected"] = False
    if change == "aliased":
        api.branch["name"] = "other"
    if change == "duplicate":
        api.protection["required_status_checks"] = {
            "strict": True,
            "checks": [{"context": "workflow", "app_id": 765}] * 2,
        }
    with pytest.raises(ValueError):
        _target(api).observe(_binding(tmp_path))


def test_another_project_cannot_select_the_configured_repository(tmp_path: Path) -> None:
    api = HostApi()
    with pytest.raises(ValueError):
        _target(api).observe(replace(_binding(tmp_path), project="another"))
    assert api.calls == []


def test_all_protected_checks_survive_the_read_into_completion(tmp_path: Path) -> None:
    api = HostApi()
    api.protection["required_status_checks"] = {
        "strict": True,
        "contexts": ["workflow", "suite", "legacy"],
        "checks": [{"context": "workflow", "app_id": 765}, {"context": "suite", "app_id": 100}],
    }
    observed = _target(api).observe(_binding(tmp_path))
    assert dict(observed.required) == {
        "workflow": "github-app:765",
        "suite": "github-app:100",
        "legacy": "",
    }


def test_an_ambiguous_additional_issuer_cannot_disappear_from_the_required_set(
    tmp_path: Path,
) -> None:
    api = HostApi()
    api.protection["required_status_checks"] = {
        "strict": True,
        "checks": [
            {"context": "workflow", "app_id": 765},
            {"context": "suite", "app_id": 100},
            {"context": "suite", "app_id": 200},
        ],
    }
    with pytest.raises(ValueError):
        _target(api).observe(_binding(tmp_path))
