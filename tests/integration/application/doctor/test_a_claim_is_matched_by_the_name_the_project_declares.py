"""Doctor matches a stack or test-framework claim by the name the project declares (#473).

``beadloom-geso``. Measured at ``401bb164``: a CLAUDE.md claiming ``jest for this project``
over a ``pyproject.toml`` that declares only ``pytest`` read
``[ok] Test framework claim is declared by this project: jest for this project``, because the
claim's word ``project`` occurs in the manifest's ``[project]`` header; a stack claim was
matched the same way in the other direction, the declared ``python`` found inside
``pythonic``. A claim now reads ``OK`` only when a name the project declares occurs in it as a
whole word, case-insensitively, and the ``OK`` row names what it found.

A check reads names, not grammar: ``Rust, not python`` names ``python`` and reads ``OK`` — the
coordinator's judgement for the owner, pinned here so a change to it is a decision.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.application.doctor import Check, Severity, _check_agent_instructions

if TYPE_CHECKING:
    from pathlib import Path

_PYPROJECT = '[project]\nname = "metrics-desk"\nversion = "1.2.3"\ndependencies = ["pytest>=8"]\n'
_FLOW = "tools:\n- claude\narchitecture:\n- ddd\nstack:\n- python\n"


def _project(root: Path, *, stack: str, tests: str, pyproject: str = _PYPROJECT) -> Path:
    (root / "pyproject.toml").write_text(pyproject, encoding="utf-8")
    (root / ".beadloom").mkdir()
    (root / ".beadloom" / "flow.yml").write_text(_FLOW, encoding="utf-8")
    (root / ".claude").mkdir()
    (root / ".claude" / "CLAUDE.md").write_text(
        f"# Instructions\n\n- **Stack:** {stack}\n- **Tests:** {tests}\n", encoding="utf-8"
    )
    return root


def _row(checks: list[Check], name: str) -> Check:
    (row,) = [c for c in checks if c.name == name]
    return row


class TestTheTestFrameworkClaim:
    def test_project_in_the_project_table_is_no_framework(self, tmp_path: Path) -> None:
        """The #473 row: `project` occurs in `[project]`, and the claim names no pytest."""
        root = _project(tmp_path, stack="Python", tests="jest for this project")

        row = _row(_check_agent_instructions(root), "agent_instructions_test_framework")

        assert row.severity is Severity.WARNING
        assert row.description == (
            "Test framework claim names nothing this project declares: jest for this project "
            "(declared: pytest)"
        )

    def test_a_declared_name_inside_a_longer_word_is_no_match(self, tmp_path: Path) -> None:
        """`jest` is not `pytest`: a manifest declaring `jest` is not named by `pytest`."""
        (tmp_path / "package.json").write_text(
            '{"name": "web", "devDependencies": {"jest": "^29"}}', encoding="utf-8"
        )
        root = _project(tmp_path, stack="Python", tests="pytest", pyproject="")
        (root / "pyproject.toml").unlink()

        row = _row(_check_agent_instructions(root), "agent_instructions_test_framework")

        assert row.severity is Severity.WARNING
        assert row.description.endswith("pytest (declared: jest)")

    def test_the_ok_row_names_the_declared_names_it_found(self, tmp_path: Path) -> None:
        pyproject = (
            '[project]\nname = "svc"\ndependencies = ["click"]\n\n'
            '[project.optional-dependencies]\ndev = ["pytest", "pytest-cov"]\n'
        )
        root = _project(tmp_path, stack="Python", tests="PyTest + pytest-cov", pyproject=pyproject)

        row = _row(_check_agent_instructions(root), "agent_instructions_test_framework")

        assert row.severity is Severity.OK
        assert row.description == (
            "Test framework claim is declared by this project: pytest, pytest-cov"
        )

    def test_the_ok_fixture_s_row_is_unchanged(self, tmp_path: Path) -> None:
        root = _project(tmp_path, stack="Python", tests="pytest")

        row = _row(_check_agent_instructions(root), "agent_instructions_test_framework")

        assert (row.severity, row.description) == (
            Severity.OK,
            "Test framework claim is declared by this project: pytest",
        )

    def test_a_manifest_that_declares_nothing_names_that(self, tmp_path: Path) -> None:
        pyproject = '[project]\nname = "svc"\nversion = "1.0.0"\n'
        root = _project(tmp_path, stack="Python", tests="pytest", pyproject=pyproject)

        row = _row(_check_agent_instructions(root), "agent_instructions_test_framework")

        assert row.severity is Severity.WARNING
        assert row.description == (
            "Test framework claim names nothing this project declares: pytest "
            "(declared: no dependency)"
        )


class TestTheStackClaim:
    def test_the_declared_name_inside_another_word_is_no_match(self, tmp_path: Path) -> None:
        root = _project(tmp_path, stack="Rust with pythonic bindings", tests="pytest")

        row = _row(_check_agent_instructions(root), "agent_instructions_stack")

        assert row.severity is Severity.WARNING
        assert row.description == (
            "Stack claim does not mention the declared stack: python "
            "(the claim: Rust with pythonic bindings)"
        )

    def test_a_negation_beside_the_declared_name_still_names_it(self, tmp_path: Path) -> None:
        """Out of #473's class by the coordinator's judgement: a check reads names."""
        root = _project(tmp_path, stack="Rust, not python", tests="pytest")

        row = _row(_check_agent_instructions(root), "agent_instructions_stack")

        assert (row.severity, row.description) == (
            Severity.OK,
            "Stack claim covers the declared stack: python.",
        )

    def test_the_ok_fixture_s_row_is_unchanged(self, tmp_path: Path) -> None:
        root = _project(tmp_path, stack="Python", tests="pytest")

        row = _row(_check_agent_instructions(root), "agent_instructions_stack")

        assert (row.severity, row.description) == (
            Severity.OK,
            "Stack claim covers the declared stack: python.",
        )
