"""Real process-tree checks. Run only with explicit operator-supplied local engine inputs."""

from __future__ import annotations

import os
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from threading import Event

import pytest
from tests.support.work_dispatch import host_services

from beadloom.application.work.launcher import DispatchError, IsolatedRun, Job
from beadloom.infrastructure.work_host.docker import Docker


@pytest.fixture
def engine() -> Docker:
    binary = os.environ.get("BEADLOOM_TEST_DOCKER")
    socket = os.environ.get("BEADLOOM_TEST_SOCKET")
    image = os.environ.get("BEADLOOM_TEST_IMAGE")
    if not (binary and socket and image):
        pytest.skip("Local Docker proof needs an explicit engine, socket and pinned image.")
    return Docker(executable=Path(binary), socket=Path(socket), image=image)


def test_real_worker_gets_committed_input_and_only_returns_a_proposal(
    tmp_path: Path, engine: Docker, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("BEADLOOM_FIXTURE_KEY", "synthetic-host-only")
    binding, host = host_services(tmp_path)
    script = """
set -eu
test "$(cat start.txt)" = base
test ! -e private.txt
test ! -e .git
test ! -e /var/run/docker.sock
test ! -e "$1/private.txt"
test -z "${BEADLOOM_FIXTURE_KEY:-}"
test "$(id -u)" != 0
printf proposed > result
"""
    job = Job(("/bin/sh", "-c", script, "worker", str(binding.root)), ("start.txt",), ("result",))
    answer = IsolatedRun(host, engine).execute(binding, job, timeout=40)
    assert answer.changes == ("result",)
    assert next(f.content for f in answer.files if f.name == "result") == b"proposed"
    assert (binding.root / "start.txt").read_bytes() == b"local edit"
    assert not (binding.root / "result").exists()


def test_real_review_mount_is_read_only(tmp_path: Path, engine: Docker) -> None:
    binding, host = host_services(tmp_path)
    script = "test -r start.txt || exit 4; if (echo wrong > start.txt); then exit 5; fi; exit 0"
    job = Job(("/bin/sh", "-c", script), ("start.txt",), ())
    result = IsolatedRun(host, engine).execute(replace(binding, role="review"), job, timeout=40)
    assert not result.changes


def test_cancelling_a_real_worker_stops_its_descendants(tmp_path: Path, engine: Docker) -> None:
    binding, host = host_services(tmp_path)
    cancel = Event()
    script = """
set -eu
/bin/sh -c 'trap "" HUP TERM; while :; do echo child >> beat; sleep 0.05; done' &
wait
"""
    job = Job(("/bin/sh", "-c", script), ("start.txt",), ("beat",))
    run = IsolatedRun(host, engine)
    beat = binding.workspace / "beat"
    with ThreadPoolExecutor(max_workers=1) as workers:
        future = workers.submit(run.execute, binding, job, timeout=40, cancel=cancel)
        try:
            deadline = time.monotonic() + 25
            while not future.done() and time.monotonic() < deadline:
                if beat.is_file() and beat.stat().st_size > 12:
                    break
                time.sleep(0.05)
            if future.done():
                future.result()
                pytest.fail("The worker exited before revocation.")
            assert beat.is_file() and beat.stat().st_size > 12
        finally:
            cancel.set()
        with pytest.raises(DispatchError, match="cancelled"):
            future.result(timeout=20)
    size = beat.stat().st_size
    time.sleep(0.4)
    assert beat.stat().st_size == size
    assert not (binding.root / "beat").exists()
