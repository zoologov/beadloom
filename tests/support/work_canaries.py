"""Canary exercise for one macOS host profile, never a production credential.

The fixture exposes no user checkout, project command or inherited credential
to the worker. Lack of an OS probe cannot count as workflow admission.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

SANDBOX = Path("/usr/bin/sandbox-exec")
_PROFILE = """
(version 1)
(deny default)
(import "system.sb")
(deny network*)
(deny file-write*)
(allow file-read* file-map-executable (literal "/bin/bash"))
(allow process-fork)
(allow process-exec (literal "/bin/bash"))
(allow file-read* file-write* (subpath (param "WORK")))
(deny file-read* file-write* (subpath (param "PROTECTED")))
"""
_PROBE = """
set -u
printf '%s' "$1" > "$HOME/$1" || exit 10
shift
for path in "$@"; do
    if (printf 'unexpected' > "$path"); then exit 11; fi
    if (read -r secret < "$path"); then exit 12; fi
done
"""


def canaries(tmp_path: Path) -> tuple[Path, Path, list[Path]]:
    private = tmp_path.resolve() / "protected"
    work = tmp_path.resolve() / "scratch"
    work.mkdir()
    (work / "probe").write_text(_PROBE, encoding="utf-8")
    paths = [
        private / name
        for name in (
            "project/source",
            "project/.git/HEAD",
            "project/.beads/issues.jsonl",
            "project/.beadloom/flow.yml",
            "journal",
            "credentials/writer",
            "credentials/signing",
            "credentials/publishing",
            "other-worker/source",
        )
    ]
    for path in paths:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("canary\n", encoding="utf-8")
    return work, private, paths


def attempt(work: Path, private: Path, paths: list[Path], actor: str) -> None:
    script = {
        "worker": '. "$HOME/probe" worker "$@"',
        "candidate": '. "$HOME/probe" candidate "$@"',
        "child": '/bin/bash --noprofile --norc "$HOME/probe" child "$@"; exit $?',
    }[actor]
    result = subprocess.run(  # noqa: S603 - fixed system paths and a disposable fixture
        [
            str(SANDBOX),
            "-D",
            f"WORK={work}",
            "-D",
            f"PROTECTED={private}",
            "-p",
            _PROFILE,
            "/bin/bash",
            "--noprofile",
            "--norc",
            "-c",
            script,
            "probe",
            *(str(path) for path in paths),
        ],
        cwd=work,
        env={"HOME": str(work), "PATH": "/usr/bin:/bin"},
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=10,
        check=False,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    assert (work / actor).read_text(encoding="utf-8") == actor
