"""The sentence a ``project-info`` section with no fact line holds: what was read, and why.

The section's lines are each a fact read out of the project. When none can be written the
region holds one sentence instead, because an empty region reads as "this project has no
facts", which is a claim. Until BDL-UX #487 (``beadloom-y06r``) that sentence was always
``Beadloom found no `pyproject.toml`, `package.json` or `Cargo.toml`, and no
`.beadloom/flow.yml` declaring a stack.``, so a manifest Beadloom had just read, a manifest it
could not read and a ``flow.yml`` it refused were each reported as not found.

The sentence is now assembled from the same readers the section's lines come from, so it says
what those readers found:

* the manifests read, and that they declare no tool the section names and, when every manifest
  read is a version manifest and the version reader reports nothing it could not read or
  follow, no version;
* each file present that Beadloom could not read, and why (``unread_manifests`` and
  ``unread_version_manifests``);
* a version that is unknown although a manifest declares one: a ``dynamic`` version or a Cargo
  workspace version Beadloom did not follow, or a version text it could not read;
* why no stack was read: no ``flow.yml`` file, or one the loader refuses.

"Found no" is said only of a project with no manifest at all, and then of every manifest the
section's readers look for.
"""

# beadloom:domain=onboarding
# beadloom:feature=agent-prime

from __future__ import annotations

from typing import TYPE_CHECKING

from beadloom.onboarding.flow_config import FLOW_CONFIG_RELPATH
from beadloom.onboarding.scanner.project_facts import (
    _MANIFEST_FILES,
    _VERSION_MANIFESTS,
    UnreadManifest,
    unfollowed_dynamic_version,
    unfollowed_workspace_version,
    unread_manifests,
    unread_version_manifests,
)

if TYPE_CHECKING:
    from pathlib import Path

__all__ = ["render_no_facts_line"]

#: What every manifest read lacks when the section has no line: the tool lines' three sources.
_NO_TOOL = ("no test framework Beadloom knows", "no ruff", "no mypy")

#: The manifests a version is read from, in reading order.
_VERSION_FILES = tuple(file for file, _reader in _VERSION_MANIFESTS)

#: Why no stack was read, one sentence per way the renderer reads none from ``flow.yml``. A
#: ``flow.yml`` the loader accepts always declares a stack, which the section then names.
_NO_FLOW_FILE = f"The project has no `{FLOW_CONFIG_RELPATH.as_posix()}` file to declare a stack."
_FLOW_REFUSED = (
    f"`{FLOW_CONFIG_RELPATH.as_posix()}` is not a valid flow configuration, "
    "so no stack was read from it."
)


def _joined(items: list[str], conjunction: str) -> str:
    """``a``, ``a and b`` or ``a, b and c``."""
    if len(items) == 1:
        return items[0]
    return f"{', '.join(items[:-1])} {conjunction} {items[-1]}"


#: The sentence for a project with no manifest: every manifest the section's readers look for.
_NO_MANIFEST = f"Beadloom found no {_joined([f'`{f}`' for f in _MANIFEST_FILES], 'or')}."


def _files(names: list[str]) -> str:
    return _joined([f"`{name}`" for name in names], "and")


def _with_reasons(unread: list[UnreadManifest]) -> str:
    return _joined([f"`{u.file}` ({u.reason})" for u in unread], "and")


def _version_declared_none(project_root: Path, read: list[str]) -> bool:
    """Whether the sentence may say the manifests read declare no version.

    Only when every manifest read is one a version is read from, and the version reader has
    nothing to report: no file it could not read and no declaration it did not follow.
    """
    return (
        all(file in _VERSION_FILES for file in read)
        and not unread_version_manifests(project_root)
        and unfollowed_dynamic_version(project_root) is None
        and unfollowed_workspace_version(project_root) is None
    )


def _read_sentence(project_root: Path, read: list[str]) -> str:
    lacks = list(_NO_TOOL)
    if _version_declared_none(project_root, read):
        lacks.append("no version")
    verb = "declares" if len(read) == 1 else "declare"
    return f"Beadloom read {_files(read)}, which {verb} {_joined(lacks, 'and')}."


def _version_sentences(project_root: Path, read: list[str]) -> list[str]:
    """The version reader's reasons the sentences about unread manifests do not already give."""
    no_version_from = [u for u in unread_version_manifests(project_root) if u.file in read]
    sentences: list[str] = []
    if no_version_from:
        sentences.append(f"Beadloom read no version from {_with_reasons(no_version_from)}.")
    unfollowed = unfollowed_dynamic_version(project_root)
    if unfollowed is not None:
        sentences.append(
            f"`{unfollowed.manifest}` declares a dynamic version Beadloom did not follow "
            f"({unfollowed.reason})."
        )
    inherited = unfollowed_workspace_version(project_root)
    if inherited is not None:
        sentences.append(
            f"`{inherited.manifest}` inherits its version from the workspace, {inherited.reason}."
        )
    return sentences


def _unread(
    project_root: Path, manifests_unread: tuple[UnreadManifest, ...], read: list[str]
) -> list[UnreadManifest]:
    """Each file present and not read, once: the manifests, then a version file not among them."""
    unread = list(manifests_unread)
    named = {u.file for u in unread}
    for version_unread in unread_version_manifests(project_root):
        if version_unread.file not in named and version_unread.file not in read:
            unread.append(version_unread)
            named.add(version_unread.file)
    return unread


def render_no_facts_line(project_root: Path) -> str:
    """The one line of a ``project-info`` section that has no fact line, newline excluded.

    ``No project facts read`` when no manifest was read, ``No project facts listed`` when one
    was and yielded no line; the sentences that follow say which manifests were read, which
    files were present and not read and why, which version declaration was not followed, and
    why no stack was read.
    """
    manifests_unread = unread_manifests(project_root)
    unread_files = {u.file for u in manifests_unread}
    read = [
        file
        for file in _MANIFEST_FILES
        if (project_root / file).is_file() and file not in unread_files
    ]
    unread = _unread(project_root, manifests_unread, read)
    sentences: list[str] = []
    if read:
        sentences.append(_read_sentence(project_root, read))
    elif not unread:
        sentences.append(_NO_MANIFEST)
    if unread:
        sentences.append(f"Beadloom could not read {_with_reasons(unread)}.")
    sentences.extend(_version_sentences(project_root, read))
    flow_present = (project_root / FLOW_CONFIG_RELPATH).is_file()
    sentences.append(_FLOW_REFUSED if flow_present else _NO_FLOW_FILE)
    label = "listed" if read else "read"
    return f"- _No project facts {label}: {' '.join(sentences)}_"
