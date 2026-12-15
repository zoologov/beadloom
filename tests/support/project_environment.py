"""A project's own environment, faked: a ``.venv`` whose beadloom imports from a named path.

BDL-UX #374 (``beadloom-ub74``). The instrument check asks the project's environment which
beadloom it resolves by running the environment's interpreter, so a fake environment is an
interpreter that answers. The stand-in is a POSIX ``sh`` script beside a ``beadloom`` script:
it ignores its arguments and prints the module origin it was told to, the way
``importlib.util.find_spec("beadloom").origin`` prints one.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def fake_project_environment(root: Path, *, imports_from: Path | None) -> Path:
    """Write ``root/.venv/bin/{python,beadloom}``; return the fake ``beadloom``.

    *imports_from* is the package directory the fake interpreter reports; ``None`` makes
    the interpreter fail, the case of an environment whose answer cannot be read.
    """
    bindir = root / ".venv" / "bin"
    bindir.mkdir(parents=True, exist_ok=True)
    python = bindir / "python"
    if imports_from is None:
        python.write_text("#!/bin/sh\necho 'no beadloom here' >&2\nexit 3\n", encoding="utf-8")
    else:
        origin = imports_from / "__init__.py"
        python.write_text(f"#!/bin/sh\necho '{origin}'\n", encoding="utf-8")
    python.chmod(0o755)
    beadloom = bindir / "beadloom"
    beadloom.write_text(
        "#!/bin/sh\necho 'the project environment beadloom' \"$@\"\n", encoding="utf-8"
    )
    beadloom.chmod(0o755)
    return beadloom
