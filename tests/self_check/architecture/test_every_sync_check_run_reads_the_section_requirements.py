"""Every call of ``sync-check``'s run passes the section requirements, or is named with its reason.

BDL-083 S4, BDL-UX #396, ``beadloom-xr2i``. ``beadloom waves`` read the doc baseline through
``check_sync`` with no section requirements, so a document ``sync-check`` reads incomplete was
fresh to the plan, and #390 found the same omission in the portal's published-docs badge. No
place in the code named the calls that skip the requirements on purpose, so a reader could not
tell an omission from a choice and a new call that passed nothing was not red.

The rule is derived from the owner's #390 ruling, that a surface and ``sync-check`` are one code
path. The requirements are read by one loader,
:func:`beadloom.application.doc_shape.section_requirements`, and every call of the run in the
package passes its result, reads through
:func:`beadloom.application.ref_attestation.read_pairs`, which does, or is a key of
:data:`beadloom.application.doc_shape.RUNS_WITHOUT_SECTION_REQUIREMENTS` with its reason.

The scan reads the package under test, so under ``mutmut run`` it reads the copy being mutated
and skips the definitions mutmut generated.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass

import pytest

from beadloom.application.doc_shape import (
    RUNS_WITHOUT_SECTION_REQUIREMENTS,
    section_requirements,
)
from beadloom.application.ref_attestation import read_pairs
from beadloom.doc_sync.engine import check_sync, check_sync_since, run_sync_check
from tests.support.package_under_test import PACKAGE_ROOT, module_tree, modules_under

#: The functions that run ``sync-check`` over a project, read off the function objects so a
#: rename fails at import rather than leaving a scan that finds nothing.
RUNS = frozenset(
    {check_sync.__name__, run_sync_check.__name__, check_sync_since.__name__, read_pairs.__name__}
)

#: The reader that passes the requirements itself.
READER = read_pairs.__name__

#: The loader, and the keyword the run takes its result under.
LOADER = section_requirements.__name__
KEYWORD = "section_requirements"

#: The module the loader is defined in.
LOADER_MODULE = "beadloom.application.doc_shape"

PASSES = "passes the loader's result"
FORWARDS = "forwards its own caller's requirements"
READS = "reads through the reader"


@dataclass(frozen=True)
class RunCall:
    """One call of a run: where it sits, what it calls, and how it gets the requirements."""

    caller: str
    callee: str
    line: int
    how: str | None


def _module_name(source_path: str) -> str:
    parts = source_path.removesuffix(".py").split("/")
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(["beadloom", *parts])


def _names_in(tree: ast.Module) -> tuple[dict[str, str], frozenset[str]]:
    """The local names a module calls a run by, and the names it calls the loader by.

    Imports are read anywhere in the module, because most of these calls import their run
    inside the function. A run defined in the module is called by its own name.
    """
    runs: dict[str, str] = {}
    loaders: set[str] = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.ImportFrom) or not (node.module or "").startswith("beadloom"):
            continue
        for alias in node.names:
            local = alias.asname or alias.name
            if alias.name in RUNS:
                runs[local] = alias.name
            elif alias.name == LOADER and node.module == LOADER_MODULE:
                loaders.add(local)
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in RUNS:
            runs[node.name] = node.name
        elif isinstance(node, ast.FunctionDef) and node.name == LOADER:
            loaders.add(node.name)
    return runs, frozenset(loaders)


class _Scan(ast.NodeVisitor):
    """Every call of a run in one module, with its enclosing function."""

    def __init__(self, module: str, runs: dict[str, str], loaders: frozenset[str]) -> None:
        self.module = module
        self.runs = runs
        self.loaders = loaders
        self.scope: list[ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef] = []
        self.calls: list[RunCall] = []

    def _enter(self, node: ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef) -> None:
        self.scope.append(node)
        self.generic_visit(node)
        self.scope.pop()

    visit_FunctionDef = _enter  # noqa: N815 - the ast.NodeVisitor dispatch name
    visit_AsyncFunctionDef = _enter  # noqa: N815 - the ast.NodeVisitor dispatch name
    visit_ClassDef = _enter  # noqa: N815 - the ast.NodeVisitor dispatch name

    def visit_Call(self, node: ast.Call) -> None:
        callee = self._callee(node.func)
        if callee is not None:
            caller = ".".join([self.module, *(s.name for s in self.scope)])
            self.calls.append(RunCall(caller, callee, node.lineno, self._how(node, callee)))
        self.generic_visit(node)

    def _callee(self, func: ast.expr) -> str | None:
        if isinstance(func, ast.Name):
            return self.runs.get(func.id)
        if isinstance(func, ast.Attribute) and func.attr in RUNS:
            return func.attr
        return None

    def _how(self, node: ast.Call, callee: str) -> str | None:
        if callee == READER:
            return READS
        value = next((k.value for k in node.keywords if k.arg == KEYWORD), None)
        if (
            isinstance(value, ast.Call)
            and isinstance(value.func, ast.Name)
            and value.func.id in self.loaders
        ):
            return PASSES
        if isinstance(value, ast.Name) and self._forwards(value.id):
            return FORWARDS
        return None

    def _forwards(self, name: str) -> bool:
        """Whether *name* is a parameter of the run this call sits in, passed on unchanged."""
        if not self.scope:
            return False
        function = self.scope[-1]
        if not isinstance(function, ast.FunctionDef) or function.name not in RUNS:
            return False
        arguments = function.args
        parameters = [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs]
        return any(p.arg == name for p in parameters)


def run_calls_in(source: str, module: str) -> list[RunCall]:
    """Every call of a run in *source*, a module named *module*."""
    tree = ast.parse(source)
    return _scan(tree, module)


def _scan(tree: ast.Module, module: str) -> list[RunCall]:
    runs, loaders = _names_in(tree)
    scan = _Scan(module, runs, loaders)
    scan.visit(tree)
    return scan.calls


def _package_calls() -> list[RunCall]:
    calls: list[RunCall] = []
    for path in modules_under(PACKAGE_ROOT):
        module = _module_name(path.relative_to(PACKAGE_ROOT).as_posix())
        calls.extend(_scan(module_tree(path), module))
    return calls


@pytest.fixture(scope="module")
def package_calls() -> list[RunCall]:
    return _package_calls()


class TestEveryRunInThePackage:
    def test_every_call_passes_the_requirements_or_is_named(
        self, package_calls: list[RunCall]
    ) -> None:
        nameless = [
            f"{c.caller} -> {c.callee} (line {c.line})"
            for c in package_calls
            if c.how is None and (c.caller, c.callee) not in RUNS_WITHOUT_SECTION_REQUIREMENTS
        ]

        assert nameless == []

    def test_every_named_call_is_one_the_package_makes(self, package_calls: list[RunCall]) -> None:
        skipping = {(c.caller, c.callee) for c in package_calls if c.how is None}

        assert sorted(set(RUNS_WITHOUT_SECTION_REQUIREMENTS) - skipping) == []

    def test_every_named_call_states_its_reason(self) -> None:
        assert all(
            reason.strip().endswith(".") for reason in RUNS_WITHOUT_SECTION_REQUIREMENTS.values()
        )

    def test_the_scan_finds_the_cli_run_and_reads_how_it_passes(
        self, package_calls: list[RunCall]
    ) -> None:
        """Liveness: a scan that found nothing would hold the rule over nothing."""
        command = "beadloom.services.commands.docsync.sync_check"
        cli = [c for c in package_calls if c.caller == command]

        assert {(c.callee, c.how) for c in cli} >= {(run_sync_check.__name__, PASSES)}


class TestTheScanReadsEachShape:
    """The scan over sources written here, so each classification is held on its own."""

    def test_a_call_that_passes_the_loader_passes(self) -> None:
        source = (
            "from beadloom.application.doc_shape import section_requirements\n"
            "from beadloom.doc_sync.engine import check_sync\n"
            "def f(conn, root):\n"
            "    return check_sync(conn, root, section_requirements=section_requirements(root))\n"
        )

        assert [c.how for c in run_calls_in(source, "m")] == [PASSES]

    def test_a_call_that_passes_nothing_is_nameless(self) -> None:
        source = (
            "def f(conn, root):\n"
            "    from beadloom.doc_sync.engine import check_sync\n"
            "    return check_sync(conn, project_root=root)\n"
        )

        assert run_calls_in(source, "m") == [RunCall("m.f", "check_sync", 3, None)]

    def test_a_conditional_requirement_is_nameless(self) -> None:
        source = (
            "from beadloom.application.doc_shape import section_requirements\n"
            "from beadloom.doc_sync.engine import check_sync\n"
            "def f(conn, root):\n"
            "    req = section_requirements(root) if root else None\n"
            "    return check_sync(conn, root, section_requirements=req)\n"
        )

        assert [c.how for c in run_calls_in(source, "m")] == [None]

    def test_an_aliased_reader_reads_through_the_reader(self) -> None:
        source = (
            "from beadloom.application.ref_attestation import read_pairs as _read\n"
            "class C:\n"
            "    def g(self, conn, root):\n"
            "        return _read(conn, root)\n"
        )

        assert run_calls_in(source, "m") == [RunCall("m.C.g", "read_pairs", 4, READS)]

    def test_a_run_reached_through_its_module_is_found(self) -> None:
        source = (
            "from beadloom.doc_sync import engine\n"
            "def f(conn):\n"
            "    return engine.run_sync_check(conn)\n"
        )

        assert [(c.callee, c.how) for c in run_calls_in(source, "m")] == [("run_sync_check", None)]

    def test_only_a_run_forwards_its_own_parameter(self) -> None:
        source = (
            "def run_sync_check(conn, *, section_requirements=None): ...\n"
            "def check_sync(conn, *, section_requirements=None):\n"
            "    return run_sync_check(conn, section_requirements=section_requirements)\n"
            "def other(conn, *, section_requirements=None):\n"
            "    return run_sync_check(conn, section_requirements=section_requirements)\n"
        )

        assert [(c.caller, c.how) for c in run_calls_in(source, "m")] == [
            ("m.check_sync", FORWARDS),
            ("m.other", None),
        ]
