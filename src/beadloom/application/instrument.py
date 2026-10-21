# beadloom:domain=application
# beadloom:component=verdict-room
"""The beadloom a verdict is measured by, and the one the project's own environment resolves.

A verdict is a measurement, and a measurement names its instrument. Measured on this
repository on 2026-10-21 (BDL-UX #374): a ``uv tool install`` of the released 9.0.0 put
``~/.local/bin/beadloom`` ahead of ``.venv/bin`` on PATH, and for an hour every plain
``beadloom`` call measured the branch's tree and index with the released code. Both copies
report ``9.0.0``, so the version cannot tell them apart; the import path can, and that is
the pair this module names: ``beadloom <version> from <import path>``.

**The project's own environment is ``.venv`` beside the project root**, the one ``uv``
creates and the hooks ``install-hooks`` writes run first. When it holds a ``beadloom`` and
that copy imports another package directory than the running one, the run says so in one
line before its verdict. It never moves an exit code: whether a mismatch should block is
the owner's decision and was not taken here.

**The other copy is asked, not guessed.** Its interpreter is run with ``-I`` and asked
where ``beadloom`` would be imported from, which locates the package without importing it.
That costs one interpreter start (25 ms, measured on this repository's environment) and is
skipped when the running interpreter is that environment's own, which is the ordinary case
of ``uv run beadloom`` and ``.venv/bin/beadloom``.
"""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import beadloom

#: The directory of the project's own environment, beside the project root.
PROJECT_ENVIRONMENT = ".venv"

#: The words that join a verdict to the instrument that took it.
MEASURED_BY = "measured by "

#: Where a virtual environment keeps its ``beadloom`` and its interpreter: POSIX first,
#: then Windows. Pairs, because an executable is asked through its own interpreter.
_LAYOUTS: tuple[tuple[str, str], ...] = (
    ("bin/beadloom", "bin/python"),
    ("Scripts/beadloom.exe", "Scripts/python.exe"),
)

#: What the other interpreter runs: the origin ``beadloom`` would be imported from, found
#: without executing the package.
_PROBE = (
    "import importlib.util as u; s = u.find_spec('beadloom'); "
    "print(s.origin if s is not None and s.origin else '')"
)

#: How long the other interpreter may take to answer before its answer counts as unread.
_PROBE_TIMEOUT_SECONDS = 10


@dataclass(frozen=True)
class OtherInstrument:
    """The beadloom the project's own environment holds, when it is not the running one.

    *path* is the package directory it imports, or ``None`` when its interpreter could not
    say; *reason* is then why.
    """

    executable: str
    path: str | None
    reason: str | None = None

    def payload(self) -> dict[str, object]:
        """The JSON shape under ``instrument.mismatch``."""
        return {"executable": self.executable, "path": self.path, "reason": self.reason}


@dataclass(frozen=True)
class Instrument:
    """The running beadloom: its version and its import path, and the other one if any."""

    version: str
    path: str
    mismatch: OtherInstrument | None = None

    @property
    def line(self) -> str:
        """``beadloom <version> from <import path>``."""
        return f"beadloom {self.version} from {self.path}"

    def measured(self, verdict: str) -> str:
        """*verdict* followed by the instrument that took it, its closing period dropped."""
        return f"{verdict.rstrip().removesuffix('.')}; {MEASURED_BY}{self.line}"

    @property
    def mismatch_line(self) -> str | None:
        """The one line naming the other copy, or ``None`` when there is none."""
        other = self.mismatch
        if other is None:
            return None
        if other.path is None:
            resolved = f"what it imports could not be read ({other.reason})"
        else:
            resolved = f"it imports beadloom from {other.path}"
        return (
            f"Instrument mismatch: this run is {MEASURED_BY}{self.line}, and the project's "
            f"own environment holds {other.executable}: {resolved}. Run that executable to "
            "measure the tree with the project's own beadloom; the exit code below is "
            "unchanged by this line."
        )

    def payload(self) -> dict[str, object]:
        """The JSON shape under ``instrument``."""
        return {
            "version": self.version,
            "path": self.path,
            "mismatch": None if self.mismatch is None else self.mismatch.payload(),
        }


def running_instrument() -> Instrument:
    """The beadloom this process runs, with no comparison made."""
    return Instrument(version=beadloom.__version__, path=str(_package_dir(beadloom.__file__)))


def project_environment_beadloom(project_root: Path) -> Path | None:
    """The ``beadloom`` the project's own environment holds, or ``None``."""
    found = _environment_layout(project_root)
    return None if found is None else found[0]


def measure_instrument(project_root: Path) -> Instrument:
    """The running beadloom, compared with the one the project's own environment holds."""
    running = running_instrument()
    found = _environment_layout(project_root)
    if found is None:
        return running
    executable, interpreter = found
    if _is_running_environment(project_root / PROJECT_ENVIRONMENT):
        return running
    path, reason = _imported_from(interpreter)
    if path is not None and path == running.path:
        return running
    other = OtherInstrument(executable=str(executable), path=path, reason=reason)
    return Instrument(version=running.version, path=running.path, mismatch=other)


def _environment_layout(project_root: Path) -> tuple[Path, Path] | None:
    """The environment's ``beadloom`` and the interpreter beside it, in the first layout."""
    environment = project_root / PROJECT_ENVIRONMENT
    for executable, interpreter in _LAYOUTS:
        candidate = environment / executable
        if candidate.is_file():
            return candidate, environment / interpreter
    return None


def _is_running_environment(environment: Path) -> bool:
    """Whether this process's interpreter is the one of *environment*."""
    try:
        return Path(sys.prefix).resolve() == environment.resolve()
    except OSError:
        return False


def _imported_from(interpreter: Path) -> tuple[str | None, str | None]:
    """The package directory *interpreter* imports ``beadloom`` from, or why it is unread."""
    if not interpreter.is_file():
        return None, f"no interpreter at {interpreter}"
    try:
        answer = subprocess.run(  # noqa: S603 - the project's own interpreter, a fixed probe
            [str(interpreter), "-I", "-c", _PROBE],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=_PROBE_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return None, f"{interpreter} did not run: {exc}"
    origin = answer.stdout.strip()
    if answer.returncode != 0 or not origin:
        return None, f"{interpreter} exited {answer.returncode} without naming a package"
    return str(_package_dir(origin)), None


def _package_dir(origin: str) -> Path:
    """The package directory of a module origin (``.../beadloom/__init__.py``)."""
    return Path(origin).resolve().parent
