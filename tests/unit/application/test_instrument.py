"""BDL-UX #374 (``beadloom-ub74``): the beadloom a verdict is measured by, and the other one.

Measured on this clone on 2026-10-21: a ``uv tool install`` of the released 9.0.0 put
``~/.local/bin/beadloom`` ahead of ``.venv/bin`` on PATH, and for an hour every plain
``beadloom`` call measured the branch's tree with the released code. Nothing said so,
because no verdict named the beadloom that produced it and both read ``9.0.0``: the
version alone cannot tell the two apart, the import path can.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

import beadloom
from beadloom.application.instrument import (
    Instrument,
    measure_instrument,
    project_environment_beadloom,
    running_instrument,
)
from tests.support.project_environment import fake_project_environment

if TYPE_CHECKING:
    import pytest

_RUNNING_PATH = Path(beadloom.__file__).resolve().parent


class TestTheRunningInstrument:
    def test_it_names_the_version_and_the_import_path(self) -> None:
        instrument = running_instrument()
        assert instrument.version == beadloom.__version__
        assert instrument.path == str(_RUNNING_PATH)
        assert instrument.line == f"beadloom {beadloom.__version__} from {_RUNNING_PATH}"

    def test_a_verdict_line_names_it_after_the_verdict(self) -> None:
        instrument = Instrument(version="1.2.3", path="/opt/beadloom")
        assert (
            instrument.measured("0 path(s) outside the axes.")
            == "0 path(s) outside the axes; measured by beadloom 1.2.3 from /opt/beadloom"
        )

    def test_the_json_key_carries_version_path_and_no_mismatch(self) -> None:
        payload = Instrument(version="1.2.3", path="/opt/beadloom").payload()
        assert payload == {"version": "1.2.3", "path": "/opt/beadloom", "mismatch": None}


class TestTheProjectEnvironment:
    def test_a_project_without_an_environment_has_no_mismatch(self, tmp_path: Path) -> None:
        assert project_environment_beadloom(tmp_path) is None
        instrument = measure_instrument(tmp_path)
        assert instrument.mismatch is None
        assert instrument.mismatch_line is None

    def test_an_environment_whose_beadloom_imports_elsewhere_is_a_mismatch(
        self, tmp_path: Path
    ) -> None:
        elsewhere = tmp_path / "elsewhere" / "beadloom"
        executable = fake_project_environment(tmp_path, imports_from=elsewhere)
        instrument = measure_instrument(tmp_path)
        assert instrument.mismatch is not None
        assert instrument.mismatch.executable == str(executable)
        assert instrument.mismatch.path == str(elsewhere.resolve())
        line = instrument.mismatch_line
        assert line is not None
        assert "\n" not in line
        assert instrument.line in line
        assert str(executable) in line
        assert str(elsewhere.resolve()) in line
        assert instrument.payload()["mismatch"] == {
            "executable": str(executable),
            "path": str(elsewhere.resolve()),
            "reason": None,
        }

    def test_an_environment_that_imports_this_beadloom_is_no_mismatch(
        self, tmp_path: Path
    ) -> None:
        fake_project_environment(tmp_path, imports_from=_RUNNING_PATH)
        assert measure_instrument(tmp_path).mismatch is None

    def test_an_environment_whose_answer_cannot_be_read_is_named_as_unread(
        self, tmp_path: Path
    ) -> None:
        executable = fake_project_environment(tmp_path, imports_from=None)
        mismatch = measure_instrument(tmp_path).mismatch
        assert mismatch is not None
        assert mismatch.executable == str(executable)
        assert mismatch.path is None
        assert mismatch.reason
        line = measure_instrument(tmp_path).mismatch_line
        assert line is not None
        assert "could not be read" in line

    def test_the_environment_this_beadloom_runs_in_is_not_asked(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # The fake interpreter would report another path; it is never run, because the
        # running interpreter IS that environment's.
        fake_project_environment(tmp_path, imports_from=tmp_path / "elsewhere")
        monkeypatch.setattr(sys, "prefix", str(tmp_path / ".venv"))
        assert measure_instrument(tmp_path).mismatch is None
