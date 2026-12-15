"""BDL-UX #374 (``beadloom-ub74``): no hook ``install-hooks`` writes calls a bare ``beadloom``.

Measured on this clone on 2026-10-21: both installed hooks called ``beadloom`` by name, so
PATH chose the copy, and PATH put the released 9.0.0 ahead of the tree's own. The hooks
now resolve one executable, the project's own environment's first, and every call and
every presence check goes through it.
"""

from __future__ import annotations

import re

import pytest

from beadloom.services.commands.hook_templates import (
    HOOK_TEMPLATE_PRE_PUSH,
    pre_commit_hook_body,
)

_TEMPLATES = {
    "pre-commit warn": pre_commit_hook_body(blocking=False),
    "pre-commit block": pre_commit_hook_body(blocking=True),
    "pre-push": HOOK_TEMPLATE_PRE_PUSH,
}

#: A shell line that runs ``beadloom`` by name: as a command at the start of a line, after
#: ``$(``, ``|``, ``&&`` or ``;``, or as the operand of ``command -v``. Text inside an
#: ``echo``/``say`` sentence and comments are prose, not calls.
_BARE_CALL = re.compile(r"(^|\$\(|\|\s*|&&\s*|;\s*|command -v )beadloom\b")


def _code_lines(template: str) -> list[str]:
    lines = []
    for raw in template.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(("echo ", "say ", '"')):
            continue
        lines.append(line)
    return lines


@pytest.mark.parametrize("name", sorted(_TEMPLATES))
def test_no_line_of_the_hook_runs_beadloom_by_name(name: str) -> None:
    bare = [line for line in _code_lines(_TEMPLATES[name]) if _BARE_CALL.search(line)]
    assert bare == [], bare


@pytest.mark.parametrize("name", sorted(_TEMPLATES))
def test_the_hook_prefers_the_project_environment_over_the_path(name: str) -> None:
    template = _TEMPLATES[name]
    own = template.index('.venv/bin/beadloom"')
    assert own < template.index('"$beadloom_bin"'), name
