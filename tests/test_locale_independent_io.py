"""Text I/O states its encoding, so the artifacts we write do not depend on the image (BDL-061.42).

``Path.write_text()``, ``Path.read_text()``, ``open()`` and ``subprocess(text=True)``
all default to ``locale.getpreferredencoding(False)``. Every file this package
*generates* — a git hook, ``AGENTS.md``, a rules adapter, graph YAML, JSON — is a
**contract byte stream**: UTF-8 by definition, read back by us and by other tools,
not a document in the operator's locale. A site that leaves the encoding to the
image therefore has two wrong answers rather than one, and they fail in opposite
directions:

* under an **ASCII** locale the write/read **raises** (loud, and the command aborts);
* under an **8-bit** locale nothing raises and the byte is **silently mangled** —
  the adopter keeps an executable hook with a mojibake byte in it.

Re-measured for this bead on ``HEAD`` (clean-room ``git archive``, one Linux
container, three whole-suite runs changing nothing but the locale, counts read
from ``--junitxml``):

===============================  =========================  ==========
leg                              interpreter                failures
===============================  =========================  ==========
``LC_ALL=C.UTF-8``               preferred/fs = utf-8       3 (noise)
``LC_ALL=C`` + the two knobs     preferred/fs = ascii       111
``LC_ALL=en_US.ISO-8859-1``      preferred/fs = iso8859-1   86
===============================  =========================  ==========

i.e. **108 ASCII / 83 8-bit** locale-attributable failures. They split into two
groups that want different decisions, and only the first is "pass
``encoding='utf-8'``":

* **72 were text I/O with no stated codec** — one product call site (the
  ``install-hooks`` hook writer, which could not write a hook at all: 24 rows
  across ``test_cli_hooks``, ``test_cli_active_sync_hardening`` and
  ``test_integration``), four ``subprocess(text=True)`` seams, and ~45 test-side
  reads of an artifact the product had already written correctly as UTF-8;
* **36 were the FILESYSTEM's encoding**, which is a different question — see
  :mod:`tests.support.filesystem_names`. There the product's answer was right on every
  image and the tests were asserting the answer a UTF-8 machine gives.

**The knobs are load-bearing and this is measured, not quoted:** a bare
``LC_ALL=C`` is *not* enough — PEP 538/540 coerce UTF-8 mode back on — so
``PYTHONUTF8=0`` and ``PYTHONCOERCECLOCALE=0`` are what make the environment real.
Measured again here on macOS 3.13.7, *correcting* the claim in
``tests/support/ambient_codec.py`` that an ambient non-UTF-8 codec cannot be arranged on
this machine: with those knobs ``locale.getpreferredencoding(False)`` reports
``US-ASCII`` and ``Path.write_text()`` raises. What macOS forces is the
**filesystem** encoding (still ``utf-8``), not the text-I/O codec — so the
text-I/O half of the dimension runs locally, and only the *filename* half needs a
container. Every subprocess below therefore probes what it actually got and skips
with a stated reason rather than passing vacuously.

Two instruments, because either alone proves too little:

* :class:`TestEveryTextIoSiteStatesItsEncoding` reads the *source* — it fails the
  day a new call site omits ``encoding=``, whatever the content happens to be
  today, and needs no environment. BDL-061.68 selected ruff's ``PLW1514``, which
  asks the same question in the lint job, so the two overlap — but neither
  contains the other, and both facts were MEASURED on ruff 0.16.3 rather than
  read off the rule's description: ``PLW1514`` does not look at
  ``subprocess(text=True)`` at all, and it reports ``read_text`` only where it
  can infer the receiver is a ``Path``, which an unannotated parameter defeats.
  This class keys on the attribute name and needs no inference, so it is what
  actually covers the package; ``PLW1514`` adds ``tests/``, which this class
  does not read. The shared notion of "a call whose codec somebody chooses"
  lives in :mod:`tests.support.decoding_calls` so the two cannot drift apart;
* :class:`TestTheGeneratedArtifactsSurviveANonUtf8Locale` runs the *real CLI* in a
  real subprocess under a real non-UTF-8 locale and reads the bytes back, so the
  guarantee is proven end-to-end rather than by grep.
"""

from __future__ import annotations

import ast
import codecs
import io
import locale
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from beadloom.infrastructure.console_streams import (
    TOLERANT_ERRORS,
    tolerate_unencodable_output,
)
from tests.support import filesystem_names
from tests.support.adopter_project import typescript_project
from tests.support.committed_project import git as run_git
from tests.support.decoding_calls import (
    SUBPROCESS_CALLS,
    TEXT_READWRITE,
    called_name,
    is_true,
    keyword,
    open_mode,
    opens_without_a_codec,
    states_encoding,
)
from tests.support.repository_root import REPO_ROOT
from tests.support.repository_root import TESTS_ROOT as _TESTS_ROOT

_SRC_ROOT = REPO_ROOT / "src" / "beadloom"
_BEADLOOM = shutil.which("beadloom") or str(Path(sys.executable).parent / "beadloom")

#: The knobs that make a non-UTF-8 locale real. A bare ``LC_ALL=C`` is coerced
#: back to UTF-8 by PEP 538/540 and would make every test below vacuous.
_ASCII_ENV = {"LC_ALL": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}

#: Sites that genuinely want the *operator's* locale rather than a contract, each
#: named with its reason. Empty on purpose: everything this package writes or
#: reads back is a file some other program parses, so nothing here is prose in the
#: user's encoding. An entry is how a future exception is made *visible*.
_LOCALE_BY_DESIGN: dict[tuple[str, int], str] = {}

#: The same register for the ``tests/`` root, and it is NOT empty. Two rows hold
#: the defect down on purpose: they arrange an ambient codec with
#: ``tests.support.ambient_codec`` and require an unstated reader to mangle and then to
#: raise, which is the only check that the double still intercepts anything.
#: Stating their codec would make both vacuous. Ruff cannot express the exception
#: either — measured on ruff 0.16.3, a ``noqa`` naming ``PLW1514`` on these lines
#: is reported as an UNUSED noqa, because ``PLW1514`` does not look at
#: ``subprocess`` at all.
_TESTS_LOCALE_BY_DESIGN: dict[tuple[str, int], str] = {
    ("tests/test_the_gate_checks_the_surface_the_project_declared.py", 877): (
        "control: an unstated reader must take the double's codec and mangle"
    ),
    ("tests/test_the_gate_checks_the_surface_the_project_declared.py", 896): (
        "control: an unstated reader must be refused by an ASCII double"
    ),
}


def _module_sources(root: Path) -> list[tuple[Path, ast.Module]]:
    """Every module under *root*, parsed once."""
    parsed = []
    for path in sorted(root.rglob("*.py")):
        parsed.append((path, ast.parse(path.read_text(encoding="utf-8"))))
    return parsed


def _classify(node: ast.Call, *, decodes_only: bool) -> str | None:
    """What kind of ambient-codec site *node* is, or ``None`` when it is not one."""
    if states_encoding(node) or opens_without_a_codec(node):
        return None
    name = called_name(node)
    if name in TEXT_READWRITE:
        if decodes_only and name == "write_text":
            return None
        return f"{name}()"
    if name == "open" and "b" not in open_mode(node):
        return f"open(mode={open_mode(node)!r})"
    if name in SUBPROCESS_CALLS and (
        is_true(keyword(node, "text")) or is_true(keyword(node, "universal_newlines"))
    ):
        return f"subprocess.{name}(text=True)"
    return None


def _ambient_sites(
    root: Path,
    by_design: dict[tuple[str, int], str],
    *,
    decodes_only: bool = False,
) -> list[tuple[Path, int, str]]:
    """Every call under *root* whose codec the *image* would choose."""
    repo = REPO_ROOT
    sites: list[tuple[Path, int, str]] = []
    for path, tree in _module_sources(root):
        # `relative_to` only when the path IS under the repository: the control
        # row below sweeps a `tmp_path`, and a sweep that raised there could not
        # be checked against a planted call at all.
        rel = path.relative_to(repo) if path.is_relative_to(repo) else path
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            what = _classify(node, decodes_only=decodes_only)
            if what is not None:
                sites.append((rel, node.lineno, what))
    return [s for s in sites if (str(s[0]), s[1]) not in by_design]


def _ambient_text_io_sites() -> list[tuple[Path, int, str]]:
    """Every call in the package whose codec the *image* would choose."""
    return _ambient_sites(_SRC_ROOT, _LOCALE_BY_DESIGN)


class TestEveryTextIoSiteStatesItsEncoding:
    """The source-level half: no call site leaves the codec to the image."""

    def test_no_module_reads_or_writes_text_in_the_images_codec(self) -> None:
        sites = _ambient_text_io_sites()
        rendered = "\n".join(f"  {p}:{line} {what}" for p, line, what in sites)
        assert not sites, (
            "text I/O without an explicit `encoding=` — the codec is whatever the "
            f"image's locale says, which is a wrong answer twice over:\n{rendered}"
        )

    def test_the_sweep_can_actually_see_a_site(self) -> None:
        """The sweep is not vacuous: it finds a planted call it should reject."""
        planted = ast.parse("from pathlib import Path\nPath('x').write_text('y')\n")
        calls = [n for n in ast.walk(planted) if isinstance(n, ast.Call)]
        offending = [c for c in calls if called_name(c) == "write_text"]
        assert offending, "the AST walk no longer recognises a write_text() call"
        assert keyword(offending[0], "encoding") is None


class TestEverySuiteDecodeStatesItsCodec:
    """The same sweep, rooted at ``tests/``, and narrowed to the DECODE direction.

    **Why the root moved.** ``beadloom-0mdo.49`` priced this extension at 26 triage
    decisions and deferred it, on the ground that the class had cost one red leg.
    ``beadloom-0mdo.64`` was the second, on ``tests-locale (C)`` of PR #62, and the
    population had grown to 32 subprocess sites in the meantime — the price rises while
    the decision waits, which is the argument for taking it now rather than a third time.

    **Why decodes and not writes**, measured on this tree rather than argued:

    ============================  =====  ============================================
    direction                     sites  what a wrong codec does
    ============================  =====  ============================================
    ``subprocess(text=True)``        32  decodes bytes THIS PROCESS DID NOT WRITE
    ``read_text()``                  49  same, for a file some other program wrote
    ``open()`` text mode              2  same
    ``write_text()``               1145  encodes bytes this process chose
    ============================  =====  ============================================

    Both failures ``.64`` had to fix were decodes and neither was a write: seven
    ``subprocess`` reads of ``bd --help`` and one ``read_text()`` of a shipped source
    file carrying an em dash. The write direction is 1145 sites, 1008 of which pass an
    ASCII string LITERAL and 0 of which pass a non-ASCII one, so nothing there can raise
    today; and a test that writes ``tmp_path`` and reads it back in the same process
    round-trips under any codec it picks. That is a real gap and not a closed one — a
    write whose payload is a variable (137 sites) can still raise the day it carries a
    non-ASCII byte — but it is a different job from this one, and pricing it as 1145
    triage decisions is what has kept both halves unbuilt for two beads.

    **What this class covers that the linter does not.** ``PLW1514`` is selected in this
    project and it reports neither half of what was red: it does not look at
    ``subprocess`` at all, and it reports ``read_text`` only where it can infer a
    ``Path`` receiver.

    **The handler the 70 sites were given, stated once here rather than 70 times.** A
    ``read_text`` gets ``encoding="utf-8"`` with the default ``strict``, because the file
    on the other side is one this project or its product wrote under a UTF-8 contract and
    a mangled artifact *is* the defect those rows exist to find. A ``subprocess`` read
    gets ``errors="replace"`` as well, because the child's own stdout encoder follows the
    ambient locale — measured in this room: under ``LC_ALL=en_US.ISO8859-1`` a Python
    child's stdout is ``iso8859-1``/``strict``, so a byte it legitimately writes there is
    not UTF-8 and a strict parent would raise on output that is not wrong. Every
    assertion downstream of those reads searches for ASCII, which survives either way, so
    ``replace`` keeps the row about its subject instead of about the room.
    """

    def test_no_test_module_decodes_in_the_images_codec(self) -> None:
        sites = _ambient_sites(_TESTS_ROOT, _TESTS_LOCALE_BY_DESIGN, decodes_only=True)
        rendered = "\n".join(f"  {p}:{line} {what}" for p, line, what in sites)
        assert not sites, (
            "a test decodes bytes it did not write without stating a codec — under the "
            "`tests-locale (C)` leg that is a `UnicodeDecodeError` and under the 8-bit "
            f"leg it is a silently different string:\n{rendered}"
        )

    def test_the_write_direction_is_out_of_scope_and_is_the_reason_this_is_affordable(
        self,
    ) -> None:
        """The exclusion is a measurement, so it fails if the measurement stops holding.

        If a non-ASCII literal ever reaches an unstated ``write_text``, the ground this
        class stands on is gone and the write direction has to be priced again. Stating
        the exclusion without checking it is how a scope note becomes folklore.
        """
        offenders = [
            (path.relative_to(_TESTS_ROOT.parent), node.lineno)
            for path, tree in _module_sources(_TESTS_ROOT)
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and called_name(node) == "write_text"
            and not states_encoding(node)
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
            and not node.args[0].value.isascii()
        ]

        assert not offenders, (
            "an unstated `write_text` now carries a non-ASCII literal, which RAISES "
            f"under an ASCII locale: {offenders}"
        )

    def test_the_two_deliberate_sites_are_still_the_calls_they_claim_to_be(self) -> None:
        """A register entry that has drifted onto another line excuses the wrong call.

        Line numbers are the key, and a line number is the least stable thing in a file
        this class re-reads on every run. Without this row an edit above line 907 would
        silently move the exemption onto an unrelated call and take a real site out of
        the population.
        """
        for (relative, line), reason in _TESTS_LOCALE_BY_DESIGN.items():
            source = (_TESTS_ROOT.parent / relative).read_text(encoding="utf-8")
            tree = ast.parse(source)
            here = [
                node
                for node in ast.walk(tree)
                if isinstance(node, ast.Call) and node.lineno == line
            ]

            assert here, f"{relative}:{line} is no longer a call at all ({reason})"
            assert any(_classify(node, decodes_only=True) is not None for node in here), (
                f"{relative}:{line} states its codec now, so the exemption is stale "
                f"and must be deleted rather than kept ({reason})"
            )

    def test_the_sweep_sees_a_planted_subprocess_and_spares_a_stated_one(
        self, tmp_path: Path
    ) -> None:
        """Control: the tests-root sweep is neither blind nor indiscriminate.

        Both directions in one row, because either alone is consistent with a broken
        sweep — one that finds nothing passes the first half of the class trivially, and
        one that finds everything passes it never.
        """
        planted = tmp_path / "test_planted.py"
        planted.write_text(
            "import subprocess\n"
            "subprocess.run(['x'], text=True)\n"
            "subprocess.run(['x'], text=True, encoding='utf-8')\n"
            "import tarfile\n"
            "tarfile.open(fileobj=None)\n"
            "from pathlib import Path\n"
            "Path('a').read_text('utf-8')\n"
            "Path('a').write_text('b')\n",
            encoding="utf-8",
        )

        found = _ambient_sites(tmp_path, {}, decodes_only=True)

        assert [(line, what) for _, line, what in found] == [(2, "subprocess.run(text=True)")], (
            "the sweep must catch the unstated read on line 2 and spare the stated "
            "subprocess, the tar container, the positionally-stated read and the write"
        )


def _is_surrogate(character: str) -> bool:
    """A lone surrogate is what an undecodable byte becomes, never a real character."""
    return 0xD800 <= ord(character) <= 0xDFFF


#: Why no row may put a non-ASCII word on a command line. `subprocess` encodes
#: argv with the PARENT's filesystem codec and CPython decodes it with the
#: CHILD's, and every child below is deliberately given a non-UTF-8 one, so the
#: codec on each side is the image's rather than ours. PR #63 failed this way on
#: all six legs in three different shapes — see
#: :class:`TestTheSourceReachesTheChildWhateverDecodesTheCommandLine` for the
#: measurements. Use :func:`_run_source_under` for a source: PEP 263 fixes a
#: script's default codec at UTF-8, which is a promise argv cannot make.
_ARGV_MUST_BE_ASCII = (
    "this word of argv is not ASCII, and argv is encoded by the parent's "
    "filesystem codec and decoded by the child's, neither of which this suite "
    "chooses: {word!r}"
)


def _run_under(
    env_extra: dict[str, str], argv: list[str], cwd: Path, stdin: str | None = None
) -> subprocess.CompletedProcess[str]:
    for word in argv:
        assert word.isascii(), _ARGV_MUST_BE_ASCII.format(word=word)
    env = {**os.environ, **env_extra}
    return subprocess.run(  # noqa: S603 — fixed argv, no shell
        argv,
        cwd=cwd,
        input=stdin,
        capture_output=True,
        encoding="utf-8",  # the harness states its own codec; the child's is the subject
        errors="replace",
        env=env,
        check=False,
    )


def _run_source_under(
    env_extra: dict[str, str], source: str, cwd: Path, *arguments: str
) -> subprocess.CompletedProcess[str]:
    """Run *source* in a child through a channel whose codec is not the image's.

    ``python -`` reads the script from stdin, and a Python script's default
    source encoding is UTF-8 by PEP 263 wherever it is read from — so the parent
    states the codec on the way out (``encoding="utf-8"``) and the language
    states it on the way in. A temporary file would decode identically and was
    measured to; stdin is used because a file puts a PATH back on the command
    line, and a temporary directory's name is the machine's to choose.
    """
    return _run_under(env_extra, [sys.executable, "-", *arguments], cwd, stdin=source)


def _preferred_encoding_under(env_extra: dict[str, str]) -> str:
    """What a child interpreter actually gets — never assumed, always probed."""
    probe = "import codecs, locale; print(codecs.lookup(locale.getpreferredencoding(False)).name)"
    done = _run_under(env_extra, [sys.executable, "-c", probe], Path.cwd())
    return done.stdout.strip()


def _filesystem_codec_under(env_extra: dict[str, str]) -> str:
    """The codec a child decodes ``argv`` with — probed, because macOS forces it.

    ``sys.getfilesystemencoding()`` and not the preferred encoding: they are two
    codecs and a run has both. Under ``_ASCII_ENV`` a Darwin child reports
    ``preferred=ascii`` and ``fs=utf-8``, and it is the SECOND that decides what
    a command line delivers (BDL-UX #280).
    """
    probe = "import codecs, sys; print(codecs.lookup(sys.getfilesystemencoding()).name)"
    done = _run_under(env_extra, [sys.executable, "-c", probe], Path.cwd())
    return done.stdout.strip()


def _a_byte_refused_by(codec: str) -> int | None:
    """A byte *codec* cannot decode, or ``None`` when it decodes every one.

    An 8-bit codec decodes all 256, which is the whole of the finding below: a
    surrogate can only be smuggled into a child whose codec refuses some byte.
    """
    for byte in range(0x80, 0x100):
        try:
            bytes([byte]).decode(codec)
        except (UnicodeDecodeError, LookupError):
            return byte
    return None


@pytest.fixture(scope="module")
def a_child_whose_codec_refuses_a_byte() -> tuple[dict[str, str], int]:
    """``(environment, byte)`` for a child that cannot decode *byte* out of argv.

    The environment is SUPPLIED rather than inherited, and that is the whole
    repair: the row that used to inherit it asserted a claim about the leg it
    happened to run on. ``beadloom-0mdo.49`` met this exactly one slice ago and
    its answer was the same one — supply the codec, do not read the ambient one.

    Probed all the same, because a supplied name is not a codec until an image
    resolves it, and an image that decodes every byte has nothing for the row
    below to prove.
    """
    codec = _filesystem_codec_under(_ASCII_ENV)
    byte = _a_byte_refused_by(codec) if codec else None
    if byte is None:
        pytest.skip(
            f"a child under {_ASCII_ENV['LC_ALL']} here decodes argv with {codec!r}, which "
            "refuses no byte, so no byte can reach it as a surrogate and this row would "
            "assert nothing; it runs on any image whose filesystem codec is ASCII or UTF-8"
        )
    return _ASCII_ENV, byte


@pytest.fixture(scope="module")
def a_child_whose_codec_decodes_every_byte() -> tuple[dict[str, str], str]:
    """``(environment, codec)`` for a child whose argv codec is a real 8-bit one.

    The other half of the same dimension, and the half this project's own
    ``tests-locale (en_US.ISO-8859-1)`` leg is. It cannot be arranged on macOS
    at ALL -- measured: every one of the four environments tried here, the
    inherited one included, gives a child ``fs=utf-8``, because macOS forces the
    filesystem codec whatever the locale says. So this row states what would
    make it run rather than pretending it did.
    """
    for name in _EIGHT_BIT_CANDIDATES:
        env = {"LC_ALL": name, "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
        codec = _filesystem_codec_under(env)
        if codec and codec not in ("utf-8", "ascii") and _a_byte_refused_by(codec) is None:
            return env, codec
    pytest.skip(
        "no locale on this image gives a child a filesystem codec that decodes every "
        f"byte (tried {', '.join(_EIGHT_BIT_CANDIDATES)}); macOS forces `utf-8` there "
        "whatever the locale says, so what would make this row run is an image whose "
        "filesystem codec is 8-bit — the `tests-locale (en_US.ISO-8859-1)` leg is one"
    )
    raise AssertionError  # unreachable; pytest.skip raises


@pytest.fixture(scope="module")
def ascii_locale_is_real() -> str:
    """Skip with a stated reason rather than assert nothing (see .38's vacuity locks)."""
    got = _preferred_encoding_under(_ASCII_ENV)
    if got == "utf-8":
        pytest.skip(
            f"this image coerces {_ASCII_ENV['LC_ALL']} back to UTF-8 (preferred={got}), "
            "so the non-UTF-8 direction cannot be arranged here and this test would "
            "assert nothing"
        )
    return got


#: A name carrying a byte no codec can decode, built rather than written: a
#: source file cannot hold a lone surrogate (it is not encodable as UTF-8), and
#: pytest's assertion rewriter refuses to compile a module whose constants are.
#: ``os.fsencode`` round-trips it, so it names a file that can really exist —
#: which is why the predicate must call it NAMEABLE.
_LONE_SURROGATE_NAME = "src/" + chr(0xDCFF) + ".py"

#: Spellings of one 8-bit locale, because the name is not portable: macOS
#: resolves ``en_US.ISO8859-1`` and rejects the hyphenated form, while a Debian
#: image built by ``localedef -i en_US -f ISO-8859-1`` answers to the hyphenated
#: one. Each is probed rather than assumed.
_EIGHT_BIT_CANDIDATES = ("en_US.ISO8859-1", "en_US.ISO-8859-1", "en_US.iso88591")


def _stdout_policy_under(env_extra: dict[str, str]) -> tuple[str, str]:
    """``(encoding, errors)`` a child's stdout actually gets — probed, not assumed."""
    probe = "import codecs, sys; print(codecs.lookup(sys.stdout.encoding).name, sys.stdout.errors)"
    done = _run_under(env_extra, [sys.executable, "-c", probe], Path.cwd())
    parts = done.stdout.split()
    return (parts[0], parts[1]) if len(parts) == 2 else ("", "")


@pytest.fixture(scope="module")
def eight_bit_terminal() -> dict[str, str]:
    """An environment whose stdout is a real 8-bit codec with a *strict* handler.

    Both halves are load-bearing and neither is portable, so both are probed. A
    codec that comes back UTF-8 makes the test vacuous; and an ASCII stdout is
    not the same environment — CPython already hands the C locale
    ``backslashreplace``, which is why this defect is invisible to the ``C`` row
    and reachable only from the 8-bit one.
    """
    for name in _EIGHT_BIT_CANDIDATES:
        env = {"LC_ALL": name, "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0"}
        encoding, errors = _stdout_policy_under(env)
        if encoding not in ("", "utf-8", "ascii") and errors == "strict":
            return env
    pytest.skip(
        "no 8-bit locale on this image resolves to a strict non-UTF-8 stdout "
        f"(tried {', '.join(_EIGHT_BIT_CANDIDATES)}), so the direction this test "
        "is about cannot be arranged here"
    )
    raise AssertionError  # unreachable; pytest.skip raises


#: The character the reported failure died on: the PLUS-MINUS sign in the
#: tolerance label of ``beadloom docs audit``. Written as an escape so this
#: source file stays ASCII and the assertion below cannot be satisfied by the
#: file's own encoding.
_TOLERANCE_GLYPH = "\u00b1"

#: A rich write of that glyph, through the product's own policy rather than
#: past it. ``rich`` writes to ``sys.stdout`` as it finds it — the frame the
#: reported traceback names is ``self.file.write(text)`` — while ``click``
#: replaces an ASCII stdout with a UTF-8 writer of its own, which is why the
#: ``--help`` rows above pass in this room with or without the fix.
#: The CLI entered as a module rather than as the installed console script, so
#: the interpreter's own ``PYTHONPATH`` decides which source answers.
_CLI_ENTRY = "from beadloom.services.cli import main; main()"

def _a_project_whose_audit_carries_a_tolerance_label(tmp_path: Path) -> Path:
    """A project whose ``docs audit`` verifies one fact within a tolerance (+/-5%).

    ``test_count`` carries a 5% tolerance by default, so one README mention of the
    indexed count is reported with a plus-minus tolerance label: the glyph the row needs.
    """
    import json

    from beadloom.infrastructure.db import create_schema, open_db

    project = tmp_path / "audited"
    (project / ".beadloom").mkdir(parents=True)
    (project / "pyproject.toml").write_text(
        '[project]\nname = "demo"\nversion = "1.0.0"\n', encoding="utf-8"
    )
    (project / "README.md").write_text("# Demo\n\nThe suite has 50 tests.\n", encoding="utf-8")
    conn = open_db(project / ".beadloom" / "beadloom.db")
    try:
        create_schema(conn)
        conn.execute(
            "INSERT INTO nodes (ref_id, kind, summary, extra) VALUES (?, ?, ?, ?)",
            ("counted", "feature", "a node with tests", json.dumps({"tests": {"test_count": 50}})),
        )
        conn.commit()
    finally:
        conn.close()
    return project


#: The control room for the row below: UTF-8 STATED rather than inherited.
#: ``PYTHONUTF8=1`` overrides the locale, MEASURED — under both ``LC_ALL=C`` and
#: ``LC_ALL=en_US.ISO8859-1`` a child reports ``utf-8``. Inheriting the parent's
#: environment instead would make the control ASCII on exactly the
#: ``tests-locale`` legs, so the row would skip on the two legs whose subject
#: this is.
_UTF8_ENV = {"PYTHONUTF8": "1", "PYTHONCOERCECLOCALE": "0"}

_RICH_WRITE_PROBE = (
    "from beadloom.infrastructure.console_streams import tolerate_unencodable_output\n"
    "tolerate_unencodable_output()\n"
    "from rich.console import Console\n"
    "Console().print('tolerance " + _TOLERANCE_GLYPH + " 10 percent')\n"
)


@pytest.fixture(scope="module")
def ascii_terminal() -> dict[str, str]:
    """An environment whose stdout is ASCII with the handler CPython chose for it.

    The C room is not a smaller version of the 8-bit one, and the difference is
    this fixture's whole reason to exist: here the handler is
    ``surrogateescape`` rather than ``strict``, so a policy that reads every
    non-strict handler as an operator's decision steps aside exactly where it is
    needed. :func:`eight_bit_terminal` requires ``strict`` and therefore skips
    this room by construction.

    Both halves are probed rather than assumed. The C-locale stdio handler is
    CPython's choice, not a fact about POSIX, and the measurement behind this
    class is one platform: an image that hands out ``backslashreplace`` here has
    nothing for these rows to prove, and says so instead of failing.
    """
    encoding, errors = _stdout_policy_under(_ASCII_ENV)
    if encoding in ("", "utf-8"):
        pytest.skip(
            f"this image coerces {_ASCII_ENV['LC_ALL']} back to UTF-8 (stdout={encoding!r}), "
            "so an unencodable character cannot be arranged here and these rows would "
            "assert nothing"
        )
    if errors != "surrogateescape":
        pytest.skip(
            f"this image hands a {_ASCII_ENV['LC_ALL']}-locale stdout the {errors!r} handler "
            "rather than 'surrogateescape', so it is not the room this defect needs; the "
            "8-bit rows cover the 'strict' one"
        )
    return dict(_ASCII_ENV)


class TestTheConsoleSurvivesATerminalItCannotSpell:
    """The third group the dimension found, and the one where UTF-8 is wrong.

    A terminal's codec is the operator's locale, so the fix is the error handler
    rather than the encoding — see
    :mod:`beadloom.infrastructure.console_streams` for the measurement and the
    reasons.
    """

    def test_the_harness_help_is_printed_rather_than_raising(
        self, eight_bit_terminal: dict[str, str]
    ) -> None:
        """MEASURED before the fix on both macOS and Debian: exit 1, stdout empty.

        ``UnicodeEncodeError: 'latin-1' codec can't encode character '\u2192'``
        out of ``click.echo`` — a help text nobody can read is not a smaller
        defect than a wrong one.
        """
        done = _run_under(
            eight_bit_terminal,
            [sys.executable, "-m", "beadloom.ai_agents.ai_techwriter", "--help"],
            Path.cwd(),
        )

        assert done.returncode == 0, done.stderr
        assert "--platform" in done.stdout, done.stdout

    def test_the_character_it_cannot_show_is_named_rather_than_dropped(
        self, eight_bit_terminal: dict[str, str]
    ) -> None:
        """Degrading must stay visible: ``backslashreplace``, not silence."""
        done = _run_under(
            eight_bit_terminal,
            [sys.executable, "-m", "beadloom.ai_agents.ai_techwriter", "--help"],
            Path.cwd(),
        )

        assert r"\u2192" in done.stdout, done.stdout

    @pytest.mark.skipif(
        not Path(_BEADLOOM).exists(), reason="beadloom console script not installed"
    )
    def test_the_same_holds_through_the_installed_console_script(
        self, eight_bit_terminal: dict[str, str]
    ) -> None:
        """The other entry point, because they are separate Click objects."""
        done = _run_under(eight_bit_terminal, [_BEADLOOM, "guard", "--help"], Path.cwd())

        assert done.returncode == 0, done.stderr


class TestTheConsoleSurvivesTheHandlerTheImageChose:
    """The C room, which no leg of this project's CI ever enters with this command.

    The ``tests-locale`` legs run ``pytest``, and ``beadloom ci`` runs under the
    default UTF-8 locale, so this reaches an adopter on a C-locale container
    rather than us — the same shape as BDL-UX #240.

    MEASURED before the fix on CPython 3.13.7 / Darwin arm64, streams separated
    and the exit code read from ``$?`` without a pipe: ``beadloom docs audit``
    under ``LC_ALL=C PYTHONUTF8=0 PYTHONCOERCECLOCALE=0`` exits **1** after
    writing 1321 bytes of a partial report, with ``UnicodeEncodeError: 'ascii'
    codec can't encode character '\\xb1' in position 111`` raised at
    ``rich/console.py`` in ``self.file.write(text)``.
    """

    def test_a_rich_write_of_a_glyph_the_terminal_cannot_spell_does_not_raise(
        self, ascii_terminal: dict[str, str]
    ) -> None:
        """The class, in one process that needs no project state.

        Before the fix this exits 1 with ``UnicodeEncodeError`` out of
        ``rich``'s own write, because ``surrogateescape`` re-encodes lone
        surrogates and nothing else.
        """
        done = _run_source_under(ascii_terminal, _RICH_WRITE_PROBE, Path.cwd())

        assert done.returncode == 0, done.stderr

    def test_the_glyph_it_cannot_show_is_named_rather_than_dropped(
        self, ascii_terminal: dict[str, str]
    ) -> None:
        """Same requirement as the 8-bit room's: degrade visibly, never silently."""
        done = _run_source_under(ascii_terminal, _RICH_WRITE_PROBE, Path.cwd())

        assert r"\xb1" in done.stdout, done.stdout

    def test_the_reported_command_returns_the_same_verdict_in_both_rooms(
        self, ascii_terminal: dict[str, str], tmp_path: Path
    ) -> None:
        """The instance, and the assertion is the verdict rather than a fixed code.

        ``docs audit`` answers about the project it runs in, so pinning its exit
        code would make this row a claim about that project's documents. What
        the locale must not change is the ANSWER, which is why the control run
        supplies it.

        The control also locks the row against vacuity: a project whose report
        carries no tolerance label offers the ASCII run no unencodable character
        at all, and a pass would mean nothing. The project is built here rather
        than inherited from the working directory (BDL-074 A1): run where the
        suite happened to start, this row read this repository's live index, and
        from anywhere else it skipped. It runs in a STATED UTF-8 room
        rather than the parent's, because a control that inherits an ASCII
        parent produces an ASCII report and skips the row on the two legs that
        exist for this dimension.

        The CLI is entered through :mod:`beadloom.services.cli` rather than
        through the installed ``beadloom`` script, and that is the difference
        between measuring a clean room and measuring the tree: the script is an
        editable install whose shebang and import path lead back to the working
        tree, so in a room it would report on the tree's source and a
        neighbour's edits. ``sys.executable -c`` follows ``PYTHONPATH``, which
        is what ``beadloom clean-room`` sets. The installed script has its own
        row in the 8-bit class above.
        """
        project = _a_project_whose_audit_carries_a_tolerance_label(tmp_path)
        control = _run_under(
            _UTF8_ENV, [sys.executable, "-c", _CLI_ENTRY, "docs", "audit"], project
        )
        assert _TOLERANCE_GLYPH in control.stdout, (
            "the fixture's audit report carries no tolerance label, so the ASCII run "
            "would meet no unencodable character and this row would assert nothing:\n"
            + control.stdout
        )

        done = _run_under(
            ascii_terminal, [sys.executable, "-c", _CLI_ENTRY, "docs", "audit"], project
        )

        assert "UnicodeEncodeError" not in done.stderr, done.stderr
        assert done.returncode == control.returncode, done.stderr
        assert r"\xb1" in done.stdout, done.stdout


class TestTheSourceReachesTheChildWhateverDecodesTheCommandLine:
    """PR #63's red, and it was the harness above rather than its subject.

    The two rows in :class:`TestTheConsoleSurvivesTheHandlerTheImageChose` passed
    on this machine and failed on all six CI legs. The cause is the CHANNEL, not
    the platform and not the console policy: ``subprocess`` encodes ``argv`` with
    the PARENT's filesystem codec (``os.fsencode``) and CPython decodes it with
    the CHILD's, so a source carrying ``\\xb1`` crosses a command line only while
    both ends happen to be UTF-8. This module arranges children whose codec is
    ASCII on purpose, which is exactly where that stops being true.

    IT IS UNREACHABLE FROM A DEVELOPER MACHINE, and that is a fact about macOS
    rather than about the test. MEASURED here on CPython 3.13.7 / Darwin arm64:
    under ``_ASCII_ENV`` a child reports ``preferred=ascii`` and ``fs=utf-8`` --
    macOS forces the filesystem codec whatever the locale says, so argv survives
    and the rows pass. On Linux the same knobs make the child's filesystem codec
    ASCII too, and it does not.

    THREE FAILURES, ONE CAUSE, read from PR #63's own logs rather than inferred:

    ==============================  ================  ==================================
    leg                             parent fs codec   what happened
    ==============================  ================  ==================================
    ``tests`` (3.10-3.13)           utf-8             the child decoded ``\\xc2\\xb1``
                                                      as two surrogates at 170-171 and
                                                      refused the command
    ``tests-locale (en_US.ISO-      iso8859-1         the child decoded ``\\xb1`` as one
    8859-1)``                                         surrogate at 170 and refused it
    ``tests-locale (C)``            ascii             the PARENT raised
                                                      ``UnicodeEncodeError`` at 170 and
                                                      nothing was spawned at all
    ==============================  ================  ==================================

    The offset is the same 170 in all three because it is the offset of the glyph
    in :data:`_RICH_WRITE_PROBE`; the count differs because UTF-8 spells ``\\xb1``
    in two bytes and ISO 8859-1 in one. Both symptoms CI reported -- a non-zero
    child AND an empty stdout -- are the same event: the command is decoded
    before a byte of it runs, so a refused command prints nothing.

    AND THE FAILURE MODE ITSELF READS THE ROOM, which cost this class a second
    round. The first version of the row below inherited its environment and
    asserted that a surrogate in argv always kills the child. It does where the
    child's codec REFUSES the byte; where the codec decodes every byte -- any
    8-bit one -- ``surrogateescape`` round-trips it back and the child RUNS,
    holding a different character. Measured: byte ``0xff`` is refused by ``ascii``
    and by ``utf-8`` and decodes to ``U+00FF`` under ``iso8859-1``. So the row was
    green on five legs and red on ``tests-locale (en_US.ISO-8859-1)``, and the
    silent-corruption room is the worse of the two -- the loud death is the lucky
    one. Both rooms are now SUPPLIED and probed rather than inherited, which is
    the answer `beadloom-0mdo.49` reached one slice earlier for the same shape.
    """

    def test_a_command_line_carries_a_source_through_a_codec_neither_end_states(
        self,
    ) -> None:
        """The mechanism, reproduced from the leg's own codec supplied as data.

        The platform cannot be arranged here, so it is not the thing arranged:
        what the CI child did is decode the parent's bytes with ASCII and
        ``surrogateescape``, and that is a pure function this room can compute.
        """
        sent = _RICH_WRITE_PROBE.encode("utf-8")

        received = sent.decode("ascii", "surrogateescape")

        surrogates = [index for index, ch in enumerate(received) if _is_surrogate(ch)]
        assert surrogates, "an ASCII-decoding child would have received the source intact"
        assert received != _RICH_WRITE_PROBE, "the source arrived unchanged, so this row is moot"

    def test_where_the_childs_codec_refuses_a_byte_the_command_dies_with_an_empty_stdout(
        self, a_child_whose_codec_refuses_a_byte: tuple[dict[str, str], int]
    ) -> None:
        """One event, both of CI's symptoms -- which is why the two rows fell together.

        THE ROOM IS SUPPLIED, and the first version of this row did not supply it.
        It inherited the leg's environment and asserted that a surrogate in argv
        always kills the child, which is true where the child's codec refuses the
        byte and false where it decodes it. Green on five legs and red on
        ``tests-locale (en_US.ISO-8859-1)``, where the child ran and printed. The
        byte is now derived from the codec the child actually reports.

        Built by hand rather than through :func:`_run_under`, because this row is
        ABOUT the channel that function now refuses.
        """
        environment, byte = a_child_whose_codec_refuses_a_byte
        unspellable = "print('this never runs')\n#" + chr(0xDC00 + byte) + "\n"

        done = subprocess.run(  # noqa: S603 — fixed argv, no shell
            [sys.executable, "-c", unspellable],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            env={**os.environ, **environment},
            check=False,
        )

        assert done.returncode != 0, done.stdout
        assert done.stdout == "", done.stdout
        assert "surrogates not allowed" in done.stderr, done.stderr

    def test_where_the_childs_codec_decodes_every_byte_the_command_runs_and_is_wrong(
        self, a_child_whose_codec_decodes_every_byte: tuple[dict[str, str], str]
    ) -> None:
        """The same channel in the other room, and it is the WORSE of the two.

        An 8-bit codec decodes all 256 bytes, so nothing can reach that child as a
        surrogate: the byte the parent sent becomes an ordinary character of the
        child's codec and the command runs. The loud death the row above measures
        is therefore the LUCKY room, and this one corrupts in silence -- which is
        the argument for removing the channel rather than for characterising it.

        Found the hard way: it is why the row above was red on one leg and green
        on five, and it is the second half of BDL-UX #280.
        """
        environment, codec = a_child_whose_codec_decodes_every_byte
        byte = 0xFF
        arrives_as = bytes([byte]).decode(codec)
        smuggled = chr(0xDC00 + byte)
        source = "import sys\nsys.stdout.write(str(ord('" + smuggled + "')))\n"

        done = subprocess.run(  # noqa: S603 — fixed argv, no shell
            [sys.executable, "-c", source],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            env={**os.environ, **environment},
            check=False,
        )

        assert done.returncode == 0, done.stderr
        assert done.stdout == str(ord(arrives_as)), (
            f"the child decodes argv with {codec}, so byte {byte:#04x} should reach it as "
            f"U+{ord(arrives_as):04X}: {done.stdout!r}, {done.stderr!r}"
        )
        assert ord(arrives_as) != ord(smuggled), (
            "the character arrived unchanged, so this room delivers argv faithfully "
            "and the row has nothing to report"
        )

    def test_the_command_line_refuses_a_source_it_cannot_promise_to_carry(self) -> None:
        """The mechanism is removed rather than re-measured: no row may rebuild it.

        A future row that puts a non-ASCII source back on a command line fails
        HERE, in every room including this one, rather than on a CI leg nobody
        can enter locally.
        """
        with pytest.raises(AssertionError, match="argv"):
            _run_under(_ASCII_ENV, [sys.executable, "-c", _RICH_WRITE_PROBE], Path.cwd())

    def test_the_source_channel_hands_the_child_the_glyph_under_an_ascii_locale(
        self, ascii_locale_is_real: str
    ) -> None:
        """The positive half, and the half a Darwin machine CAN hold.

        The child's PREFERRED encoding here is ASCII -- the fixture probed it and
        skips otherwise -- so a channel that read the source in the locale's codec
        would fail on this machine as well as on a leg. It does not: PEP 263 makes
        UTF-8 a script's default source encoding, on stdin exactly as on disk.

        The child answers with a name rather than with the glyph, because printing
        it would make this row a second measurement of the console policy instead
        of the first measurement of the channel.
        """
        answer = "'arrived' if '" + _TOLERANCE_GLYPH + "' == chr(0xb1) else 'mangled'"
        source = "import sys\nsys.stdout.write(" + answer + ")\n"

        done = _run_source_under(_ASCII_ENV, source, Path.cwd())

        assert done.returncode == 0, f"preferred={ascii_locale_is_real}: {done.stderr}"
        assert done.stdout == "arrived", done.stdout


class TestTheStreamPolicyDoesOnlyWhatItSays:
    """``tolerate_unencodable_output`` is applied to every run, so it needs pinning."""

    def test_a_strict_stream_is_relaxed_and_reported(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        target = tmp_path / "out.txt"
        monkeypatch.delenv("PYTHONIOENCODING", raising=False)
        with target.open("w", encoding="ascii", errors="strict") as stream:
            relaxed = tolerate_unencodable_output([stream])

            assert relaxed == (str(target),)
            assert stream.errors == TOLERANT_ERRORS
            stream.write("\u2192")  # would raise under `strict`

        assert r"\u2192" in target.read_text(encoding="ascii")

    def test_the_c_locales_own_handler_is_a_default_and_is_relaxed_too(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """``surrogateescape`` is what CPython hands stdout under C/POSIX.

        Nobody chose it, and it still raises on an ordinary non-ASCII character
        because it re-encodes lone surrogates and nothing else. Treating it as
        an operator's decision is what let ``beadloom docs audit`` exit 1 in
        that room.
        """
        target = tmp_path / "out.txt"
        monkeypatch.delenv("PYTHONIOENCODING", raising=False)
        with target.open("w", encoding="ascii", errors="surrogateescape") as stream:
            relaxed = tolerate_unencodable_output([stream])

            assert relaxed == (str(target),)
            assert stream.errors == TOLERANT_ERRORS
            stream.write(_TOLERANCE_GLYPH)  # would raise under `surrogateescape`

        assert r"\xb1" in target.read_text(encoding="ascii")

    def test_an_explicit_handler_outranks_ours(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """An operator's ``PYTHONIOENCODING=...:replace`` is a decision, not a default."""
        target = tmp_path / "out.txt"
        monkeypatch.delenv("PYTHONIOENCODING", raising=False)
        with target.open("w", encoding="ascii", errors="replace") as stream:
            assert tolerate_unencodable_output([stream]) == ()
            assert stream.errors == "replace"

    def test_the_operator_can_still_ask_for_the_handler_the_image_also_gives(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """``surrogateescape`` is a default in one channel and a decision in the other.

        The handler name alone cannot tell them apart, so the variable is read:
        ``PYTHONIOENCODING`` is the one way an operator states a handler for the
        standard streams, and an operator piping byte-exact names asks for
        exactly this one.
        """
        target = tmp_path / "out.txt"
        monkeypatch.setenv("PYTHONIOENCODING", "utf-8:surrogateescape")
        with target.open("w", encoding="ascii", errors="surrogateescape") as stream:
            assert tolerate_unencodable_output([stream]) == ()
            assert stream.errors == "surrogateescape"

    def test_a_codec_without_a_handler_is_not_a_choice_of_handler(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """``PYTHONIOENCODING=utf-8`` names a codec and leaves the handler to CPython."""
        target = tmp_path / "out.txt"
        monkeypatch.setenv("PYTHONIOENCODING", "utf-8")
        with target.open("w", encoding="ascii", errors="strict") as stream:
            assert tolerate_unencodable_output([stream]) == (str(target),)
            assert stream.errors == TOLERANT_ERRORS

    def test_a_stream_that_cannot_be_reconfigured_is_left_alone(self) -> None:
        """Click's runner, a captured pipe: no ``reconfigure``, and no crash."""
        buffer = io.StringIO()

        assert tolerate_unencodable_output([buffer]) == ()

    def test_the_codec_is_never_changed(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The terminal's encoding belongs to the operator; only the handler moves."""
        target = tmp_path / "out.txt"
        monkeypatch.delenv("PYTHONIOENCODING", raising=False)
        with target.open("w", encoding="ascii", errors="strict") as stream:
            tolerate_unencodable_output([stream])

            assert stream.encoding == "ascii"


def _git_project(tmp_path: Path) -> Path:
    """A repository that is **not** Beadloom, with somewhere to install a hook.

    The project axis of ONE PLATFORM IS NOT VERIFIED (``tests.support.adopter_project``,
    added by BDL-061.58): ``install-hooks`` writes into somebody else's tree, and
    a guarantee measured only on this repository is a guarantee about this
    repository. A TypeScript service is used deliberately — nothing about its
    manifest, its stack or its version can make us accidentally right.
    """
    project = tmp_path / "orders-web"
    typescript_project(project)
    run_git(project, "init", "-q")
    return project


class TestTheGeneratedArtifactsSurviveANonUtf8Locale:
    """The end-to-end half: the real CLI, a real subprocess, a real ASCII locale."""

    @pytest.mark.skipif(
        not Path(_BEADLOOM).exists(), reason="beadloom console script not installed"
    )
    def test_install_hooks_writes_a_utf8_hook_under_an_ascii_locale(
        self, tmp_path: Path, ascii_locale_is_real: str
    ) -> None:
        """The hook an adopter keeps is UTF-8 wherever it was generated.

        Its template contains an em dash, so on an ASCII image the write raises and
        the command aborts; on an 8-bit image it lands as a mojibake byte inside an
        executable script. Both are the file *we* generate, not the user's prose.
        """
        project = _git_project(tmp_path)
        done = _run_under(
            _ASCII_ENV, [_BEADLOOM, "install-hooks", "--project", str(project)], tmp_path
        )

        assert done.returncode == 0, (
            f"install-hooks failed under preferred={ascii_locale_is_real}: "
            f"{done.stdout}{done.stderr}"
        )
        hook = project / ".git" / "hooks" / "pre-commit"
        assert hook.exists(), "no pre-commit hook was written"
        hook.read_bytes().decode("utf-8")  # raises if the codec was the image's

    @pytest.mark.skipif(
        not Path(_BEADLOOM).exists(), reason="beadloom console script not installed"
    )
    def test_the_hook_is_byte_identical_to_the_one_a_utf8_image_writes(
        self, tmp_path: Path, ascii_locale_is_real: str
    ) -> None:
        """The artifact is a function of its inputs, not of the machine that ran us."""
        ascii_project = _git_project(tmp_path / "a")
        utf8_project = _git_project(tmp_path / "b")

        _run_under(
            _ASCII_ENV, [_BEADLOOM, "install-hooks", "--project", str(ascii_project)], tmp_path
        )
        _run_under(
            {"LC_ALL": "C.UTF-8", "PYTHONUTF8": "1"},
            [_BEADLOOM, "install-hooks", "--project", str(utf8_project)],
            tmp_path,
        )

        under_ascii = (ascii_project / ".git" / "hooks" / "pre-commit").read_bytes()
        under_utf8 = (utf8_project / ".git" / "hooks" / "pre-commit").read_bytes()
        assert under_ascii == under_utf8, "the installed hook differs by locale"


class TestNothingInThePackageAsksTheImageForACodecAtRuntime:
    """``PYTHONWARNDEFAULTENCODING`` reaches sites whose content is ASCII *today*."""

    @pytest.mark.skipif(
        not Path(_BEADLOOM).exists(), reason="beadloom console script not installed"
    )
    def test_a_real_run_emits_no_encoding_warning_from_our_own_modules(
        self, tmp_path: Path
    ) -> None:
        """CPython names every unencoded text-I/O site; we own the ones under `beadloom/`.

        Third-party frames are excluded deliberately — a dependency's default is not
        ours to fix here, and including it would make this test about `click`.
        """
        project = _git_project(tmp_path)
        done = _run_under(
            {"PYTHONWARNDEFAULTENCODING": "1", "PYTHONWARNINGS": "always::EncodingWarning"},
            [_BEADLOOM, "install-hooks", "--project", str(project)],
            tmp_path,
        )
        ours = [
            line
            for line in done.stderr.splitlines()
            if "EncodingWarning" in line and f"{os.sep}beadloom{os.sep}" in line
        ]
        assert not ours, "our own modules asked the image for a codec:\n" + "\n".join(ours)


class TestTheFilesystemNamePredicateHasItsOwnContract:
    """:mod:`tests.support.filesystem_names` decides ~36 rows, so it needs proving itself."""

    @pytest.mark.parametrize(
        ("codec", "expected"),
        [("utf-8", True), ("latin-1", False), ("ascii", False)],
    )
    def test_the_predicate_follows_the_codec_it_is_given(
        self, monkeypatch: pytest.MonkeyPatch, codec: str, expected: bool
    ) -> None:
        """Injected rather than arranged: macOS cannot be given an ASCII filesystem."""
        monkeypatch.setattr(filesystem_names, "filesystem_encoding", lambda: codec)

        assert filesystem_names.filesystem_can_name("src/файл.py") is expected

    def test_a_round_trippable_byte_is_still_nameable(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """The half that must NOT be refused: a lone surrogate names a real file.

        ``os.fsencode`` carries it back to the byte it came from, so a predicate
        that called it unnameable would invert four rows that are about exactly
        that (``src/`` + a lone surrogate + ``.py``).
        """
        monkeypatch.setattr(filesystem_names, "filesystem_encoding", lambda: "ascii")

        assert filesystem_names.filesystem_can_name(_LONE_SURROGATE_NAME) is True

    def test_the_delivered_form_carries_the_same_bytes_on_any_image(self) -> None:
        """What every rewritten fixture depends on, asserted rather than assumed.

        On a UTF-8 image this is the identity; on an ASCII one the returned string
        is surrogate-escaped and ``os.fsencode`` puts the original UTF-8 bytes
        back. Either way the child process, the branch and the directory see the
        same bytes, which is why the assertions in those tests did not move.
        """
        for name in ("features/тест", "Иван Петров", "проект", "日本語-ø"):
            delivered = filesystem_names.as_the_process_receives(name)

            assert os.fsencode(delivered) == name.encode("utf-8"), name

    def test_the_predicate_agrees_with_the_criterion_the_product_applies(self) -> None:
        """Two independent routes to the same answer on the image running this.

        The predicate asks the codec by name; the product calls ``os.fsencode``.
        They must not drift — if they did, the rows would assert a refusal the
        product does not make, or accept one it does.
        """
        names = (
            "src/app.py",
            "src/файл.py",
            "src/" + chr(0x1F600) + ".py",
            _LONE_SURROGATE_NAME,
        )
        for name in names:
            try:
                os.fsencode(name)
            except UnicodeEncodeError:
                product_can = False
            else:
                product_can = True

            assert filesystem_names.filesystem_can_name(name) is product_can, name


class TestTheInstrumentItselfIsHonest:
    """A probe that cannot report a non-UTF-8 image would make every skip above a lie."""

    def test_the_probe_reports_this_interpreters_own_encoding(self) -> None:
        assert (
            _preferred_encoding_under({}) == codecs.lookup(locale.getpreferredencoding(False)).name
        )
