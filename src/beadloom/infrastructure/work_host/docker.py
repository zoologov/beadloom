"""Local, pinned Docker transport for the workflow host. No repository configuration."""
# beadloom:domain=infrastructure
# beadloom:component=work-host

from __future__ import annotations

import json
import os
import re
import secrets
import subprocess
import tempfile
from dataclasses import dataclass
from typing import TYPE_CHECKING

from beadloom.infrastructure.work_host.boundary import Boundary

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


class ContainerError(RuntimeError):
    """No engine output, server configuration or credentials belong in client errors."""


def _mapping(value: object) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ContainerError("incomplete_container_inspection")
    return dict(value)


def _safe_image(config: Mapping[str, object]) -> bool:
    environment = config.get("Env")
    return (
        config.get("Volumes") in (None, {})
        and isinstance(environment, list)
        and all(
            isinstance(pair, str) and pair.partition("=")[0] in {"PATH", "HOME", "LANG", "LC_ALL"}
            for pair in environment
        )
    )


def verify_container(
    data: Mapping[str, object],
    identity: str,
    image: str,
    workspace: Path,
    user: str,
    *,
    writable: bool,
    running: bool = True,
) -> None:
    """Check actual mounts, identity and restrictions before starting any submitted command."""
    config = _mapping(data.get("Config"))
    host = _mapping(data.get("HostConfig"))
    state = _mapping(data.get("State"))
    mounts = data.get("Mounts")
    if not isinstance(mounts, list) or len(mounts) != 1:
        raise ContainerError("unexpected_mounts")
    work = _mapping(mounts[0])
    if not (
        data.get("Id") == identity
        and data.get("Image") == image
        and state.get("Running") is running
        and state.get("Paused") is False
        and state.get("Restarting") is False
        and config.get("User") == user
        and re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", user)
        and config.get("WorkingDir") == "/work"
        and config.get("Entrypoint") == ["/bin/sh"]
        and config.get("Cmd") == ["-c", "exec sleep 86400"]
        and _safe_image(config)
        and host.get("ReadonlyRootfs") is True
        and host.get("Privileged") is False
        and host.get("NetworkMode") == "none"
        and host.get("IpcMode") == "none"
        and host.get("PidMode") in ("", "private")
        and host.get("CapDrop") == ["ALL"]
        and host.get("CapAdd") in (None, [])
        and host.get("SecurityOpt") in (["no-new-privileges"], ["no-new-privileges=true"])
        and host.get("Devices") in (None, [])
        and host.get("DeviceRequests") in (None, [])
        and host.get("Binds") in (None, [])
        and host.get("VolumesFrom") in (None, [])
        and host.get("PidsLimit") == 128
        and _mapping(host.get("RestartPolicy")).get("Name") in ("", "no")
        and work.get("Type") == "bind"
        and work.get("Destination") == "/work"
        and work.get("Source") == str(workspace)
        and work.get("RW") is writable
    ):
        raise ContainerError("unexpected_container_configuration")


@dataclass(frozen=True, kw_only=True)
class Docker:
    """Operator input. The endpoint is a local Unix socket and the image is already present."""

    executable: Path
    socket: Path
    image: str

    def __post_init__(self) -> None:
        if not (
            self.executable.is_absolute()
            and self.executable.is_file()
            and self.socket.is_absolute()
            and self.socket.is_socket()
            and re.fullmatch(r"sha256:[0-9a-f]{64}", self.image)
        ):
            raise ContainerError("unavailable_local_engine")

    def _args(self, config: str, *args: str) -> list[str]:
        return [
            str(self.executable),
            "--config",
            config,
            "--host",
            f"unix://{self.socket}",
            *args,
        ]

    def command(self, *args: str) -> str:
        """Do not inherit the user's Docker context, proxy settings or shell environment."""
        try:
            with tempfile.TemporaryDirectory(prefix="beadloom-engine-") as config:
                result = subprocess.run(  # noqa: S603 - operator-supplied absolute Docker CLI
                    self._args(config, *args),
                    cwd=config,
                    env={"PATH": os.defpath, "HOME": config},
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    timeout=15,
                    check=True,
                )
            return result.stdout.decode("utf-8").strip()
        except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
            raise ContainerError("engine_request_failed") from exc

    def inspect(self, kind: str, identity: str) -> dict[str, object]:
        try:
            response = json.loads(self.command(kind, "inspect", identity))
        except ValueError as exc:
            raise ContainerError("unreadable_engine_response") from exc
        if not isinstance(response, list) or len(response) != 1:
            raise ContainerError("ambiguous_engine_response")
        return _mapping(response[0])

    def prepare(self, workspace: Path, *, writable: bool) -> Container:
        return Container(self, workspace, writable=writable)


class Container:
    """Own exactly one container, including its entire PID namespace."""

    def __init__(self, engine: Docker, workspace: Path, *, writable: bool) -> None:
        self.engine = engine
        self.workspace = workspace
        self.writable = writable
        self.user = f"{os.geteuid()}:{os.getegid()}" if hasattr(os, "geteuid") else ""
        self.label = "io.beadloom.run=" + secrets.token_hex(24)
        self.identity = ""
        self._attempted = False
        self._retired = False
        self._started_at = ""
        self._measured: Boundary | None = None
        self._client: subprocess.Popen[bytes] | None = None
        self._config: tempfile.TemporaryDirectory[str] | None = None

    def prepare(self) -> None:
        if self._attempted or self.workspace.resolve(strict=True) != self.workspace:
            raise ContainerError("invalid_workspace")
        if not re.fullmatch(r"[1-9][0-9]*:[1-9][0-9]*", self.user):
            raise ContainerError("nonroot_user_required")
        if any(c in str(self.workspace) for c in (",", '"', "\n", "\r")):
            raise ContainerError("invalid_workspace")
        image = self.engine.inspect("image", self.engine.image)
        if image.get("Id") != self.engine.image or not _safe_image(_mapping(image.get("Config"))):
            raise ContainerError("unsupported_image")
        mount = f"type=bind,src={self.workspace},dst=/work,bind-recursive=disabled"
        if not self.writable:
            mount += ",readonly"
        self._attempted = True
        identity = self.engine.command(
            "container",
            "create",
            "--pull=never",
            "--label",
            self.label,
            "--network=none",
            "--ipc=none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--pids-limit=128",
            "--memory=256m",
            "--cpus=1",
            "--no-healthcheck",
            "--restart=no",
            "--log-driver=none",
            "--tmpfs",
            "/tmp:rw,nosuid,nodev,noexec,size=32m,mode=1777",  # noqa: S108
            "--mount",
            mount,
            "--user",
            self.user,
            "--workdir",
            "/work",
            "--env",
            "HOME=/tmp",
            "--entrypoint",
            "/bin/sh",
            self.engine.image,
            "-c",
            "exec sleep 86400",
        )
        if not re.fullmatch(r"[0-9a-f]{64}", identity):
            raise ContainerError("unidentified_container")
        self.identity = identity
        self._inspect(running=False)
        self.engine.command("container", "start", identity)
        self._inspect(running=True)
        # Exercise the engine's authority to stop this exact namespace before
        # placing any project file in it. A kill request alone proves nothing.
        self.engine.command("container", "kill", "--signal=KILL", identity)
        self.engine.command("container", "wait", identity)
        stopped = self._inspect(running=False)
        state = _mapping(stopped["State"])
        if state.get("Pid") != 0 or state.get("Status") != "exited":
            raise ContainerError("revocation_unverified")
        self.engine.command("container", "start", identity)
        live = self._inspect(running=True)
        started = _mapping(live["State"]).get("StartedAt")
        if not isinstance(started, str) or not started:
            raise ContainerError("container_generation_missing")
        self._started_at = started
        denied = self._canaries()
        self._measured = Boundary(
            identity, self.workspace, self.writable, denied, frozenset(), revocable=True
        )

    def verify(self) -> Boundary:
        if self._measured is None or self.identity != self._measured.identity:
            raise ContainerError("container_unavailable")
        live = self._inspect(running=True)
        if _mapping(live["State"]).get("StartedAt") != self._started_at:
            raise ContainerError("container_restarted")
        return self._measured

    def _inspect(self, *, running: bool) -> dict[str, object]:
        data = self.engine.inspect("container", self.identity)
        verify_container(
            data,
            self.identity,
            self.engine.image,
            self.workspace,
            self.user,
            writable=self.writable,
            running=running,
        )

        return data

    def _canaries(self) -> frozenset[str]:
        # Only the trusted image runs during preflight. A failed launch, an
        # unwritable scratch or a missing response is never a passing denial.
        script = """
set -eu
[ "$(id -u)" != 0 ] && [ ! -e /var/run/docker.sock ] || exit 21
[ ! -e "$1" ] || exit 22
testfile=$(mktemp /tmp/worker.XXXXXX)
printf "ok" > "$testfile"
[ "$(cat "$testfile")" = ok ] || exit 23
if (printf bad > /beadloom-denied) 2>/dev/null; then exit 24; fi
if [ "$2" = rw ]; then
  marker=$(mktemp /work/.probe.XXXXXX)
  printf "ok" > "$marker" && rm "$marker"
else
  if (printf bad > /work/.probe) 2>/dev/null; then exit 25; fi
fi
printf '%s' "$3"
"""
        mode = "rw" if self.writable else "ro"
        confirmed: set[str] = set()
        for role in ("worker", "child", "candidate"):
            command = ["/bin/sh", "-c", script, "probe", str(self.workspace), mode, role]
            if role == "child":
                command = [
                    "/bin/sh",
                    "-c",
                    '"/bin/sh" "$@"; rc=$?; exit "$rc"',
                    "parent",
                    *command[1:],
                ]
            result = self.engine.command("exec", self.identity, *command)
            if result != role:
                raise ContainerError("confinement_unverified")
            confirmed.add(result)
        return frozenset(confirmed)

    def launch(self, argv: tuple[str, ...]) -> None:
        """Start one payload, with closed input and no inherited host streams."""
        if self._client is not None or not argv or not self.identity or not self._measured:
            raise ContainerError("invalid_launch")
        self._config = tempfile.TemporaryDirectory(prefix="beadloom-client-")
        directory = self._config.name
        self._client = subprocess.Popen(  # noqa: S603 - payload is argv inside the pinned container
            self.engine._args(directory, "exec", self.identity, *argv),
            cwd=directory,
            env={"PATH": os.defpath, "HOME": directory},
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    def wait(self, seconds: float) -> int | None:
        if self._client is None:
            raise ContainerError("worker_not_started")
        try:
            return self._client.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            return None

    def _owned(self) -> list[str]:
        ids = self.engine.command(
            "container",
            "ls",
            "--all",
            "--no-trunc",
            "--quiet",
            "--filter",
            f"label={self.label}",
        ).splitlines()
        if len(ids) > 1 or any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in ids):
            raise ContainerError("ambiguous_container")
        return ids

    def retire(self) -> bool:
        """Never target another container, even on a lost create response."""
        if self._retired or not self._attempted:
            return True
        try:
            ids = self._owned()
            if not ids and not self.identity:
                # A timed-out create can complete late. No ID and no matching
                # label at this instant cannot establish successful revocation.
                return False
            if ids and self.identity and ids != [self.identity]:
                return False
            if ids:
                self.engine.command("container", "rm", "--force", ids[0])
            if self._owned():
                return False
            if self.identity and self.engine.command(
                "container",
                "ls",
                "--all",
                "--quiet",
                "--no-trunc",
                "--filter",
                f"id={self.identity}",
            ):
                return False
            if self._client is not None:
                self._client.wait(timeout=5)
            self.identity = ""
            self._retired = True
            return True
        except (ContainerError, subprocess.TimeoutExpired):
            return False
        finally:
            if self._config is not None:
                self._config.cleanup()
