"""Read the proposed local workflow without treating checkout data as authority."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path, PureWindowsPath

import yaml

from beadloom.application.work import protection, role_model
from beadloom.application.work.catalog import DUTIES, ENTRIES, VERSION, templates
from beadloom.application.work.plan_model import route
from beadloom.infrastructure.doc_roots import (
    DEFAULT_ROOTS,
    SPACE_TO_BE,
    valid_project_id,
    valid_work_root,
)
from beadloom.infrastructure.mcp_tools import MAX_WORK_FILE_BYTES, YAML_INPUT_ERRORS


class InvalidPolicyError(ValueError):
    """The local definition is ambiguous, unreadable or outside its project."""


def project_file(root: Path, relative: str) -> Path:
    """Reject alternate path syntax and links at any component, including dangling links."""
    if (
        not relative
        or "\x00" in relative
        or "\\" in relative
        or PureWindowsPath(relative).drive
        or any(part in {"", ".", ".."} for part in relative.split("/"))
    ):
        raise InvalidPolicyError("Expected a project-relative path.")
    path = root
    for part in relative.split("/"):
        path /= part
        if path.is_symlink():
            raise InvalidPolicyError("Workflow sources cannot be symbolic links.")
    return path


def competing_root(root: Path, planning: str, key: str) -> bool:
    """Check prior locations only for collisions. Never take work from a second root."""
    standard = "development/docs/features"
    if planning != standard and project_file(root, f"{standard}/{key}").exists():
        return True
    for pattern in DEFAULT_ROOTS[SPACE_TO_BE]:
        if not pattern.endswith("/*/*.md"):
            continue
        legacy = pattern.removesuffix("/*/*.md")
        if legacy == planning:
            continue
        folder = f"{legacy}/{key}"
        if project_file(root, f"{folder}/ACTIVE.md").is_file() and any(
            project_file(root, f"{folder}/{doc}.md").is_file()
            for doc in ("BRIEF", "PRD", "RFC", "CONTEXT", "PLAN")
        ):
            return True
    return False


def _text(root: Path, relative: str) -> str:
    path = project_file(root, relative)
    try:
        info = path.stat()
    except FileNotFoundError:
        return ""
    if not path.is_file() or info.st_size > MAX_WORK_FILE_BYTES:
        raise InvalidPolicyError(f"Expected a regular file of at most 1 MiB at {relative}.")
    return path.read_text(encoding="utf-8")


def _mapping(data: object) -> dict[str, object]:
    if not isinstance(data, dict) or not all(isinstance(k, str) for k in data):
        raise InvalidPolicyError("Expected a mapping with text keys.")
    return dict(data)


def _configuration(root: Path, name: str) -> dict[str, object]:
    text = _text(root, f".beadloom/{name}.yml")
    try:
        data = yaml.safe_load(text) if text.strip() else {}
    except YAML_INPUT_ERRORS:
        raise InvalidPolicyError(f"Cannot read .beadloom/{name}.yml.") from None
    return _mapping(data)


@dataclass(frozen=True)
class Policy:
    """A preview of declared rules. None of these fields proves authority."""

    project: str | None
    root: str
    language: str
    digest: str
    guidance: str
    roles: dict[str, str]
    commands: dict[str, str]
    documents: dict[str, str]


def _extend(root: Path, kind: str, defaults: dict[str, str]) -> dict[str, str]:
    result = {}
    for name, body in defaults.items():
        addition = _text(root, f".beadloom/flow/{kind}/{name}.md").strip()
        result[name] = body if not addition else f"{body.rstrip()}\n\n{addition}\n"
    return result


def workflow_state(root: Path) -> str:
    """Distinguish a required decision from a local pre-conversion diagnostic."""
    for name in ("config", "flow"):
        try:
            layer = _configuration(root, name)
        except (InvalidPolicyError, OSError, UnicodeError):
            # A malformed legacy file must not mask a declaration in its peer.
            continue
        if "work" in layer:
            return "required"
        if name == "flow" and "tools" in layer:
            return "migration_required"
    return "absent"


def read_policy(root: Path) -> Policy:
    """Compute one deterministic digest across all entry points."""
    config = _configuration(root, "config")
    layers = _configuration(root, "flow")
    if "tools" in layers and ("work" in config or "work" in layers):
        raise InvalidPolicyError("migration_required")
    layers.pop("tools", None)
    if "work" in layers and "work" in config:
        raise InvalidPolicyError("Declare work at one location.")
    declared = "work" in config or "work" in layers
    work = _mapping(layers.pop("work", config.get("work", {})))
    project = work.get("project_id")
    planning = work.get("root", "development/docs/features")
    version = work.get("version")
    if declared and (
        type(version) is not int or version != VERSION or not valid_project_id(project)
    ):
        raise InvalidPolicyError("Expected work.version 1 and a project_id.")
    if not valid_work_root(planning):
        raise InvalidPolicyError("Expected a literal project-relative planning root.")
    # ProjectBook keeps ROADMAP and Issues under the first directory.
    # A diagnostic document root need not be usable for managed writes.
    _, _, features = planning.partition("/")
    if not features or features.partition("/")[0].casefold() in {
        "issues",
        "issues.md",
        "roadmap.md",
    }:
        raise InvalidPolicyError("Expected a nested planning root separate from project records.")
    project_file(root, planning)
    language = layers.get("language", "en")
    if not isinstance(language, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9-]*", language):
        raise InvalidPolicyError("Expected a language tag.")
    guidance = _text(root, ".beadloom/flow/project.md").strip()
    roles = _extend(root, "roles", DUTIES)
    commands = _extend(root, "commands", {k: v.purpose for k, v in ENTRIES.items()})
    documents = _extend(root, "templates", templates())
    policy = {
        "version": VERSION,
        "work": work,
        "layers": layers,
        "guidance": guidance,
        "roles": roles,
        "entries": {k: asdict(v) for k, v in ENTRIES.items()},
        "commands": commands,
        "templates": documents,
        "routes": {kind: route(kind) for kind in ("feature", "epic", "task", "bug", "chore")},
        "enforcement": {
            "controls": protection.CONTROLS,
            "guards": sorted(protection.REQUIRED_GUARDS),
            "hooks": sorted(protection.REQUIRED_HOOKS),
            "isolation": sorted(protection.REQUIRED_DENIALS),
            "assignments": role_model.COMMON,
            "duties": role_model.DUTY_RULES,
            "acceptance": role_model.FINAL,
        },
    }
    # A configured collection is part of the authority binding, even when
    # both the previous index and all numbered issues still exist.
    if declared and "issue_log" in config:
        policy["issue_log"] = config["issue_log"]
    try:
        canonical = json.dumps(policy, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (ValueError, TypeError, RecursionError) as exc:
        raise InvalidPolicyError("Expected a finite workflow definition.") from exc
    return Policy(
        project if isinstance(project, str) else None,
        planning,
        language,
        "sha256:" + hashlib.sha256(canonical.encode()).hexdigest(),
        guidance,
        roles,
        commands,
        documents,
    )


def instructions(policy: Policy, role: str, entries: set[str]) -> dict[str, object]:
    """Resolve the same scoped duties and their origins for both transports."""
    roles = {role: policy.roles[role]} if role in policy.roles else {}
    commands = {key: policy.commands[key] for key in ENTRIES if key in entries}

    def sources(kind: str, key: str, extended: bool) -> list[str]:
        core = f"beadloom.application.work.catalog@{VERSION}"
        if extended:
            return [core, f".beadloom/flow/{kind}/{key}.md"]
        return [core]

    return {
        "guidance": policy.guidance,
        "roles": roles,
        "purposes": commands,
        "sources": {
            "project": [".beadloom/flow/project.md"] if policy.guidance else [],
            "roles": {
                key: sources("roles", key, body != DUTIES[key]) for key, body in roles.items()
            },
            "commands": {
                key: sources("commands", key, body != ENTRIES[key].purpose)
                for key, body in commands.items()
            },
        },
    }
