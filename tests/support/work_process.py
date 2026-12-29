"""Separate CLI and MCP processes receive only a preconnected host capability."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import threading
from contextlib import contextmanager
from pathlib import Path

from beadloom.application.work.protocol import serve


@contextmanager
def connected(host, *args, executable=None):
    parent, child = socket.socketpair()
    with parent, child:
        service = threading.Thread(target=serve, args=(parent, host), daemon=True)
        service.start()
        env = dict(os.environ, BEADLOOM_WORK_FD=str(child.fileno()))
        with subprocess.Popen(  # noqa: S603 - installed console script and fixed arguments
            [str(executable or Path(sys.executable).with_name("beadloom")), *args],
            cwd=host.controls.binding.workspace,
            env=env,
            pass_fds=(child.fileno(),),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            encoding="utf-8",
        ) as process:
            child.close()
            try:
                yield process
            finally:
                if process.stdin and not process.stdin.closed:
                    process.stdin.close()
                process.wait(timeout=25)
                service.join(timeout=3)
                assert not service.is_alive()


def cli_once(host, *args, body=None):
    with connected(host, "flow", *args, "--json") as process:
        stdout, errors = process.communicate(json.dumps(body) if body else None, timeout=120)
        assert process.returncode == 0, errors + stdout
        return json.loads(stdout)


def rpc(process, method, params, number):
    req = {"jsonrpc": "2.0", "method": method, "params": params}
    if number is not None:
        req["id"] = number
    process.stdin.write(json.dumps(req) + "\n")
    process.stdin.flush()
    if number is not None:
        reply = process.stdout.readline()
        assert reply
        return json.loads(reply)["result"]
    return None


def mcp_once(host, name, body, *, executable=None):
    with connected(host, "mcp-serve", executable=executable) as p:
        rpc(
            p,
            "initialize",
            {
                "protocolVersion": "2025-06-18",
                "capabilities": {},
                "clientInfo": {"name": "other", "version": "1"},
            },
            1,
        )
        rpc(p, "notifications/initialized", {}, None)
        response = rpc(p, "tools/call", {"name": name, "arguments": body}, 2)
        return json.loads(response["content"][0]["text"])


def console_request(host, body, write, *, executable=None):
    """Invoke the installed command with a single authenticated request."""
    from beadloom.application.work.catalog import ENTRIES

    if write:
        owner = next(k for k, v in ENTRIES.items() if body["action"] in v.actions)
        args = [owner, "--request", "-"]
    else:
        args = [body["entry"]] if body.get("entry", "start") != "start" else []
        for field in ("task", "key", "document", "target"):
            if field in body:
                args.extend(["--" + field, body[field]])
    with connected(host, "flow", *args, "--json", executable=executable) as p:
        output, error = p.communicate(json.dumps(body) if write else None, timeout=120)
        assert output, error
        result = json.loads(output)
        assert (
            p.returncode
            == {
                "ok": 0,
                "conflict": 1,
                "refused": 1,
                "partial": 1,
                "invalid": 2,
                "unavailable": 2,
            }[result["outcome"]]
        )
        return result


def stdio_request(host, body, write, *, executable=None):
    return mcp_once(host, "work_apply" if write else "work_inspect", body, executable=executable)
