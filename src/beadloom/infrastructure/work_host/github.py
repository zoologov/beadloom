"""Narrow GET transport for an operator's configured GitHub host."""
# beadloom:domain=infrastructure
# beadloom:component=work-host

from __future__ import annotations

import json
import os
import re
import subprocess
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class GitHubApi:
    """Use an absolute, operator-selected gh binary, outside any checkout."""

    executable: Path

    def __call__(self, endpoint: str) -> dict[str, object]:
        if (
            not self.executable.is_absolute()
            or not re.fullmatch(
                r"repos/[\w.-]+/[\w.-]+(?:"
                r"/branches/[\w.%-]+(?:/protection)?"
                r"|/pulls/[1-9][0-9]*"
                r"|/commits/[0-9a-f]{40}/check-runs\?filter=latest&per_page=100"
                r"|/actions/runs/[1-9][0-9]*(?:/attempts/[1-9][0-9]*/jobs\?per_page=100)?"
                r")?",
                endpoint,
                re.ASCII,
            )
            or ".." in endpoint
        ):
            raise ValueError("invalid_endpoint")
        env = {
            key: os.environ[key]
            for key in ("HOME", "GH_CONFIG_DIR", "GH_TOKEN", "GITHUB_TOKEN")
            if key in os.environ
        }
        env.update(GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1", PATH=os.defpath)
        try:
            result = subprocess.run(  # noqa: S603 - fixed read operation, no shell
                [
                    str(self.executable),
                    "api",
                    "--hostname",
                    "github.com",
                    "--method",
                    "GET",
                    "--header",
                    "Accept: application/vnd.github+json",
                    endpoint,
                ],
                cwd=self.executable.anchor,
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                check=True,
                timeout=10,
            )
            data = json.loads(result.stdout)
        except (OSError, subprocess.SubprocessError, ValueError) as exc:
            raise OSError("github_read_unavailable") from exc
        if not isinstance(data, dict):
            raise ValueError("github_response_invalid")
        return data
