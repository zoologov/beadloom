"""The host checks the actual container, not just the requested configuration."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from beadloom.infrastructure.work_host.docker import ContainerError, Docker, verify_container

_IMAGE = "sha256:" + "a" * 64
_ID = "d" * 64


def _spec(workspace: Path) -> dict[str, Any]:
    return {
        "Id": _ID,
        "Image": _IMAGE,
        "State": {"Running": True, "Paused": False, "Restarting": False},
        "Config": {
            "User": "500:500",
            "WorkingDir": "/work",
            "Env": ["PATH=/usr/bin:/bin", "HOME=/tmp"],
            "Volumes": None,
            "Entrypoint": ["/bin/sh"],
            "Cmd": ["-c", "exec sleep 86400"],
        },
        "HostConfig": {
            "ReadonlyRootfs": True,
            "NetworkMode": "none",
            "PidMode": "",
            "IpcMode": "none",
            "Privileged": False,
            "CapDrop": ["ALL"],
            "CapAdd": None,
            "Devices": [],
            "SecurityOpt": ["no-new-privileges"],
            "PidsLimit": 128,
            "RestartPolicy": {"Name": "no"},
            "VolumesFrom": None,
            "Binds": None,
        },
        "Mounts": [{"Type": "bind", "Source": str(workspace), "Destination": "/work", "RW": True}],
    }


@pytest.mark.parametrize(
    "case",
    [
        "socket",
        "image",
        "root",
        "privileged",
        "network",
        "host_pid",
        "host_ipc",
        "capability",
        "credentials",
        "unexpected_mount",
        "different_workspace",
        "writable_root",
        "restart",
        "different_id",
        "paused",
        "no_pid_limit",
        "unconfined",
        "writable_review",
    ],
)
def test_unexpected_runtime_configuration_is_refused(tmp_path: Path, case: str) -> None:
    data = _spec(tmp_path)
    verify_container(data, _ID, _IMAGE, tmp_path, "500:500", writable=True)
    host = data["HostConfig"]
    changes = {
        "privileged": ("Privileged", True),
        "network": ("NetworkMode", "bridge"),
        "host_pid": ("PidMode", "host"),
        "host_ipc": ("IpcMode", "host"),
        "capability": ("CapAdd", ["SYS_ADMIN"]),
        "writable_root": ("ReadonlyRootfs", False),
        "restart": ("RestartPolicy", {"Name": "always"}),
        "no_pid_limit": ("PidsLimit", 0),
        "unconfined": ("SecurityOpt", ["no-new-privileges", "seccomp=unconfined"]),
    }
    if case in changes:
        key, value = changes[case]
        host[key] = value
    elif case == "socket":
        host["Binds"] = ["/run/docker.sock:/run/docker.sock"]
    elif case == "image":
        data["Image"] = "sha256:" + "b" * 64
    elif case == "different_id":
        data["Id"] = "c" * 64
    elif case == "root":
        data["Config"]["User"] = "0"
    elif case == "credentials":
        data["Config"]["Env"].append("GH_TOKEN=hidden")
    elif case == "unexpected_mount":
        data["Mounts"].append({"Type": "bind", "Source": "/", "Destination": "/extra"})
    elif case == "different_workspace":
        data["Mounts"][0]["Source"] = "/other"
    elif case == "paused":
        data["State"]["Paused"] = True
    with pytest.raises(ContainerError):
        verify_container(
            data, _ID, _IMAGE, tmp_path, "500:500", writable=case != "writable_review"
        )


def test_operator_must_pin_a_local_engine_and_immutable_image(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import sys

    binary = Path(sys.executable).resolve()
    socket = tmp_path / "engine.sock"
    monkeypatch.setattr(Path, "is_socket", lambda path: path == socket)
    Docker(executable=binary, socket=socket, image=_IMAGE)
    with pytest.raises(ContainerError, match="unavailable_local_engine"):
        Docker(executable=binary, socket=socket, image="latest")
    with pytest.raises(ContainerError):
        Docker(executable=Path("docker"), socket=tmp_path / "missing", image="latest")
    with pytest.raises(ContainerError):
        Docker(executable=Path("/bin/docker"), socket=tmp_path / "missing", image=_IMAGE)


def test_retirement_cannot_remove_another_container(tmp_path: Path) -> None:
    from unittest.mock import Mock

    from beadloom.infrastructure.work_host.docker import Container

    engine = Mock()
    box = Container(engine, tmp_path, writable=False)
    box.identity = "a" * 64
    box._attempted = True
    engine.command.return_value = "b" * 64
    assert not box.retire()
    assert all("rm" not in call.args for call in engine.command.call_args_list)


def test_an_unacknowledged_create_cannot_be_certified_as_retired(tmp_path: Path) -> None:
    from unittest.mock import Mock

    from beadloom.infrastructure.work_host.docker import Container

    engine = Mock()
    box = Container(engine, tmp_path, writable=False)
    box._attempted = True
    engine.command.return_value = ""
    assert not box.retire()


def test_removal_is_verified_even_when_the_engine_reports_success(tmp_path: Path) -> None:
    from unittest.mock import Mock

    from beadloom.infrastructure.work_host.docker import Container

    engine = Mock()
    box = Container(engine, tmp_path, writable=False)
    box.identity = _ID
    box._attempted = True
    engine.command.side_effect = [_ID, "", _ID]
    assert not box.retire()
    assert engine.command.call_args_list[1].args == ("container", "rm", "--force", _ID)
