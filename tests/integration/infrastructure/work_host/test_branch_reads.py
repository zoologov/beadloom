"""Protection discovery cannot submit changes or expose the operator's credentials."""

from __future__ import annotations

import subprocess
from pathlib import Path
from unittest.mock import patch

import pytest

from beadloom.infrastructure.work_host.github import GitHubApi


def test_transport_uses_only_the_selected_host_and_get(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GH_HOST", "example.invalid")
    monkeypatch.setenv("WORKER_INPUT", "untrusted")
    tool = Path("/operator/tools/gh").resolve()
    api = GitHubApi(tool)
    endpoint = "repos/team/project/branches/release%2Fv2/protection"
    with patch("beadloom.infrastructure.work_host.github.subprocess.run") as run:
        run.return_value.stdout = b'{"enforce_admins":{"enabled":true}}'
        assert api(endpoint) == {"enforce_admins": {"enabled": True}}
        argv = run.call_args.args[0]
        assert argv[:6] == [str(tool), "api", "--hostname", "github.com", "--method", "GET"]
        assert argv[-1] == endpoint
        kwargs = run.call_args.kwargs
        assert kwargs["cwd"] == tool.anchor
        assert not {"GH_HOST", "WORKER_INPUT"}.intersection(kwargs["env"])
        assert kwargs["stdin"] is subprocess.DEVNULL
        assert kwargs["timeout"] > 0


@pytest.mark.parametrize(
    "endpoint",
    [
        "repos/team/project/../other",
        "repos/team/project?verbose",
        "users/me",
        "--method",
        "https://example.invalid",
    ],
)
def test_non_branch_resources_are_unavailable(endpoint: str) -> None:
    with patch("beadloom.infrastructure.work_host.github.subprocess.run") as run:
        with pytest.raises(ValueError, match="invalid_endpoint"):
            GitHubApi(Path("/tools/gh").resolve())(endpoint)
        run.assert_not_called()


@pytest.mark.parametrize("body", [b"bad reply", b"[]", None])
def test_ambiguous_or_failed_provider_returns_no_evidence(body: bytes | None) -> None:
    with patch("beadloom.infrastructure.work_host.github.subprocess.run") as run:
        if body is None:
            run.side_effect = subprocess.TimeoutExpired(["gh"], 1, stderr=b"internal details")
        else:
            run.return_value.stdout = body
        with pytest.raises((ValueError, OSError)) as error:
            GitHubApi(Path("/tools/gh").resolve())("repos/team/project")
        assert "internal details" not in str(error.value)


@pytest.mark.parametrize(
    "suffix",
    [
        "pulls/17",
        "actions/runs/79",
        "actions/runs/79/attempts/1/jobs?per_page=100",
        "commits/" + "a" * 40 + "/check-runs?filter=latest&per_page=100",
    ],
)
def test_independent_verification_transport_has_only_fixed_gets(suffix):
    endpoint = "repos/team/project/" + suffix
    with patch("beadloom.infrastructure.work_host.github.subprocess.run") as run:
        run.return_value.stdout = b"{}"
        assert GitHubApi(Path("/operator/gh").resolve())(endpoint) == {}
        argv = run.call_args.args[0]
        assert argv[4:6] == ["--method", "GET"] and argv[-1] == endpoint
