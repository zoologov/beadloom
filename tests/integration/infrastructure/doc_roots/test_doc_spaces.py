"""Unit tests for the three documentation spaces (BDL-061 S5).

Two halves, matching the two modules: the vocabulary and roots
(``infrastructure/doc_roots.py``), and the TO-BE -> AS-IS relation
(``application/doc_spaces.py``).

The adopter half is not decoration. Every check in this epic has measured
Beadloom measuring Beadloom, and a classification that reads correct here
because our own layout happens to match the default is exactly the class
``tests/support/adopter_project.py`` was built to catch — so the relation is exercised
against a TypeScript project with its own tree and no ``.claude/`` at all.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pytest
import yaml
from click.testing import CliRunner

from beadloom.application.active_table import discover_active_files
from beadloom.application.doc_spaces import (
    FINDING_CONFIG,
    FINDING_NO_AS_IS,
    FINDING_WORKING_CONTRADICTED,
    FINDING_WORKING_INERT,
    SpacesReport,
    beads_by_epic,
    check_spaces,
    jsonl_records,
    read_epic_intents,
)
from beadloom.application.intent_reader import read_intent
from beadloom.application.reindex import reindex
from beadloom.application.work.policy import InvalidPolicyError, read_policy
from beadloom.context_oracle.intent import REASON_CONFIG_ERROR
from beadloom.infrastructure.db import readonly_connection
from beadloom.infrastructure.doc_roots import (
    SPACE_AS_IS,
    SPACE_TO_BE,
    SPACE_WORKING,
    default_doc_spaces,
    document_kind,
    resolve_doc_spaces,
    work_features,
)
from beadloom.services.cli import main
from tests.support.adopter_project import typescript_project

if TYPE_CHECKING:
    from os import stat_result
    from pathlib import Path

_EPICS = ".claude/development/docs/features"


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _config(root: Path, block: dict[str, object]) -> None:
    _write(root, ".beadloom/config.yml", yaml.safe_dump({"doc_roots": block}))


def _context(refs: str) -> str:
    return f"# CONTEXT\n\n## Goal\n\nShip it.\n\n## Related Files\n\n{refs}\n"


def _indexed_intent(project: Path) -> set[str]:
    assert not reindex(project).errors
    with readonly_connection(project / ".beadloom/beadloom.db") as conn:
        return {row[0] for row in conn.execute("SELECT path FROM docs WHERE space='to_be'")}


def _report(root: Path, **kwargs: object) -> SpacesReport:
    return check_spaces(
        root,
        spaces=resolve_doc_spaces(root),
        known_refs=frozenset(kwargs.get("known", ())),  # type: ignore[arg-type]
        documented_refs=frozenset(kwargs.get("documented", ())),  # type: ignore[arg-type]
        declared_doc_paths=frozenset(kwargs.get("declared", ())),  # type: ignore[arg-type]
        beads_by_epic=kwargs.get("beads"),  # type: ignore[arg-type]
    )


class TestDocumentKind:
    def test_stem_is_the_kind(self) -> None:
        assert document_kind("docs/features/X/PRD.md") == "PRD"

    def test_windows_separator_is_a_separator(self) -> None:
        assert document_kind(r".claude\x\ACTIVE.md") == "ACTIVE"

    def test_a_dotfile_with_no_suffix_is_its_own_name(self) -> None:
        assert document_kind("ROADMAP") == "ROADMAP"


class TestSpaceOf:
    def test_kind_beats_root(self) -> None:
        """ACTIVE.md lives INSIDE the TO-BE tree; kind is what decides."""
        spaces = default_doc_spaces()
        assert spaces.space_of(f"{_EPICS}/BDL-1/ACTIVE.md") == SPACE_WORKING
        assert spaces.space_of(f"{_EPICS}/BDL-1/PRD.md") == SPACE_TO_BE

    def test_case_does_not_make_a_second_vocabulary(self) -> None:
        assert default_doc_spaces().space_of("planning/prd.md") == SPACE_TO_BE

    def test_a_recursive_root_matches_its_own_top_level(self) -> None:
        """``docs/**/*.md`` must classify ``docs/x.md``; ``Path.glob`` finds it.

        A document a root glob FINDS and the classifier then puts in no space is
        the check disagreeing with itself, and it would silently drop the file
        from every population.
        """
        assert default_doc_spaces().space_of("docs/architecture.md") == SPACE_AS_IS

    def test_a_document_in_no_root_and_no_kind_is_unclassified(self) -> None:
        assert default_doc_spaces().space_of("vendor/lib/notes.md") is None


class TestConfiguredRoots:
    def test_overlapping_globs_keep_one_placement_in_report_and_index(
        self, tmp_path: Path
    ) -> None:
        _config(
            tmp_path,
            {
                "to_be": {"roots": ["./outline/*/*.md", "outline/[AB]*/*.md"]},
                "working": {"roots": ["./outline/B*/*.md"]},
            },
        )
        for name in ("A1/notes.md", "B1/notes.md", "B1/PLAN.md", "A1/ACTIVE.md"):
            _write(tmp_path, "outline/" + name, "# Inventory\n")
        spaces = resolve_doc_spaces(tmp_path)
        assert not spaces.config_errors
        report = spaces.classify(tmp_path)
        for space, names in (
            (SPACE_TO_BE, ["A1/notes.md", "B1/PLAN.md"]),
            (SPACE_WORKING, ["A1/ACTIVE.md", "B1/notes.md"]),
            (SPACE_AS_IS, []),
        ):
            expected = [tmp_path / "outline" / name for name in names]
            assert spaces.documents_in(tmp_path, space) == expected
            assert list(report.by_space[space]) == expected
        assert _indexed_intent(tmp_path) == {"outline/A1/notes.md", "outline/B1/PLAN.md"}

    def test_roots_move(self, tmp_path: Path) -> None:
        _config(tmp_path, {"to_be": {"roots": ["planning/*/*.md"]}})
        _write(tmp_path, "planning/RIDE-9/CONTEXT.md", _context("`x`"))
        _write(tmp_path, f"{_EPICS}/DECOY/CONTEXT.md", _context("`x`"))
        found = [
            p.as_posix() for p in resolve_doc_spaces(tmp_path).documents_in(tmp_path, SPACE_TO_BE)
        ]
        assert any("planning/RIDE-9" in p for p in found)
        assert not any("DECOY" in p for p in found)

    def test_an_empty_list_is_a_declaration_not_a_default(self, tmp_path: Path) -> None:
        _config(tmp_path, {"to_be": {"roots": []}})
        assert resolve_doc_spaces(tmp_path).roots[SPACE_TO_BE] == ()

    def test_an_unknown_space_is_a_config_error(self, tmp_path: Path) -> None:
        _config(tmp_path, {"todo": {"roots": ["x/*.md"]}})
        errors = resolve_doc_spaces(tmp_path).config_errors
        assert any("not a documentation space" in e for e in errors)

    def test_a_malformed_block_does_not_raise(self, tmp_path: Path) -> None:
        _write(tmp_path, ".beadloom/config.yml", yaml.safe_dump({"doc_roots": ["a"]}))
        spaces = resolve_doc_spaces(tmp_path)
        assert spaces.config_errors
        assert spaces.roots[SPACE_AS_IS] == default_doc_spaces().roots[SPACE_AS_IS]

    def test_no_config_file_is_the_shipped_default(self, tmp_path: Path) -> None:
        assert resolve_doc_spaces(tmp_path).roots == default_doc_spaces().roots

    @pytest.mark.parametrize(
        "broken",
        [
            b"architecture: [",
            b"private: !PRIVATE_VALUE example",
            b"private: PRIVATE_VALUE\xff",
            b"private: 2001-13-45",
            b"private: " + b"[" * 2000,
            b"tools: !!bool private-fixture",
            b"tools: !!timestamp private-fixture",
            b"tools: !!int ''",
            b"tools: !!timestamp {=: PRIVATE}",
            b"tools: " + b"1:" * 175 + b"1.0",
        ],
        ids=[
            "syntax",
            "tag",
            "utf8",
            "date",
            "nesting",
            "bool",
            "timestamp",
            "int",
            "timestamp-mapping",
            "float-overflow",
        ],
    )
    def test_unreadable_flow_cannot_authorise_legacy_roots(
        self, tmp_path: Path, broken: bytes
    ) -> None:
        _config(tmp_path, {})
        (tmp_path / ".beadloom/flow.yml").write_bytes(broken)
        # A writer would interpret None as permission to use the former root.
        with pytest.raises(ValueError, match=r"flow\.yml") as error:
            work_features(tmp_path)
        assert "PRIVATE" not in str(error.value)
        assert "private-fixture" not in str(error.value)
        # config-check reports flow.yml. Do not blame config.yml or search old roots.
        spaces = resolve_doc_spaces(tmp_path)
        assert not spaces.config_errors
        assert spaces.roots[SPACE_TO_BE] == ()

    def test_denied_workflow_read_hides_os_details(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _config(tmp_path, {})
        target = tmp_path / ".beadloom/flow.yml"
        target.write_text("work: {version: 1}", encoding="utf-8")
        read = type(target).read_text

        def guarded(path: Path, *, encoding: str) -> str:
            if path == target:
                raise PermissionError("PRIVATE_VALUE")
            return read(path, encoding=encoding)

        monkeypatch.setattr(type(target), "read_text", guarded)
        with pytest.raises(ValueError, match=r"flow\.yml") as error:
            work_features(tmp_path)
        assert "PRIVATE_VALUE" not in str(error.value)
        spaces = resolve_doc_spaces(tmp_path)
        assert not spaces.config_errors
        assert spaces.roots[SPACE_TO_BE] == ()

    def test_only_absent_workflow_files_allow_the_legacy_root(self, tmp_path: Path) -> None:
        _config(tmp_path, {})
        target = tmp_path / ".beadloom/flow.yml"
        assert work_features(tmp_path) is None
        target.symlink_to(tmp_path / "absent")
        with pytest.raises(ValueError, match="ambiguous_root"):
            work_features(tmp_path)
        target.unlink()
        target.mkdir()
        with pytest.raises(ValueError, match=r"flow\.yml"):
            work_features(tmp_path)

    def test_bad_flow_keeps_explicit_document_roots(self, tmp_path: Path) -> None:
        _config(tmp_path, {"to_be": {"roots": ["planning/*/*.md"]}})
        _write(tmp_path, ".beadloom/flow.yml", "architecture: [")
        spaces = resolve_doc_spaces(tmp_path)
        assert spaces.roots[SPACE_TO_BE] == ("planning/*/*.md",)
        assert not spaces.config_errors

    @pytest.mark.parametrize("filename", ["config.yml", "flow.yml"])
    @pytest.mark.parametrize("body", ["null", "[]", "false", "1: PRIVATE", "- work: {}"])
    def test_only_text_keyed_mappings_can_exclude_a_binding(
        self, tmp_path: Path, filename: str, body: str
    ) -> None:
        _write(tmp_path, f".beadloom/{filename}", body)
        with pytest.raises(ValueError) as error:
            work_features(tmp_path)
        assert filename in str(error.value) and "PRIVATE" not in str(error.value)

    @pytest.mark.parametrize("filename", ["config.yml", "flow.yml"])
    def test_workflow_file_boundaries(self, tmp_path: Path, filename: str) -> None:
        _config(tmp_path, {})
        target = tmp_path / ".beadloom" / filename
        for empty in (b"", b" \n", b"{}"):
            target.write_bytes(empty)
            assert work_features(tmp_path) is None
        binding = b"work: {version: 1, project_id: shop, root: planning/tasks}\n#"
        target.write_bytes(binding.ljust(1_048_576, b"x"))
        assert work_features(tmp_path) == "planning/tasks"
        target.write_bytes(binding.ljust(1_048_577, b"x"))
        with pytest.raises(ValueError, match="1 MiB"):
            work_features(tmp_path)


class TestWorkflowDocumentRoots:
    _BINDING = "work: {version: 1, project_id: shop, root: plan/tasks}\n"
    _TOOLS = "tools: [claude]\narchitecture: ddd\nstack: python\n"
    _CURRENT = "plan/tasks/SHOP-1/CONTEXT.md"

    @pytest.fixture
    def project(self, tmp_path: Path) -> Path:
        _write(tmp_path, f"{_EPICS}/LEG-1/CONTEXT.md", _context("`legacy`"))
        _write(tmp_path, ".claude/development/ROADMAP.md", "# Old roadmap\n")
        _write(tmp_path, self._CURRENT, _context("`current`"))
        _write(tmp_path, "plan/ROADMAP.md", "# Roadmap\n")
        _write(tmp_path, "plan/Issues/1.md", "# Observation\n")
        return tmp_path

    @pytest.mark.parametrize(
        "root",
        [
            "planning[old]/features",
            "plan*/features",
            "plan?/features",
            "plan]/features",
            "plan/\nfeatures",
            "plan:old/features",
            "C:/features",
            "plan\\features",
            "/plan/features",
            "plan//features",
            "plan/./features",
            "plan/../features",
        ],
    )
    def test_invalid_work_root_stops_policy_active_and_discovery(
        self, project: Path, root: str
    ) -> None:
        work = {"version": 1, "project_id": "shop", "root": root}
        _write(project, ".beadloom/config.yml", yaml.safe_dump({"work": work}))
        with pytest.raises(InvalidPolicyError):
            read_policy(project)
        with pytest.raises(ValueError, match="invalid_root"):
            work_features(project)
        spaces = resolve_doc_spaces(project)
        assert spaces.config_errors == ("doc_roots: invalid_root",)
        assert spaces.roots[SPACE_TO_BE] == ()

    @pytest.mark.parametrize("source", ["flow-only", "config", "both-files"])
    def test_binding_supplies_missing_roots_to_intent_and_index(
        self, project: Path, source: str
    ) -> None:
        partial = "doc_roots: {to_be: {kinds: [CONTEXT], intent_documents: [CONTEXT.md]}}\n"
        if source != "config":
            _write(project, ".beadloom/flow.yml", self._BINDING)
        if source != "flow-only":
            config = self._BINDING + partial if source == "config" else partial
            _write(project, ".beadloom/config.yml", config)

        reading = read_intent(project, known_refs=frozenset({"legacy", "current"}))
        assert [d.document for d in reading.declarations] == [self._CURRENT]
        assert _indexed_intent(project) == {self._CURRENT, "plan/ROADMAP.md", "plan/Issues/1.md"}
        spaces = resolve_doc_spaces(project)
        assert not spaces.config_errors
        if source != "flow-only":
            assert spaces.kinds[SPACE_TO_BE] == ("CONTEXT",)
            assert spaces.intent_documents == ("CONTEXT.md",)

    @pytest.mark.parametrize(
        ("alias", "target", "suffix"),
        [
            ("plan/PRIVATE", "tasks", ""),
            ("PRIVATE", "plan", "/tasks"),
            ("plan/PRIVATE", "tasks", "/further"),
            ("plan/PRIVATE", "missing", ""),
        ],
        ids=["final", "first", "middle", "dangling"],
    )
    def test_linked_root_cannot_supply_implicit_paths(
        self, project: Path, alias: str, target: str, suffix: str
    ) -> None:
        (project / alias).symlink_to(target, target_is_directory=True)
        binding = self._BINDING.replace("plan/tasks", alias + suffix)
        _write(project, ".beadloom/flow.yml", binding)

        reading = read_intent(project, known_refs=frozenset({"legacy", "current"}))
        indexed = _indexed_intent(project)
        assert not reading.declarations and reading.unreadable_reason == REASON_CONFIG_ERROR
        assert indexed == set()
        spaces = resolve_doc_spaces(project)
        assert spaces.config_errors == ("doc_roots: invalid_root",)
        assert spaces.roots[SPACE_TO_BE] == ()
        assert (project / ".beadloom/flow.yml").read_text(encoding="utf-8") == binding
        assert (project / alias).is_symlink()

    def test_denied_planning_component_has_a_safe_diagnostic(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        _write(project, ".beadloom/flow.yml", self._BINDING)
        lstat = type(project).lstat

        def guarded(path: Path) -> stat_result:
            if path == project / "plan":
                raise PermissionError("PRIVATE")
            return lstat(path)

        monkeypatch.setattr(type(project), "lstat", guarded)
        spaces = resolve_doc_spaces(project)
        assert spaces.config_errors == ("doc_roots: invalid_root",)
        assert spaces.roots[SPACE_TO_BE] == ()

    def test_linked_binding_keeps_explicit_document_roots(self, project: Path) -> None:
        (project / "plan/alias").symlink_to("tasks", target_is_directory=True)
        config = self._BINDING.replace("plan/tasks", "plan/alias")
        config += "doc_roots: {to_be: {roots: ['plan/tasks/*/*.md']}}\n"
        _write(project, ".beadloom/config.yml", config)
        assert _indexed_intent(project) == {self._CURRENT}
        assert resolve_doc_spaces(project).config_errors == ("doc_roots: invalid_root",)

    def test_absent_planning_directories_can_be_created_later(self, project: Path) -> None:
        _write(project, ".beadloom/flow.yml", self._BINDING.replace("tasks", "new/tasks"))
        spaces = resolve_doc_spaces(project)
        assert not spaces.config_errors
        assert spaces.roots[SPACE_TO_BE][0] == "plan/new/tasks/*/*.md"
        assert _indexed_intent(project) == {"plan/ROADMAP.md", "plan/Issues/1.md"}
        assert not (project / "plan/new").exists()

    @pytest.mark.parametrize("pattern", [r"plans\**\*.md", "plans/**/*.md"])
    def test_recursive_root_uses_one_spelling_for_validation_and_matching(
        self, project: Path, pattern: str
    ) -> None:
        config = f"doc_roots: {{to_be: {{roots: ['{pattern}']}}}}\n"
        _write(project, ".beadloom/config.yml", config)
        _write(project, "plans/BRIEF.md", _context("`current`"))
        _write(project, "plans/sub/notes.md", "# Notes\n")
        spaces = resolve_doc_spaces(project)
        found = {
            p.relative_to(project).as_posix() for p in spaces.documents_in(project, SPACE_TO_BE)
        }
        indexed = _indexed_intent(project)
        if "\\" in pattern:
            assert spaces.roots[SPACE_TO_BE] == ()
            assert "doc_roots.to_be.roots" in spaces.config_errors[0]
            assert found == indexed == set()
            assert spaces.space_of("plans/sub/notes.md") is None
        else:
            assert not spaces.config_errors
            assert found == indexed == {"plans/BRIEF.md", "plans/sub/notes.md"}
            assert spaces.space_of("plans/sub/notes.md") == SPACE_TO_BE

    @pytest.mark.parametrize(
        ("config", "flow", "diagnostic"),
        [
            (_BINDING, "", None),
            (_BINDING + _TOOLS, "", None),
            ("", "work: {version: 1, root: plan/tasks}", None),
            (_BINDING.replace("shop", "[]"), "", "invalid_binding"),
            ("", _BINDING.replace("shop", "null"), "invalid_binding"),
            (_BINDING.replace("shop", "PRIVATE/value"), "", "invalid_binding"),
            (_BINDING, _TOOLS, "migration_required"),
            ("", _BINDING + _TOOLS, "migration_required"),
        ],
        ids=[
            "valid",
            "config-tools",
            "diagnostic",
            "id-list",
            "id-null",
            "id-path",
            "separate-tools",
            "flow-tools",
        ],
    )
    def test_read_only_active_lookup_grants_no_write_or_index_authority(
        self, project: Path, config: str, flow: str, diagnostic: str | None
    ) -> None:
        _write(project, ".beadloom/config.yml", config)
        _write(project, ".beadloom/flow.yml", flow)
        current = "plan/tasks/SHOP-1/ACTIVE.md"
        _write(project, current, "# Current\n")
        _write(project, f"{_EPICS}/LEG-1/ACTIVE.md", "# Old\n")
        assert work_features(project) == "plan/tasks"
        assert discover_active_files(project, None) == [project / current]

        before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
        result = CliRunner().invoke(
            main, ["issue-number", "allocate", "--holder", "shop-1", "--project", str(project)]
        )
        assert result.exit_code == 2 and "workflow writer" in result.stderr
        assert before == {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
        spaces = resolve_doc_spaces(project)
        if diagnostic:
            assert spaces.config_errors == (f"doc_roots: {diagnostic}",)
            assert spaces.documents_in(project, SPACE_TO_BE) == []
        else:
            assert not spaces.config_errors
            assert project / self._CURRENT in spaces.documents_in(project, SPACE_TO_BE)

    @pytest.mark.parametrize("binding", ["", _BINDING, "work: {version: false}"])
    def test_mixed_space_names_keep_explicit_roots_and_report_errors(
        self, project: Path, binding: str
    ) -> None:
        block = "doc_roots: {1: {}, extra: {}, to_be: {roots: ['plan/tasks/*/*.md']}}\n"
        _write(project, ".beadloom/config.yml", block + binding)
        spaces = resolve_doc_spaces(project)
        assert spaces.documents_in(project, SPACE_TO_BE) == [project / self._CURRENT]
        assert any("text" in error for error in spaces.config_errors)
        assert any("doc_roots.extra" in error for error in spaces.config_errors)
        assert FINDING_CONFIG in {finding.rule for finding in _report(project).findings}

    @pytest.mark.parametrize("roots", ["", " ", None, [None], 42, [""], "/abs/*.md", "../*.md"])
    def test_invalid_explicit_roots_never_restore_implicit_paths(
        self, project: Path, roots: object
    ) -> None:
        _config(project, {"to_be": {"roots": roots}})
        spaces = resolve_doc_spaces(project)
        assert spaces.documents_in(project, SPACE_TO_BE) == []
        assert spaces.roots[SPACE_TO_BE] == ()
        assert "doc_roots.to_be.roots" in spaces.config_errors[0]

    @pytest.mark.parametrize(
        "flow", [_BINDING, "architecture: [", _BINDING + _TOOLS, _BINDING.replace("shop", "[]")]
    )
    @pytest.mark.parametrize("roots", [["custom/*/*.md"], []])
    def test_explicit_roots_override_the_planning_default(
        self, project: Path, flow: str, roots: list[str]
    ) -> None:
        _write(project, ".beadloom/flow.yml", flow)
        custom = "custom/APP-1/BRIEF.md"
        _write(project, custom, "# BRIEF\n")
        _config(project, {"to_be": {"roots": roots}})
        spaces = resolve_doc_spaces(project)
        assert spaces.roots[SPACE_TO_BE] == tuple(roots)
        assert spaces.documents_in(project, SPACE_TO_BE) == ([project / custom] if roots else [])

    @pytest.mark.parametrize(
        ("config", "flow", "diagnostic"),
        [
            (None, "architecture: [", None),
            (None, "- one\n- two\n", None),
            (_BINDING, _BINDING, "ambiguous_root"),
            ("work: {version: true}", None, "invalid_binding"),
            ("work: {version: 1, root: ../other}", None, "invalid_root"),
            ("work: {version: 1, project_id: [], root: ../other}", _TOOLS, "invalid_root"),
            ("private: [PRIVATE", _BINDING, "unreadable"),
            ("private: 2001-13-45", None, "unreadable"),
            ("private: !!bool PRIVATE", None, "unreadable"),
            ("private: !!timestamp {=: PRIVATE}", None, "unreadable"),
            ("private: " + "1:" * 175 + "1.0", None, "unreadable"),
        ],
        ids=[
            "flow",
            "list",
            "duplicate",
            "version",
            "path",
            "path-first",
            "syntax",
            "date",
            "bool",
            "timestamp",
            "overflow",
        ],
    )
    def test_uncertain_binding_never_defaults_to_the_legacy_tree(
        self, project: Path, config: str | None, flow: str | None, diagnostic: str | None
    ) -> None:
        if config is not None:
            _write(project, ".beadloom/config.yml", config)
        if flow is not None:
            _write(project, ".beadloom/flow.yml", flow)
        with pytest.raises(ValueError):
            work_features(project)

        spaces = resolve_doc_spaces(project)
        assert spaces.roots[SPACE_TO_BE] == ()
        assert spaces.documents_in(project, SPACE_TO_BE) == []
        assert spaces.roots[SPACE_AS_IS] == default_doc_spaces().roots[SPACE_AS_IS]
        if diagnostic:
            assert diagnostic in spaces.config_errors[0]
            assert "PRIVATE" not in str(spaces.config_errors)
            assert FINDING_CONFIG in {finding.rule for finding in _report(project).findings}
        else:
            assert not spaces.config_errors


class TestWorkingExemption:
    def test_an_exemption_without_a_reason_is_a_config_error(self, tmp_path: Path) -> None:
        _config(tmp_path, {"working": {"exempt_from_freshness": True}})
        errors = resolve_doc_spaces(tmp_path).config_errors
        assert any("without a stated reason" in e for e in errors)

    def test_the_exemption_still_applies_while_the_error_stands(self, tmp_path: Path) -> None:
        """The remedy for a missing sentence must not be a wave of stale docs."""
        _config(tmp_path, {"working": {"exempt_from_freshness": True}})
        assert resolve_doc_spaces(tmp_path).working.exempt_from_freshness is True

    def test_a_declared_reason_is_carried(self, tmp_path: Path) -> None:
        _config(
            tmp_path,
            {"working": {"exempt_from_freshness": True, "reason": "a diary, not a spec"}},
        )
        assert resolve_doc_spaces(tmp_path).working.reason == "a diary, not a spec"

    def test_turning_it_off_is_allowed_and_needs_no_reason(self, tmp_path: Path) -> None:
        _config(tmp_path, {"working": {"exempt_from_freshness": False}})
        spaces = resolve_doc_spaces(tmp_path)
        assert spaces.working.exempt_from_freshness is False
        assert spaces.config_errors == ()

    def test_an_exemption_matching_nothing_reports_itself(self, tmp_path: Path) -> None:
        _config(
            tmp_path,
            {
                "working": {
                    "kinds": ["JOURNAL"],
                    "exempt_from_freshness": True,
                    "reason": "a journal records the day",
                }
            },
        )
        rules = [f.rule for f in _report(tmp_path).findings]
        assert FINDING_WORKING_INERT in rules

    def test_it_goes_quiet_once_it_excuses_something(self, tmp_path: Path) -> None:
        """TESTS MUST BITE: the liveness finding must be able to STOP firing."""
        _config(
            tmp_path,
            {
                "working": {
                    "kinds": ["JOURNAL"],
                    "exempt_from_freshness": True,
                    "reason": "a journal records the day",
                }
            },
        )
        _write(tmp_path, f"{_EPICS}/BDL-1/JOURNAL.md", "# journal\n")
        rules = [f.rule for f in _report(tmp_path).findings]
        assert FINDING_WORKING_INERT not in rules

    def test_a_declaration_the_graph_contradicts_is_reported(self, tmp_path: Path) -> None:
        doc = f"{_EPICS}/BDL-1/ACTIVE.md"
        _write(tmp_path, doc, "# ACTIVE\n")
        report = _report(tmp_path, declared={doc})
        assert FINDING_WORKING_CONTRADICTED in [f.rule for f in report.findings]

    def test_an_undeclared_working_document_is_not_a_contradiction(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/ACTIVE.md", "# ACTIVE\n")
        report = _report(tmp_path)
        assert FINDING_WORKING_CONTRADICTED not in [f.rule for f in report.findings]

    def test_config_errors_reach_the_report(self, tmp_path: Path) -> None:
        _config(tmp_path, {"working": {"exempt_from_freshness": True}})
        assert FINDING_CONFIG in [f.rule for f in _report(tmp_path).findings]


class TestRelatedFilesIsADeclaration:
    def test_a_ref_outside_the_section_is_not_read(self, tmp_path: Path) -> None:
        """The measured false-positive class: prose that uses a ref as a word."""
        _write(
            tmp_path,
            f"{_EPICS}/BDL-1/CONTEXT.md",
            "# CONTEXT\n\n## Goal\n\nThe `status` line was wrong.\n\n"
            "## Related Files\n\nDiscover via `beadloom ctx <ref-id>`.\n",
        )
        intents = read_epic_intents(
            tmp_path,
            spaces=resolve_doc_spaces(tmp_path),
            known_refs=frozenset({"status"}),
            beads_by_epic={},
        )
        assert intents[0].declared_refs == ()

    def test_a_ref_inside_the_section_is_read_with_its_line(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`billing`, `ledger`"))
        intents = read_epic_intents(
            tmp_path,
            spaces=resolve_doc_spaces(tmp_path),
            known_refs=frozenset({"billing", "ledger"}),
            beads_by_epic={},
        )
        assert [r for r, _ in intents[0].declared_refs] == ["billing", "ledger"]
        assert all(line > 0 for _, line in intents[0].declared_refs)

    def test_a_backticked_token_that_is_no_node_is_not_a_declaration(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`not-a-node`"))
        intents = read_epic_intents(
            tmp_path,
            spaces=resolve_doc_spaces(tmp_path),
            known_refs=frozenset({"billing"}),
            beads_by_epic={},
        )
        assert intents[0].declared_refs == ()

    def test_a_brief_declares_the_same_way(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BUG-2/BRIEF.md", _context("`billing`"))
        intents = read_epic_intents(
            tmp_path,
            spaces=resolve_doc_spaces(tmp_path),
            known_refs=frozenset({"billing"}),
            beads_by_epic={},
        )
        assert intents[0].key == "BUG-2"


class TestRelation:
    def test_closed_beads_and_no_as_is_document_is_reported(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`billing`"))
        report = _report(tmp_path, known={"billing"}, beads={"BDL-1": ("closed", "closed")})
        assert [f.rule for f in report.findings] == [FINDING_NO_AS_IS]
        assert report.refs_checked == 1

    def test_a_documented_node_is_not_reported(self, tmp_path: Path) -> None:
        """TESTS MUST BITE: the finding must stop when the document exists."""
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`billing`"))
        report = _report(
            tmp_path,
            known={"billing"},
            documented={"billing"},
            beads={"BDL-1": ("closed",)},
        )
        assert report.findings == ()
        assert report.refs_checked == 1

    def test_an_epic_with_no_closed_bead_is_not_reported(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`billing`"))
        report = _report(tmp_path, known={"billing"}, beads={"BDL-1": ("open",)})
        assert report.findings == ()
        assert report.refs_checked == 0

    def test_an_epic_declaring_nothing_is_unresolved_not_clean(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("nothing here"))
        report = _report(tmp_path, beads={"BDL-1": ("closed",)})
        assert report.unresolved_epics == ("BDL-1",)
        assert report.epics_declaring_nothing == 1
        assert report.findings == ()

    def test_an_epic_with_no_related_section_still_counts(self, tmp_path: Path) -> None:
        """The denominator must not shrink because a document lacks a heading.

        Filtering these out was the first implementation: on this repository it
        removed 34 of 57 epics and the report then read "16 of 23", which looks
        like coverage of two thirds where the real figure is under a third.
        """
        _write(
            tmp_path,
            f"{_EPICS}/BDL-1/CONTEXT.md",
            "# CONTEXT\n\n## Goal\n\nShip it.\n",
        )
        report = _report(tmp_path, beads={"BDL-1": ("closed",)})
        assert report.epics == 1
        assert report.unresolved_epics == ("BDL-1",)

    def test_an_empty_population_says_it_related_nothing(self, tmp_path: Path) -> None:
        """A relation check with nothing to relate must not read as clean."""
        report = _report(tmp_path, beads={})
        assert report.relation_checked is False

    def test_a_population_that_related_something_says_so(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`billing`"))
        report = _report(
            tmp_path, known={"billing"}, documented={"billing"}, beads={"BDL-1": ("closed",)}
        )
        assert report.relation_checked is True

    def test_no_tracker_is_not_an_epic_without_closed_beads(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`billing`"))
        report = _report(tmp_path, known={"billing"}, beads=None)
        assert report.epics_without_bead_status == 1
        assert report.findings == ()

    def test_a_working_document_is_not_in_the_to_be_population(self, tmp_path: Path) -> None:
        _write(tmp_path, f"{_EPICS}/BDL-1/CONTEXT.md", _context("`billing`"))
        _write(tmp_path, f"{_EPICS}/BDL-1/ACTIVE.md", "# ACTIVE\n")
        report = _report(tmp_path, known={"billing"}, beads={})
        assert report.populations[SPACE_TO_BE] == 1
        assert report.populations[SPACE_WORKING] == 1


class TestBeadsByEpic:
    def test_the_key_is_read_from_the_title(self) -> None:
        grouped = beads_by_epic(
            [
                {"title": "[BDL-061.17][dev] S5", "status": "closed"},
                {"title": "[BDL-061.18][test] S5", "status": "open"},
            ]
        )
        assert grouped == {"BDL-061": ("closed", "open")}

    def test_a_bracketless_epic_key_is_read(self) -> None:
        grouped = beads_by_epic([{"title": "[BDL-060] epic", "status": "closed"}])
        assert grouped == {"BDL-060": ("closed",)}

    def test_a_suffixed_key_keeps_its_suffix(self) -> None:
        grouped = beads_by_epic([{"title": "[BDL-025-UX.3] x", "status": "closed"}])
        assert grouped == {"BDL-025-UX": ("closed",)}

    def test_a_title_naming_no_key_is_dropped_not_guessed(self) -> None:
        assert beads_by_epic([{"title": "Merge Slot", "status": "open"}]) == {}


class TestJsonlRecords:
    def test_a_missing_export_is_none_not_empty(self, tmp_path: Path) -> None:
        """None and () mean different things: unknown versus known-to-be-none."""
        assert jsonl_records(tmp_path) is None

    def test_a_blank_line_is_skipped(self, tmp_path: Path) -> None:
        _write(tmp_path, ".beads/issues.jsonl", '{"title":"[A-1] x","status":"closed"}\n\n')
        records = jsonl_records(tmp_path)
        assert records is not None
        assert len(records) == 1

    def test_an_unparseable_line_does_not_abandon_the_file(self, tmp_path: Path) -> None:
        _write(
            tmp_path,
            ".beads/issues.jsonl",
            'not json\n{"title":"[A-1] x","status":"closed"}\n',
        )
        records = jsonl_records(tmp_path)
        assert records is not None
        assert len(records) == 1


class TestNotBeadloom:
    """TRUE HERE IS NOT TRUE — the relation on a project with no ``.claude/``."""

    @pytest.fixture()
    def adopter(self, tmp_path: Path) -> Path:
        project = typescript_project(tmp_path / "orders-web")
        _config(
            project.root,
            {
                "to_be": {"roots": ["design/*/*.md"]},
                "as_is": {"roots": ["handbook/**/*.md"]},
            },
        )
        return project.root

    def test_the_shipped_default_finds_nothing_here(self, adopter: Path) -> None:
        """The premise: this project has no planning tree at our default path."""
        assert default_doc_spaces().documents_in(adopter, SPACE_TO_BE) == []

    def test_the_configured_tree_is_the_one_read(self, adopter: Path) -> None:
        _write(adopter, "design/ORD-4/CONTEXT.md", _context("`checkout`"))
        report = _report(adopter, known={"checkout"}, beads={"ORD-4": ("closed",)})
        assert [f.path for f in report.findings] == ["design/ORD-4/CONTEXT.md"]

    def test_a_documented_node_is_clean_there_too(self, adopter: Path) -> None:
        _write(adopter, "design/ORD-4/CONTEXT.md", _context("`checkout`"))
        _write(adopter, "handbook/checkout.md", "# checkout\n")
        report = _report(
            adopter,
            known={"checkout"},
            documented={"checkout"},
            beads={"ORD-4": ("closed",)},
        )
        assert report.findings == ()
        assert report.populations[SPACE_AS_IS] == 1

    def test_no_beadloom_path_leaks_into_the_answer(self, adopter: Path) -> None:
        _write(adopter, "design/ORD-4/CONTEXT.md", _context("`checkout`"))
        report = _report(adopter, known={"checkout"}, beads={"ORD-4": ("closed",)})
        rendered = " ".join(f"{f.path} {f.why}" for f in report.findings)
        assert ".claude" not in rendered
        assert "beadloom" not in rendered.lower()


@pytest.mark.parametrize("source", ["config", "flow"])
@pytest.mark.parametrize(
    "root", ["planning", "planning/Issues", "planning/ISSUES.md/a", "planning/roadmap.MD"]
)
def test_policy_rejects_roots_incompatible_with_project_records(
    tmp_path: Path, source: str, root: str
) -> None:
    declaration = f"work: {{version: 1, project_id: shop, root: {root}}}\n"
    _write(tmp_path, f".beadloom/{source}.yml", declaration)
    with pytest.raises(InvalidPolicyError):
        read_policy(tmp_path)
    result = CliRunner().invoke(main, ["config-check", "--fix", "--project", str(tmp_path)])
    assert result.exit_code == 1 and "Cannot verify the workflow" in result.output
    assert not (tmp_path / ".beadloom/AGENTS.md").exists()
    assert not (tmp_path / "planning").exists()


@pytest.mark.parametrize("pattern", ["./outline/*/*.md", "outline/[AB]*/*.md"])
@pytest.mark.parametrize("winner", [SPACE_WORKING, SPACE_TO_BE])
@pytest.mark.parametrize("by_kind", [False, True])
def test_overlapping_globs_classify_and_index_the_same_document(
    tmp_path: Path, pattern: str, winner: str, by_kind: bool
) -> None:
    name = "ACTIVE" if winner == SPACE_WORKING else "CONTEXT"
    rel = f"outline/ALT-1/{name if by_kind else 'notes'}.md"
    _write(tmp_path, rel, "# Design\n\nTea inventory.\n")
    fallback = SPACE_TO_BE if winner == SPACE_WORKING else SPACE_AS_IS
    _config(tmp_path, {winner: {"roots": [pattern]}, fallback: {"roots": ["outline/**/*.md"]}})
    spaces = resolve_doc_spaces(tmp_path)
    classified = spaces.classify(tmp_path)
    assert classified.outside_declared_root == ()
    assert classified.by_space[winner] == (tmp_path / rel,)
    assert classified.by_space[fallback] == ()
    assert spaces.space_of(rel) == winner
    assert spaces.documents_in(tmp_path, winner) == [tmp_path / rel]
    assert _indexed_intent(tmp_path) == ({rel} if winner == SPACE_TO_BE else set())


def test_recursive_tail_finds_documents_even_on_directory_only_glob(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from pathlib import Path

    _config(tmp_path, {"to_be": {"roots": ["plans/**"]}})
    paths = ["plans/notes.md", "plans/sub/BRIEF.md"]
    for path in paths:
        _write(tmp_path, path, "# Project\n")
    glob = Path.glob

    def legacy_glob(root: Path, pattern: str):
        # Before Python 3.13 a final ** only enumerated directories.
        for item in glob(root, pattern):
            if not pattern.endswith("**") or item.is_dir():
                yield item

    monkeypatch.setattr(Path, "glob", legacy_glob)
    spaces = resolve_doc_spaces(tmp_path)
    assert all(spaces.space_of(path) == SPACE_TO_BE for path in paths)
    assert spaces.documents_in(tmp_path, SPACE_TO_BE) == [tmp_path / p for p in paths]
    assert _indexed_intent(tmp_path) == set(paths)
