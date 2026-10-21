"""The shared Click ``main`` group, the missing-parser warnings and the instrument line."""
# beadloom:component=cli-commands

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import click

from beadloom import __doc__ as _package_description
from beadloom import __version__
from beadloom.infrastructure.console_streams import tolerate_unencodable_output

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.instrument import Instrument


class TolerantOutputGroup(click.Group):
    """The root group, dispatched with output streams that cannot die on a glyph.

    The policy is applied in ``main()`` rather than in the group callback below,
    and that placement is the fix rather than a detail: Click resolves ``--help``
    while *parsing*, so the callback never runs for it — and ``--help`` is the
    invocation that was measured raising ``UnicodeEncodeError`` on an 8-bit
    terminal (see :mod:`beadloom.infrastructure.console_streams`). Overriding the
    group's own entry keeps ``beadloom.services.cli:main`` as the console script,
    so nothing an adopter or a test imports moves.
    """

    # ``Any`` with a reason: Click types ``Command.main`` as two overloads whose
    # return type depends on ``standalone_mode``. A pass-through override cannot
    # restate that without re-declaring both, and narrowing either side here
    # would be a claim about Click's contract rather than about ours.
    def main(self, *args: Any, **kwargs: Any) -> Any:
        tolerate_unencodable_output()
        return super().main(*args, **kwargs)


#: What ``beadloom --help`` prints under the usage line. DERIVED from the package
#: docstring rather than written again here, and that is the fix rather than a
#: tidiness: this docstring WAS a third hand-written copy of the product's
#: one-line description, and BDL-062 `.4` corrected the two copies that
#: `tests/self_check/config/test_package_description.py` compared while this one -- the most
#: visible of them -- shipped the 1.x sentence through both 3.0 patch releases
#: (BDL-UX #211).
#: A copy that cannot drift is better than a copy a check remembers to read.
_HELP = " ".join((_package_description or "").split())


@click.group(cls=TolerantOutputGroup, help=_HELP)
@click.version_option(version=__version__, prog_name="beadloom")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output.")
@click.option("--quiet", "-q", is_flag=True, help="Minimal output (errors only).")
@click.pass_context
def main(ctx: click.Context, *, verbose: bool, quiet: bool) -> None:
    """Dispatch a subcommand, carrying the verbosity flags on the context.

    The user-facing summary is ``_HELP`` above, not this docstring: Click prefers
    an explicit ``help=`` over ``__doc__``, so the sentence a reader sees has one
    home and this text can describe the callback instead.
    """
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    ctx.obj["quiet"] = quiet


def _warn_missing_parsers(project_root: Path) -> None:
    """Print a warning if configured languages lack tree-sitter parsers.

    Reads ``languages`` from ``.beadloom/config.yml`` and checks parser
    availability via ``check_parser_availability``.  When missing parsers
    are detected, emits a ``click.secho`` warning with install instructions.
    """
    config_path = project_root / ".beadloom" / "config.yml"
    if not config_path.exists():
        return

    import yaml

    from beadloom.context_oracle.code_indexer import check_parser_availability

    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    languages: list[str] = config.get("languages", [])
    if not languages:
        return

    # Normalise: config may store bare names ("python") or extensions (".py").
    # Map common language names to their canonical extensions.
    name_to_exts: dict[str, list[str]] = {
        "python": [".py"],
        "typescript": [".ts", ".tsx"],
        "javascript": [".js", ".jsx"],
        "go": [".go"],
        "rust": [".rs"],
    }

    extensions: set[str] = set()
    for lang in languages:
        lang_lower = lang.lower().strip()
        if lang_lower.startswith("."):
            extensions.add(lang_lower)
        elif lang_lower in name_to_exts:
            extensions.update(name_to_exts[lang_lower])
        else:
            # Try treating it as an extension anyway.
            extensions.add(f".{lang_lower}")

    if not extensions:
        return

    availability = check_parser_availability(extensions)
    missing = sorted(ext for ext, available in availability.items() if not available)
    if not missing:
        return

    exts_str = ", ".join(missing)
    click.secho(
        f"\u26a0 No parser available for {exts_str} files.",
        fg="yellow",
    )
    click.secho(f"  Install language support: {_INSTALL_LANGUAGES}", fg="yellow")


#: The command that installs every grammar beyond Python's, runnable as printed.
_INSTALL_LANGUAGES = 'uv tool install "beadloom[languages]"'


def _echo_unread_code(project_root: Path, *, prefix: str = "") -> bool:
    """Name the indexed code files no installed parser reads, one line per language.

    BDL-082 S2a: read from the index the command just wrote, so ``init`` and
    ``reindex`` say the same thing about one tree. Information only: no exit code moves
    on it. Silent when every code file was read. Returns whether it printed a line, so a
    caller does not announce the same missing parser a second time (BDL-082 S2 fix).
    """
    from beadloom.application.reindex import read_unread_code

    unread_code = read_unread_code(project_root)
    for unread in unread_code:
        files = "file" if unread.files == 1 else "files"
        click.echo(
            f"{prefix}{unread.files} {unread.language} {files}, no parser installed"
            f" \u2014 install with: {_INSTALL_LANGUAGES}"
        )
    return bool(unread_code)


def announce_instrument(project_root: Path) -> Instrument:
    """The beadloom this run is measured by, the other copy named on stderr first.

    BDL-UX #374. Called by every command that prints a verdict, before it prints one, so
    the line naming a project environment that resolves another beadloom precedes the
    verdict it qualifies. stderr, because the line changes no exit code and must not
    change what a reader of stdout parses either: the JSON carries the same fact under
    ``instrument.mismatch``.
    """
    from beadloom.application.instrument import measure_instrument

    instrument = measure_instrument(project_root)
    if instrument.mismatch_line is not None:
        click.echo(instrument.mismatch_line, err=True)
    return instrument
