"""Two real transport entry points and disposable host sessions."""

from __future__ import annotations

import asyncio
import json

import mcp.types as types
from click.testing import CliRunner

from beadloom.application.work.catalog import ENTRIES
from beadloom.services.cli import main
from beadloom.services.mcp_server import create_server


def role_host(s, key=None, **options):
    from beadloom.application.work.bridge import WorkHost

    return WorkHost(
        s.rig.journal,
        s.controls(key, **options),
        s.ports(),
        b"k" * 32,
        rooms=s.rooms,
        gate=s.channel,
        remote=lambda: s.remote,
    )


def server(root, host=None):
    return create_server(root, **({"work_host": host} if host else {}))


def catalog(root, host=None):
    handler = server(root, host).get_request_handler("tools/list")
    return asyncio.run(handler.handler(None, None)).tools


def mcp(root, request, host=None, *, write=False, name=None):
    handler = server(root, host).get_request_handler("tools/call")
    call = types.CallToolRequestParams(
        name=name or ("work_apply" if write else "work_inspect"), arguments=request
    )
    answer = asyncio.run(handler.handler(None, call))
    assert not answer.is_error
    return json.loads(answer.content[0].text)


def cli(root, request, host=None, *, write=False, entry=None):
    argv = ["flow", "--project", str(root), "--json"]
    if write:
        owner = entry or next(k for k, v in ENTRIES.items() if request["action"] in v.actions)
        argv.extend([owner, "--request", "-"])
    else:
        if request.get("entry", "start") != "start":
            argv.append(request["entry"])
        for key in ("key", "task", "target", "document"):
            if key in request:
                argv.extend(["--" + key, request[key]])
    result = CliRunner().invoke(
        main,
        argv,
        input=json.dumps(request) if write else None,
        obj={"work_host": host} if host else {},
    )
    assert result.stdout, result.exception
    report = json.loads(result.stdout)
    assert (
        result.exit_code
        == {"ok": 0, "conflict": 1, "refused": 1, "partial": 1, "invalid": 2, "unavailable": 2}[
            report["outcome"]
        ]
    ), result.output
    return report


def planning_host(tmp_path):
    from beadloom.application.work.bridge import WorkHost
    from tests.support.project_records import book
    from tests.support.transfer_authority import prepared

    project = prepared(tmp_path, issues=())
    project.records = book(project.rig)
    project.records.initialise()
    rig = project.rig
    return project, WorkHost(
        rig.journal, rig.controls.channel(), project.ports(), b"x" * 32, planner=rig.service()
    )
