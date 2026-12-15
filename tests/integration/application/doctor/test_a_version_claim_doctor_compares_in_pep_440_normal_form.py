"""Doctor compares the version claim and the declared version in PEP 440 normal form (#503).

``beadloom-uhbd``. Measured on 2026-10-28 at ``e4f26e35``: under a ``[tool.hatch.version]``
``path`` holding ``__version__ = "1.0.0-rc1"`` a claim of ``1.0.0rc1``, the name hatchling
1.32.4 gives the wheel, read ``Version drift: CLAUDE.md claims 1.0.0, this project declares
1.0.0-rc1``: the declared version was the text as written, and the claim was read only as far as
its ``X.Y.Z`` (``1.0.0``), so ``setup-rules --refresh`` and doctor could not agree over a
pre-release however the line was written. Over a triple-quoted ``__version__`` holding
``1.0.0``, a module hatch cannot build from, doctor compared the claim with ``"``.

The declared version is now its normal form, and the claim is read whole: the token the line
gives after ``**Current version:**``, a trailing ``.``, ``,``, ``;``, ``:`` or ``)`` left out. A
claim matches when it is the declared text, or when the declared version is a PEP 440 normal form
and the claim is a spelling of it. A ``package.json`` or ``Cargo.toml`` version, which follows
no PEP 440, is compared as written. A declared text PEP 440 does not accept is named and not
compared.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_MODULE = "src/app/__init__.py"
_HATCH = (
    '[project]\nname = "app"\ndynamic = ["version"]\n\n'
    '[tool.hatch.version]\npath = "src/app/__init__.py"\n'
)
_NOT_FOLLOWED = (
    "CLAUDE.md claims version {claim}; pyproject.toml declares a dynamic version Beadloom did "
    "not follow ({reason}) — not verified."
)
_NOT_READ = "CLAUDE.md claims version {claim}; Beadloom could not read {files} — not verified."


def _rows(root: Path, files: dict[str, str], claim_line: str) -> list[Check]:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(claim_line, encoding="utf-8")
    return [c for c in _check_agent_instructions(root) if c.name == "agent_instructions_version"]


def _row(root: Path, module: str, claim: str) -> Check:
    files = {"pyproject.toml": _HATCH, _MODULE: module}
    (row,) = _rows(root, files, f"- **Current version:** {claim}\n")
    return row


def _static_row(root: Path, version: str, claim: str) -> Check:
    files = {"pyproject.toml": f'[project]\nname = "app"\nversion = "{version}"\n'}
    (row,) = _rows(root, files, f"- **Current version:** {claim}\n")
    return row


class TestTheTwoMeasuredModules:
    def test_a_hyphenated_pre_release_matches_the_claim_of_its_normal_form(
        self, tmp_path: Path
    ) -> None:
        row = _row(tmp_path, '__version__ = "1.0.0-rc1"\n', "1.0.0rc1")

        assert (row.severity, row.description) == (
            Severity.OK,
            "Version claim matches: 1.0.0rc1",
        )

    def test_a_triple_quoted_literal_is_named_not_compared(self, tmp_path: Path) -> None:
        row = _row(tmp_path, '__version__ = """1.0.0"""\n', "1.0.0")

        assert (row.severity, row.description) == (
            Severity.INFO,
            _NOT_FOLLOWED.format(
                claim="1.0.0",
                reason='the version `"` read from src/app/__init__.py is not a PEP 440 version',
            ),
        )


class TestTheClaim:
    @pytest.mark.parametrize(
        ("claim", "declared"),
        [
            pytest.param("1.0.0-rc1", "1.0.0rc1", id="claim-hyphenated"),
            pytest.param("1.0.0RC1", "1.0.0rc1", id="claim-upper-case"),
            pytest.param("v1.0.0", "1.0.0", id="claim-leading-v"),
            pytest.param("1.0rc1", "1.0rc1", id="claim-two-components"),
            pytest.param("1!1.0.0", "1!1.0.0", id="claim-epoch"),
            pytest.param("1.0.0+local", "1.0.0+local", id="claim-local"),
            pytest.param("1.0.0.post1", "1.0.0.post1", id="claim-post"),
        ],
    )
    def test_a_claim_in_any_spelling_of_the_version_matches(
        self, tmp_path: Path, claim: str, declared: str
    ) -> None:
        row = _static_row(tmp_path, declared, claim)

        assert (row.severity, row.description) == (
            Severity.OK,
            f"Version claim matches: {declared}",
        )

    def test_a_pre_release_claim_is_not_read_as_its_release(self, tmp_path: Path) -> None:
        row = _static_row(tmp_path, "1.0.0", "1.0.0rc1")

        assert (row.severity, row.description) == (
            Severity.WARNING,
            "Version drift: CLAUDE.md claims 1.0.0rc1, this project declares 1.0.0",
        )

    def test_a_claim_differing_by_a_trailing_zero_still_drifts(self, tmp_path: Path) -> None:
        row = _static_row(tmp_path, "1.0.0", "1.0")

        assert (row.severity, row.description) == (
            Severity.WARNING,
            "Version drift: CLAUDE.md claims 1.0, this project declares 1.0.0",
        )

    @pytest.mark.parametrize(
        "line",
        [
            pytest.param(
                "- **Current version:** 1.0.0 (released 2026-10-28)\n", id="trailing-text"
            ),
            pytest.param("- **Current version:** 1.0.0.\n", id="trailing-period"),
        ],
    )
    def test_text_after_the_version_is_no_part_of_the_claim(
        self, tmp_path: Path, line: str
    ) -> None:
        files = {"pyproject.toml": '[project]\nname = "app"\nversion = "1.0.0"\n'}
        (row,) = _rows(tmp_path, files, line)

        assert (row.severity, row.description) == (Severity.OK, "Version claim matches: 1.0.0")

    def test_a_claim_that_is_no_version_gives_no_row(self, tmp_path: Path) -> None:
        files = {"pyproject.toml": '[project]\nname = "app"\nversion = "1.0.0"\n'}

        assert _rows(tmp_path, files, "- **Current version:** latest\n") == []


class TestADeclaredTextThatIsNoVersion:
    def test_a_static_text_names_pyproject_as_not_read(self, tmp_path: Path) -> None:
        row = _static_row(tmp_path, "1.0.0-", "1.0.0")

        assert (row.severity, row.description) == (
            Severity.INFO,
            _NOT_READ.format(
                claim="1.0.0",
                files="pyproject.toml (the version `1.0.0-` in [project] is not a PEP 440 "
                "version)",
            ),
        )

    def test_a_setuptools_attr_text_is_named_not_followed(self, tmp_path: Path) -> None:
        pyproject = (
            '[project]\nname = "app"\ndynamic = ["version"]\n\n'
            '[tool.setuptools.dynamic]\nversion = {attr = "app.__version__"}\n'
        )
        files = {"pyproject.toml": pyproject, _MODULE: '__version__ = "not-a-version"\n'}
        (row,) = _rows(tmp_path, files, "- **Current version:** 1.0.0\n")

        assert (row.severity, row.description) == (
            Severity.INFO,
            _NOT_FOLLOWED.format(
                claim="1.0.0",
                reason="the version `not-a-version` read from src/app/__init__.py is not a "
                "PEP 440 version",
            ),
        )


class TestTheManifestsWithNoPep440:
    def test_a_package_json_pre_release_is_compared_as_written(self, tmp_path: Path) -> None:
        files = {"package.json": '{"version": "1.0.0-rc.1"}'}
        (row,) = _rows(tmp_path, files, "- **Current version:** 1.0.0-rc.1\n")

        assert (row.severity, row.description) == (
            Severity.OK,
            "Version claim matches: 1.0.0-rc.1",
        )

    def test_a_package_json_pre_release_is_not_matched_by_its_pep_440_spelling(
        self, tmp_path: Path
    ) -> None:
        files = {"package.json": '{"version": "1.0.0-rc1"}'}
        (row,) = _rows(tmp_path, files, "- **Current version:** 1.0.0rc1\n")

        assert (row.severity, row.description) == (
            Severity.WARNING,
            "Version drift: CLAUDE.md claims 1.0.0rc1, this project declares 1.0.0-rc1",
        )
