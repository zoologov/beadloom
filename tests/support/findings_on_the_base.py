"""A committed project whose base already carries two findings, and the commits that touch them.

BDL-083 S4, ``beadloom-5hp4`` (BDL-UX #400, with #457 folded in). The two shapes the Gate's
ownership report was measured attributing to a bead that did not introduce them, rebuilt
small:

- **#400** (``beadloom-ky4s`` over ``29c19f79``): the lint warning
  ``features-have-bound-tests`` stood on a feature node before the commit, and the commit
  edited one line of the node's SPEC (a caller list);
- **#457** (``beadloom-3x0f`` over ``8d46c1de``): a domain README lacked the ``## Features``
  heading its peers carry before the commit, and the commit added two lines to it.

And the third shape, the one that must stay owned: a commit that drops ``## Features`` from a
README that carried it, so the finding is absent at the base and present after.

Five domains, because ``missing_sections`` is peer-relative: four of them carry ``Features``,
so after the third shape three of five still do, and the section stays the peers' shape.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from tests.support.committed_project import commit_project, git

if TYPE_CHECKING:
    from pathlib import Path

#: The feature node that carries the lint warning on the base.
FEATURE_NODE = "shape"

#: The SPEC of that node, which the #400 shape edits.
FEATURE_SPEC = "docs/domains/alpha/features/shape/SPEC.md"

#: The rule whose warning stands on the feature node on the base.
LINT_RULE = "features-have-bound-tests"

#: The domain whose README lacks the heading its peers carry on the base.
README_NODE = "gamma"

#: That README, which the #457 shape adds two lines to.
README = "docs/domains/gamma/README.md"

#: The domain whose README the introducing commit drops the heading from.
INTRODUCED_NODE = "beta"

#: The README the introducing commit edits.
INTRODUCED_README = "docs/domains/beta/README.md"

#: The reason sync-check reports a missing heading under.
SECTION_RULE = "missing_sections"

#: The domains, and whether each README carries ``## Features`` on the base.
_DOMAINS = {"alpha": True, "beta": True, "gamma": False, "delta": True, "epsilon": True}

#: A committer identity, so a commit does not depend on the machine's git configuration.
_IDENTITY = ("-c", "user.name=Test Committer", "-c", "user.email=committer@example.invalid")

_RULES = f"""\
version: 3
rules:
  - name: {LINT_RULE}
    description: "A feature node has a bound test file"
    severity: warn
    test_binding:
      for: {{ kind: feature }}
"""


def _graph() -> str:
    lines = [
        "nodes:",
        "  - ref_id: root",
        "    kind: service",
        '    summary: "Root service"',
    ]
    for domain in _DOMAINS:
        lines += [
            f"  - ref_id: {domain}",
            "    kind: domain",
            f'    summary: "The {domain} domain"',
            f"    source: src/{domain}",
            "    docs:",
            f"      - docs/domains/{domain}/README.md",
        ]
    lines += [
        f"  - ref_id: {FEATURE_NODE}",
        "    kind: feature",
        '    summary: "A feature no test binds to"',
        f"    source: src/alpha/{FEATURE_NODE}.py",
        "    docs:",
        f"      - {FEATURE_SPEC}",
        "edges:",
    ]
    lines += [f"  - {{src: {domain}, dst: root, kind: part_of}}" for domain in _DOMAINS]
    lines.append(f"  - {{src: {FEATURE_NODE}, dst: alpha, kind: part_of}}")
    return "\n".join(lines) + "\n"


def _readme(domain: str, *, features: bool) -> str:
    text = f"# {domain}\n\nThe {domain} domain.\n\n## Overview\n\nWhat {domain} does.\n"
    if features:
        text += f"\n## Features\n\n- {FEATURE_NODE}\n"
    return text


def build_project(root: Path) -> Path:
    """Write the project under *root*, commit it as ``main`` and cut ``features/X`` from it."""
    graph = root / ".beadloom" / "_graph"
    graph.mkdir(parents=True)
    (graph / "graph.yml").write_text(_graph(), encoding="utf-8")
    (graph / "rules.yml").write_text(_RULES, encoding="utf-8")
    (root / ".gitignore").write_text(".beadloom/*.db*\n", encoding="utf-8")
    for domain, features in _DOMAINS.items():
        (root / "src" / domain).mkdir(parents=True)
        (root / "src" / domain / f"{domain}.py").write_text("x = 1\n", encoding="utf-8")
        readme = root / "docs" / "domains" / domain / "README.md"
        readme.parent.mkdir(parents=True)
        readme.write_text(_readme(domain, features=features), encoding="utf-8")
    (root / "src" / "alpha" / f"{FEATURE_NODE}.py").write_text(
        "def shape() -> int:\n    return 1\n", encoding="utf-8"
    )
    spec = root / FEATURE_SPEC
    spec.parent.mkdir(parents=True)
    spec.write_text(
        f"# {FEATURE_NODE}\n\n## Purpose\n\nA shape.\n\n## Callers\n\n- alpha\n", encoding="utf-8"
    )
    commit_project(root)
    git(root, "branch", "-M", "main")
    git(root, "switch", "-q", "-c", "features/X")
    return root


def commit_change(root: Path, path: str, text: str, *, bead: str) -> None:
    """Replace *path*'s text with *text* and commit it, bound to *bead* by its trailer."""
    (root / path).write_text(text, encoding="utf-8")
    git(root, "add", path)
    git(root, *_IDENTITY, "commit", "-q", "-m", f"change {path}", "-m", f"Bead: {bead}")


def edit_the_feature_spec(root: Path, *, bead: str) -> None:
    """The #400 shape: one caller added to the SPEC of the node the warning stands on."""
    text = (root / FEATURE_SPEC).read_text(encoding="utf-8")
    commit_change(root, FEATURE_SPEC, text + "- beta\n", bead=bead)


def add_two_lines_to_the_readme(root: Path, *, bead: str) -> None:
    """The #457 shape: two lines added to a README that lacks the heading on the base too."""
    text = (root / README).read_text(encoding="utf-8")
    commit_change(root, README, text + "\nA second paragraph.\n", bead=bead)


def drop_the_heading(root: Path, *, bead: str) -> None:
    """The introducing shape: ``## Features`` dropped from a README that carried it."""
    text = (root / INTRODUCED_README).read_text(encoding="utf-8")
    dropped = text.replace(f"\n## Features\n\n- {FEATURE_NODE}\n", "")
    commit_change(root, INTRODUCED_README, dropped, bead=bead)
