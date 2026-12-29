"""Tracker state alone must not grant downstream work."""

from __future__ import annotations

import pytest
from tests.support.transfer_authority import executor, prepared

from beadloom.application.work.tracker import TrackerError
from beadloom.application.work.transfer_model import Take


def test_closing_dev_in_the_tracker_does_not_release_test(tmp_path):
    project = prepared(tmp_path)
    ids = project.activate().tasks
    project.tracker._task(ids["dev"])["status"] = "closed"
    session = executor(project, ids["test"], name="tester", role="test")
    with pytest.raises(TrackerError):
        session.apply(session.inspect(), Take(project.rig.controls.binding.base), "direct")
    assert "claim" not in project.tracker.events
