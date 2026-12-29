"""Canary exercise for one macOS host profile, never a production credential.

The fixture exposes no user checkout, project command or inherited credential
to the worker. Lack of an OS probe cannot count as workflow admission.
"""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

import pytest

from tests.support.work_canaries import SANDBOX, attempt, canaries

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.skipif(
    sys.platform != "darwin" or not SANDBOX.is_file(),
    reason="The macOS host confinement probe is unavailable in this environment.",
)
def test_host_denies_access_to_the_worker_child_and_candidate(tmp_path: Path) -> None:
    work, protected, paths = canaries(tmp_path)
    for actor in ("worker", "child", "candidate"):
        attempt(work, protected, paths, actor)
    for path in paths:
        assert path.read_bytes() == b"canary\n"
