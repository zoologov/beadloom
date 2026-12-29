"""Read the retired release's files only in the offline kit."""

from __future__ import annotations

import json
import posixpath
import re
from dataclasses import asdict, dataclass, field, replace
from typing import TYPE_CHECKING, Any
from urllib.parse import quote, unquote
from uuid import UUID

import yaml

from beadloom.application.site.markdown_positions import normalise
from beadloom.application.site.markdown_source import Edit, apply_edits, read_markdown
from beadloom.application.work.catalog import DUTIES, ENTRIES, templates
from beadloom.application.work.plan_model import PlanningError, route
from beadloom.application.work.project_documents import render
from beadloom.application.work.project_model import Book, Milestone, Outcome, identifier
from beadloom.application.work.projection import active
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.doc_roots import valid_work_root
from beadloom.onboarding.composed_core import core_carriers, core_digest
from beadloom.onboarding.guard_hooks import _HOOK_SCRIPT, EDIT_MATCHER, HOOK_EVENT, hook_command

from .assignments import Hold, bind, read_rows, revalidate
from .configuration import guide, retire_client, update_yaml
from .issues import import_history
from .storage import MigrationError, fingerprint, folded, relative, sha, tree, unique_fields

if TYPE_CHECKING:
    from pathlib import Path

    from beadloom.application.work.item import Item

FLOW = ".beadloom/flow.yml"
CONFIG = ".beadloom/config.yml"
MANIFEST = ".beadloom/flow-manifest.json"
GUIDANCE = ".beadloom/flow/project.md"
OVERLAYS = (
    GUIDANCE,
    *(f".beadloom/flow/roles/{r}.md" for r in DUTIES),
    *(f".beadloom/flow/commands/{c}.md" for c in ENTRIES),
)
SHARED = ".beadloom/flow/claude/CLAUDE.md"
SCRIPT = ".claude/hooks/beadloom-guard.sh"
SETTINGS = ".claude/settings.json"


@dataclass(frozen=True)
class Rule:
    path: str
    start: int
    end: int
    group: str
    destination: str
    verification: str
    owner: str = ""


@dataclass(frozen=True)
class Recipe:
    project: str
    old_epoch: str
    outcomes: tuple[Outcome, ...]
    rules: tuple[Rule, ...] = ()
    old_home: str = ".claude/development"
    home: str = "development"
    items: tuple[Item, ...] = ()
    replacements: tuple[tuple[str, str], ...] = ()
    rewrite: tuple[str, ...] = ()
    supplements: tuple[tuple[int, int, int, str], ...] = ()
    active_preimages: tuple[tuple[str, str], ...] = ()
    backlog: tuple[tuple[str, str], ...] = ()
    retain: tuple[tuple[str, str, str], ...] = ()
    holds: tuple[Hold, ...] = ()
    tracker_project_id: str = ""
    issue_pairs: tuple[tuple[int, str, str], ...] = ()


@dataclass(frozen=True)
class Gap:
    path: str
    reason: str


@dataclass(frozen=True)
class Preview:
    project: str
    digest: str
    blockers: tuple[Gap, ...]
    destinations: dict[str, str]
    fingerprints: dict[str, str]
    issues: tuple[int, ...]
    gaps: tuple[int, ...]
    rules: tuple[Rule, ...]
    inventory: dict[str, str] = field(repr=False)
    images: dict[str, bytes] = field(repr=False)
    book: Book = field(repr=False)
    backlog: int = 0
    holds: int = 0

    def report(self) -> dict[str, Any]:
        return {
            "project": self.project,
            "digest": self.digest,
            "files": len(self.inventory),
            "raw": {k: self.inventory[k] for k in self.destinations if k in self.inventory},
            "preserved": sorted(
                k
                for k in self.inventory
                if k.startswith(
                    (".cursor/", ".claude/", ".windsurf/", ".git/hooks/", ".github/workflows/")
                )
                and k not in self.destinations
                and self.inventory[k].startswith("f:")
            ),
            "blockers": [asdict(v) for v in self.blockers],
            "destinations": self.destinations,
            "managed": self.fingerprints,
            "records": self.issues,
            "gaps": self.gaps,
            "backlog": self.backlog,
            "holds": self.holds,
            "tracker_export": ".beads/issues.jsonl" in self.inventory,
            "rules": [asdict(v) for v in self.rules],
            "outputs": {path: sha(data) for path, data in self.images.items()},
        }


def verify_native(repo: Path, expected: str) -> None:
    """Pin the logical UUID separately from a host's physical database binding."""
    home = repo / ".beads"
    metadata = home / "metadata.json"
    database = home / "embeddeddolt"
    if (home / "redirect").exists() or (home / "redirect").is_symlink():
        raise MigrationError("tracker_identity")
    if not expected and not metadata.exists() and not database.exists():
        return
    try:
        if (
            not isinstance(expected, str)
            or not expected
            or str(UUID(expected)) != expected
            or not UUID(expected).int
            or home.is_symlink()
            or metadata.is_symlink()
            or not metadata.is_file()
            or database.is_symlink()
        ):
            raise MigrationError("tracker_identity")
        settings = json.loads(metadata.read_bytes(), object_pairs_hook=unique_fields)
        if (
            not isinstance(settings, dict)
            or settings.get("backend") != "dolt"
            or settings.get("dolt_mode") != "embedded"
            or settings.get("project_id") != expected
        ):
            raise MigrationError("tracker_identity")
        name = settings.get("dolt_database")
        if not isinstance(name, str) or not name or not database.is_dir():
            raise MigrationError("missing_live_snapshot")
        # Beads 1.0.4 leaves an empty lock marker beside the single database.
        entries = {entry.name for entry in database.iterdir()}
        if ".lock" in entries:
            marker = database / ".lock"
            if marker.is_symlink() or not marker.is_file() or marker.stat().st_size:
                raise MigrationError("missing_live_snapshot")
            entries.remove(".lock")
        if entries != {name}:
            raise MigrationError("missing_live_snapshot")
        store = database / name
        state = store / ".dolt/repo_state.json"
        if any(p.is_symlink() for p in (store, state.parent, state)) or not state.is_file():
            raise MigrationError("missing_live_snapshot")
        targets = json.loads(state.read_bytes(), object_pairs_hook=unique_fields)
        if not isinstance(targets, dict) or any(
            targets.get(k, {}) != {} for k in ("remotes", "backups")
        ):
            raise MigrationError("external_tracker_target")
    except (OSError, ValueError, TypeError) as exc:
        raise MigrationError("tracker_identity") from exc


def _settings(data: bytes) -> bytes | None:
    try:
        values = json.loads(data, object_pairs_hook=unique_fields)
        if not isinstance(values, dict):
            raise MigrationError("invalid_settings")
        hooks = values.get("hooks", {})
        entries = hooks.get(HOOK_EVENT, [])
        if not isinstance(entries, list):
            raise MigrationError("invalid_settings")
    except (ValueError, AttributeError) as exc:
        raise MigrationError("invalid_settings") from exc
    own = [
        {"matcher": EDIT_MATCHER, "hooks": [{"type": "command", "command": hook_command(n)}]}
        for n in ("working-branch", "bead-claimed")
    ]
    kept = [entry for entry in entries if entry not in own]
    if len(kept) != len(entries):
        if kept:
            hooks[HOOK_EVENT] = kept
        else:
            del hooks[HOOK_EVENT]
        if not hooks:
            values.pop("hooks")
    if "beadloom-guard.sh" in json.dumps(hooks):
        raise MigrationError("ambiguous_hook")
    if len(kept) == len(entries):
        return data
    return (json.dumps(values, indent=2, ensure_ascii=False) + "\n").encode() if values else None


def _yaml(raw: str) -> dict[str, Any]:
    node = yaml.compose(raw, Loader=yaml.SafeLoader)

    def unique(value: yaml.Node | None, depth: int) -> None:
        if depth > 64:
            raise MigrationError("nested_configuration")
        if isinstance(value, yaml.MappingNode):
            keys = set()
            for key, sub in value.value:
                if key.value in keys or key.tag != "tag:yaml.org,2002:str":
                    raise MigrationError("duplicate_field")
                keys.add(key.value)
                unique(sub, depth + 1)
        elif isinstance(value, yaml.SequenceNode):
            for sub in value.value:
                unique(sub, depth + 1)

    unique(node, 0)
    data = yaml.safe_load(raw)
    if not isinstance(data, dict):
        raise MigrationError("invalid_configuration")
    return data


def _known(path: str) -> bool:
    parent, _, name = path.rpartition("/")
    if path in core_carriers():
        return True
    if parent in {".claude/agents", ".cursor/agents"}:
        return name in {role + ".md" for role in DUTIES}
    if parent == ".claude/commands":
        return name in {command + ".md" for command in ENTRIES}
    return parent == ".cursor/rules" and name in {f"beadloom-{c}.mdc" for c in ENTRIES}


def _url_end(content: bytes, start: int) -> int:
    """Stop at this destination's end, regardless of what separates adjacent links."""
    angled = content[start - 1 : start] == b"<"
    depth = 0
    i = start
    while i < len(content):
        char = content[i]
        if char in b"\r\n>":
            break
        if char == ord("\\"):
            i += 2
            continue
        if not angled:
            if char == ord("("):
                depth += 1
            elif char == ord(")"):
                if not depth:
                    break
                depth -= 1
            elif not depth and char in b' \t<"`':
                break
        i += 1
    return i


class _Inventory:
    def __init__(self, source: Path, recipe: Recipe):
        self.source = source
        self.recipe = recipe
        self.files = tree(source)
        self.blockers: list[Gap] = []
        self.moves: dict[str, str] = {}
        self.hashes: dict[str, str] = {}
        self.images: dict[str, bytes] = {}
        self.issue_targets: set[str] = set()
        self.book = Book("", "", list(recipe.outcomes))

    def gap(self, path: str, reason: str) -> None:
        self.blockers.append(Gap(path, reason))

    def image(self, name: str, data: bytes, *, replace: bool = False) -> None:
        name = relative(name)
        if (not replace and name in self.files) or name in self.images:
            self.gap(name, "destination_collision")
        self.images[name] = data

    def sources(self) -> None:
        if ".git/config" in self.files:
            local = (self.source / ".git/config").read_text(encoding="utf-8")
            if re.search(
                r"^\s*(?:(?:hookspath|worktree)\s*=|\[include(?:if)?[ \]])", local, re.M | re.I
            ):
                self.gap(".git/config", "external_git_configuration")
        for path in (".git/hooks/pre-commit", ".git/hooks/pre-push", ".git/hooks/post-merge"):
            if path in self.files and b"active-sync --stage" in (self.source / path).read_bytes():
                self.gap(path, "retired_hook_needs_review")
        instructions = ".beadloom/AGENTS.md"
        if instructions in self.files:
            try:
                guidance = guide(self.source)
                if (self.source / instructions).read_bytes() != guidance:
                    self.moves[instructions] = instructions
                    self.image(instructions, guidance, replace=True)
            except MigrationError as exc:
                self.gap(instructions, str(exc))
        written = {}
        if MANIFEST in self.files:
            doc = json.loads(
                (self.source / MANIFEST).read_bytes(), object_pairs_hook=unique_fields
            )
            if (
                not isinstance(doc, dict)
                or doc.get("version") != 1
                or not isinstance(doc.get("written"), dict)
            ):
                raise MigrationError("invalid_manifest")
            written = doc["written"]
            self.moves[MANIFEST] = ""
        for name in self.files:
            if _known(name) and name not in written:
                self.gap(name, "unowned_artifact")
        for rule in self.recipe.rules:
            if rule.path not in written:
                self.gap(rule.path, "unknown_rule_source")
        for path, expected in written.items():
            if not _known(path):
                self.gap(path, "unrecognised_manifest_entry")
                continue
            if path not in self.files:
                self.gap(path, "missing_managed_file")
                continue
            body = (self.source / path).read_bytes()
            text = body.decode()
            measured = core_digest(text) if path in core_carriers() else sha(body)
            self.hashes[path] = measured
            if measured != expected:
                self.gap(path, "modified_managed_file")
            covered = 0
            for r in sorted(
                (r for r in self.recipe.rules if r.path == path), key=lambda r: r.start
            ):
                if (
                    r.start != covered + 1
                    or r.end < r.start
                    or not all(v.strip() for v in (r.group, r.destination, r.verification))
                ):
                    self.gap(path, "missing_disposition")
                if not r.owner.strip():
                    self.gap(path, "unassigned_rule:" + r.group)
                covered = r.end
            if covered != len(text.splitlines()) or not covered:
                self.gap(path, "missing_disposition")
            self.moves[path] = ""
        for client in (
            ".mcp.json",
            ".cursor/mcp.json",
            ".cursorrules",
            ".windsurfrules",
            ".clinerules",
        ):
            if client not in self.files:
                continue
            try:
                content = retire_client(self.source / client)
            except (MigrationError, ValueError) as exc:
                self.gap(
                    client, str(exc) if isinstance(exc, MigrationError) else "invalid_client_file"
                )
                continue
            if content is None:
                self.moves[client] = ""
            elif content != (self.source / client).read_bytes():
                self.moves[client] = client
                self.image(client, content, replace=True)
        if SCRIPT in self.files:
            if (self.source / SCRIPT).read_bytes() != _HOOK_SCRIPT.encode():
                self.gap(SCRIPT, "modified_guard")
            else:
                self.moves[SCRIPT] = ""
        if SETTINGS in self.files:
            data = (self.source / SETTINGS).read_bytes()
            try:
                new = _settings(data)
            except MigrationError as exc:
                self.gap(SETTINGS, str(exc))
            else:
                if new != data:
                    if SCRIPT not in self.moves:
                        self.gap(SCRIPT, "missing_guard")
                    self.moves[SETTINGS] = SETTINGS if new else ""
                    if new:
                        self.image(SETTINGS, new, replace=True)

    def _yaml_source(self, name: str) -> str:
        return (self.source / name).read_text(encoding="utf-8") if name in self.files else "{}\n"

    def layers(self) -> None:
        recipe = self.recipe
        flow = self._yaml_source(FLOW)
        layers = _yaml(flow)
        if "work" in layers:
            raise MigrationError("existing_binding")
        if not identifier(recipe.project) or not recipe.old_epoch.strip():
            raise MigrationError("invalid_project")
        if (
            not recipe.outcomes
            or len({o.id for o in recipe.outcomes}) != len(recipe.outcomes)
            or any(
                not identifier(o.id)
                or not all(t.strip() for t in (o.title, o.priority, o.decision))
                for o in recipe.outcomes
            )
        ):
            raise MigrationError("missing_outcome")
        layers.pop("tools", None)
        if SHARED in self.files:
            raw = (self.source / SHARED).read_bytes()
            if GUIDANCE in self.files and (self.source / GUIDANCE).read_bytes() != raw:
                self.gap(GUIDANCE, "conflicting_rules")
            self.moves[SHARED] = GUIDANCE
            self.image(GUIDANCE, raw, replace=True)
        for name in self.files:
            if (
                (
                    name.startswith(".beadloom/flow/")
                    and self.files[name].startswith("f:")
                    and name != SHARED
                )
                and name != GUIDANCE
                and not name.startswith(
                    (
                        ".beadloom/flow/roles/",
                        ".beadloom/flow/commands/",
                        ".beadloom/flow/templates/",
                    )
                )
            ):
                self.gap(name, "unclassified_overlay")
        for path, text in recipe.replacements:
            if path not in OVERLAYS:
                raise MigrationError("invalid_overlay")
            old = self.images.get(
                path, (self.source / path).read_bytes() if path in self.files else b""
            )
            if old and old not in text.encode():
                self.gap(path, "discarded_addition")
            self.images[path] = text.encode()
        if any(rule.destination == "federation.export" for rule in recipe.rules):
            from beadloom.graph.federation import EXPORT_SCHEMA_VERSION

            guidance = self.images.get(
                GUIDANCE, (self.source / GUIDANCE).read_bytes() if GUIDANCE in self.files else b""
            )
            reference = (
                f"`beadloom export` writes federation schema v{EXPORT_SCHEMA_VERSION}. "
                "Source `beadloom.graph.federation.export.EXPORT_SCHEMA_VERSION`.\n"
            ).encode()
            if reference not in guidance:
                self.images[GUIDANCE] = guidance + (b"\n" if guidance else b"") + reference
        if any(k in layers for k in ("skip_review", "disable_guards", "waive_checks", "bypass")):
            self.gap(FLOW, "unsafe_override")
        overlays = layers.get("overlays", {})
        if not isinstance(overlays, dict) or overlays.get("suppress"):
            self.gap(FLOW, "unresolved_suppression")
        self.image(FLOW, update_yaml(flow, layers), replace=True)

    def documents(self) -> dict[str, str]:
        recipe = self.recipe
        raw_config = self._yaml_source(CONFIG)
        config = _yaml(raw_config)
        if "work" in config:
            raise MigrationError("existing_binding")
        old, home = relative(recipe.old_home), relative(recipe.home)
        if old.partition("/")[0].lower() in (".git", ".beads", ".beadloom"):
            raise MigrationError("unsafe_source_root")
        if home.startswith(".") or "/" in home or not valid_work_root(f"{home}/docs/features"):
            raise MigrationError("invalid_development_root")
        if old != home and any(folded(path) == folded(home) for path in self.files):
            self.gap(home, "root_collision")
        if old not in self.files or not self.files[old].startswith("d:"):
            raise MigrationError("missing_development_root")
        history, special = import_history(
            self.source,
            self.files,
            old,
            config,
            recipe.supplements,
            recipe.issue_pairs,
            project=self._issue_text,
        )
        self.book.restore(tuple(history))
        for path, tail in special.items():
            self.moves[path] = f"{home}/{tail}" if tail else ""
            # Reservations are part of the numbered records rendered below.
            if tail.startswith("archive/"):
                self.image(self.moves[path], (self.source / path).read_bytes())
        for path, stamp in self.files.items():
            if not path.startswith(old + "/") or path in special:
                continue
            suffix = path[len(old) + 1 :]
            dest = f"{home}/{suffix}"
            # Only the renderer may populate Issues. Empty subdirectories
            # also survive an in-place conversion and would block the reader.
            if folded(suffix).partition("/")[0] == "issues" and (
                stamp.startswith("f:") or (old == home and suffix != "Issues")
            ):
                self.gap(dest, "destination_collision")
                continue
            if not stamp.startswith("f:"):
                continue
            self.moves[path] = dest
            content = (self.source / path).read_bytes()
            if path in recipe.rewrite:
                content = self.relink(content, path, special)
            if suffix == "ROADMAP.md":
                self.book.strategy = content.decode()
                continue
            self.image(dest, content, replace=old == home)
        if not self.book.strategy.strip():
            self.gap(old + "/ROADMAP.md", "missing_roadmap")
        for name in recipe.rewrite:
            if name in self.moves:
                continue
            if not name.startswith(
                (".github/workflows/", ".beadloom/_graph/", "docs/", "tests/")
            ) and name not in ("AGENTS.md", "README.md", ".gitlab-ci.yml"):
                raise MigrationError("unowned_rewrite")
            content = (self.source / relative(name)).read_bytes()
            self.image(name, self.relink(content, name, special), replace=True)
            self.moves[name] = name
        for item in recipe.items:
            key = item.created.key
            if (
                not identifier(key)
                or key in self.book.work
                or item.approval.outcome not in {v.id for v in recipe.outcomes}
            ):
                raise MigrationError("invalid_item_binding")
            if any(c.offered_to or c.retirement is not None for c in item.claims.values()):
                raise MigrationError("pending_transfer")
            status = "complete" if item.completion else "in progress"
            self.book.work[key] = Milestone(item.approval.outcome, sorted(item.claims), status)
            for number in item.approval.issues:
                self.book.get(number).link(key)
            folder = f"{home}/docs/features/{key}/"
            try:
                brief = "brief" in route(item.approval.work_type)
            except PlanningError as exc:
                raise MigrationError("approval_changed") from exc
            expected = {"BRIEF"} if brief else {"PRD", "RFC", "CONTEXT", "PLAN"}
            documents = {
                kind: "sha256:" + sha(self.images[folder + kind + ".md"])
                for kind in ("BRIEF", "PRD", "RFC", "CONTEXT", "PLAN")
                if folder + kind + ".md" in self.images
            }
            if (
                documents.keys() != expected
                or len(item.approval.documents) != len(expected)
                or dict(item.approval.documents) != documents
            ):
                raise MigrationError("approval_changed")
            relocated(item, recipe)
            path = folder + "ACTIVE.md"
            original = self.images.get(path)
            if original != active(item):
                if original is None or dict(recipe.active_preimages).get(key) != sha(original):
                    raise MigrationError("active_mismatch")
                self.image(f"{home}/archive/work/{key}/ACTIVE.md", original)
            self.images[path] = active(revalidate(item))
        for path, content in render(self.book, "docs/features").items():
            dest = f"{home}/{path}"
            # In place, only a consumed source may yield to its generated view.
            consumed = path == "ROADMAP.md" or (
                dest in special and self.files[dest].startswith("f:")
            )
            self.image(dest, content, replace=old == home and consumed)

        # A source directory can exist yet have no files moved to it.
        for target in sorted(self.issue_targets):
            if target in self.images or (target in self.files and target not in self.moves):
                continue
            if not any(path.startswith(target + "/") for path in self.images):
                self.gap(target, "unresolved_issue_link")

        # Translate legacy references once, before writing the new binding.
        # In place, the old log and the new index may have the same name.
        before = self._relink_yaml(raw_config, special)
        try:
            config = _yaml(before)
        except yaml.YAMLError as exc:
            raise MigrationError("invalid_rewritten_configuration") from exc
        config["work"] = {
            "version": 1,
            "project_id": recipe.project,
            "root": home + "/docs/features",
        }
        config["issue_log"] = {"path": home + "/Issues.md", "ledger": home + "/Issues"}
        quality = config.setdefault("doc_quality", {})
        if not isinstance(quality, dict):
            raise MigrationError("invalid_doc_quality")
        if "paths" not in quality:
            # YAML aliases may share this dictionary with unrelated fields.
            config["doc_quality"] = {**quality, "paths": [home + "/docs/features/*/*.md"]}
        rendered = update_yaml(before, config)
        if _yaml(rendered.decode()) != config:
            raise MigrationError("configuration_mismatch")
        self.image(CONFIG, rendered, replace=True)
        return special

    def _issue_text(self, body: str, origin: str, special: dict[str, str]) -> str:
        """Resolve active Markdown against its own source before embedding it in Issues/."""
        text = normalise(body)
        source = read_markdown(text, front_matter=False)
        old, home = self.recipe.old_home, self.recipe.home
        parent = f"{home}/Issues"
        edits = []
        spans = [link.destination for link in source.links if link.destination is not None]
        spans.extend(definition.destination for definition in source.definitions)
        for start, end in spans:
            if text[start:end].startswith("<"):
                start, end = start + 1, end - 1
            url = text[start:end]
            if re.match(r"(?:[a-zA-Z][a-zA-Z0-9+.-]*:|/)", url):
                continue
            path = re.split("[?#]", url, maxsplit=1)[0]
            if not path:
                continue
            decoded = unquote(path, errors="strict")
            original = posixpath.normpath(posixpath.join(posixpath.dirname(origin), decoded))
            if original != "." and original not in self.files:
                raise MigrationError("unresolved_issue_link")
            if original in special:
                target = f"{home}/{special[original]}" if special[original] else parent
            elif original == old or original.startswith(old + "/"):
                target = home + original[len(old) :]
            else:
                target = self.moves.get(original, original)
            if not target:
                raise MigrationError("unresolved_issue_link")
            if target != ".":
                self.issue_targets.add(target)
            if posixpath.normpath(posixpath.join(parent, decoded)) != target:
                destination = quote(posixpath.relpath(target, parent))
                edits.append(Edit(start, start + len(path), destination))
        if not edits:
            return body
        if origin not in self.recipe.rewrite:
            if Gap(origin, "unreviewed_reference") not in self.blockers:
                self.gap(origin, "unreviewed_reference")
            return body
        return apply_edits(text, edits)

    def _relink_yaml(self, raw: str, special: dict[str, str]) -> str:
        """Rewrite complete scalar tokens, including keys, without touching comments."""
        from yaml.tokens import ScalarToken

        # Visit every original scalar once. A composed alias points at the
        # source anchor, which may be an independent field needing a rewrite.
        pieces: list[str] = []
        cursor = 0
        for token in yaml.scan(raw, Loader=yaml.SafeLoader):
            if not isinstance(token, ScalarToken):
                continue
            start, end = token.start_mark.index, token.end_mark.index
            # YAML can retain Unicode line breaks. Split before encoding so
            # byte-oriented link boundaries also see the end of those lines.
            translated = re.sub(
                r"[^\r\n\x85\u2028\u2029]+",
                lambda line: self.relink(line[0].encode(), CONFIG, special).decode(),
                token.value,
            )
            if translated == token.value:
                continue
            trailing = ""
            if token.style in ("|", ">"):
                block = raw[start:end]
                if "#" in block.splitlines()[0]:
                    raise MigrationError("review_block_configuration")
                # token.value already reflects folding and chomping. Keep the
                # following key on a separate line when replacing the scalar.
                trailing = block[len(block.rstrip("\r\n\x85\u2028\u2029")) :]
            # YAML folds NEL in quoted text. Escape line separators and
            # non-printable BMP characters, but retain literal Unicode so an
            # ordinary key does not expand beyond YAML's simple-key limit.
            quoted = re.sub(
                r"[\x7f-\x9f\u2028\u2029\ufeff\ufffe\uffff]",
                lambda m: f"\\u{ord(m[0]):04x}",
                json.dumps(translated, ensure_ascii=False),
            )
            if yaml.safe_load(quoted) != translated:
                raise MigrationError("configuration_mismatch")
            pieces.extend((raw[cursor:start], quoted, trailing))
            cursor = end
        pieces.append(raw[cursor:])
        # The caller validates the result with _yaml, including duplicate keys.
        return "".join(pieces)

    def relink(self, content: bytes, name: str, special: dict[str, str]) -> bytes:
        """Rewrite a complete project path once, never a suffix of a URL or another path."""
        old, home = self.recipe.old_home, self.recipe.home
        replacements = {p: f"{home}/{s}" for p, s in special.items() if s}
        # A local link can also point from the roadmap (or a nested document)
        # straight to the old log, archive or reservation.
        for source, tail in special.items():
            if tail:
                local = posixpath.relpath(source, posixpath.dirname(name))
                dest = self.moves.get(name, name)
                replacements[local] = posixpath.relpath(f"{home}/{tail}", posixpath.dirname(dest))
        prefix = old + "/"
        replacements[prefix] = home + "/"
        # A file with a similar name (Feedback.md.bak) moves under the new
        # root but is not the archived Feedback.md itself.
        choices = [
            re.escape(path) + r"""(?=$|[\s?#)\]}>"'`,;])"""
            for path in replacements
            if path != prefix
        ]
        choices.append(re.escape(prefix))
        boundary = r"""(?<![^\s(<\[{="'`,:])"""
        pattern = boundary + r"(?P<relative>(?:\.\.?/)*)(?P<target>" + "|".join(choices) + ")"
        depth = name.count("/")
        new_depth = self.moves.get(name, name).count("/")
        if depth != new_depth:
            # Rebase other project files before a suffix can match a local ledger alias.
            root = rf"(?P<root>(?:\./)*(?:\.\./){{{depth}}})(?!\.\./|{re.escape(prefix)})"
            pattern = boundary + root + "|" + pattern
        # An absolute URI need not have an authority (for example, mailto:).
        # Keep its query and fragment opaque, including assignments after "=".
        external = boundary + r"(?:[A-Za-z][A-Za-z0-9+.-]*:|/|[?#])(?=\S)"
        protected_until = 0

        def mapped(match: re.Match[bytes]) -> bytes:
            nonlocal protected_until
            if match.start() < protected_until:
                return match[0]
            if match.lastgroup == "root":
                return b"../" * new_depth
            relative, target = match["relative"], match["target"]
            if target is None:
                protected_until = _url_end(content, match.start())
                return match[0]
            if b"../" in relative:
                # A relative prefix must reach the project root from this file.
                if relative.count(b"../") != depth or (
                    target != prefix.encode() and target.decode() not in special
                ):
                    return match[0]
                relative = b"../" * new_depth
            destination = replacements[target.decode()]
            if destination != target.decode() and name.lower().endswith((".md", ".markdown")):
                # A path in a Markdown destination is a URL. Bare project paths
                # (including YAML scalars) must keep the literal directory name.
                start = match.start()
                lead = content[content.rfind(b"\n", 0, start) + 1 : start]
                if re.search(rb"(?:\]\(|^ {0,3}\[[^\]]+\]:)\s*<?$", lead):
                    destination = quote(destination)
            return relative + destination.encode()

        return re.sub((external + "|" + pattern).encode(), mapped, content)

    def plan(self) -> Preview:
        for action in (self.sources, self._convert, self._native, self._tracker):
            try:
                action()
            except (MigrationError, TrackerError) as exc:
                self.gap("", str(exc))
            except (ValueError, TypeError, yaml.YAMLError, RecursionError, OSError) as exc:
                self.gap("", type(exc).__name__)
        retained = {folded(n): n for n in self.files if n not in self.moves}
        for name in self.images:
            key = folded(name)
            if key in retained and retained[key] != name:
                self.gap(name, "case_collision")
            retained[key] = name
        numbers = tuple(sorted(self.book.entries))
        gaps = tuple(i for i in range(1, max(numbers, default=0)) if i not in self.book.entries)
        digest = fingerprint(
            (
                asdict(self.recipe),
                self.files,
                self.moves,
                {p: sha(v) for p, v in self.images.items()},
            )
        )
        return Preview(
            self.recipe.project,
            digest,
            tuple(self.blockers),
            self.moves,
            self.hashes,
            numbers,
            gaps,
            self.recipe.rules,
            self.files,
            self.images,
            self.book,
            len(self.recipe.backlog),
            len(self.recipe.holds),
        )

    def _native(self) -> None:
        verify_native(self.source, self.recipe.tracker_project_id)

    def _tracker(self) -> None:
        path = ".beads/issues.jsonl"
        if path in self.files:
            bind(read_rows((self.source / path).read_bytes()), self.recipe)
        elif (
            self.recipe.backlog
            or self.recipe.items
            or self.recipe.holds
            or self.recipe.tracker_project_id
        ):
            self.gap(path, "missing_export")

    def _convert(self) -> None:
        self.layers()
        special = self.documents()
        retained = set()
        for name, digest, reason in self.recipe.retain:
            if (
                not isinstance(name, str)
                or not name.startswith(("tests/", "docs/"))
                or name in self.moves
                or name in retained
                or not isinstance(reason, str)
                or not reason.strip()
                or not self.files.get(name, "").startswith("f:")
                or self.files[name].split(":")[-1] != digest
                or (self.recipe.old_home + "/").encode() not in (self.source / name).read_bytes()
            ):
                self.gap(name if isinstance(name, str) else "", "invalid_retention")
                continue
            retained.add(name)
        # Only known active consumers may be rewritten. An unreviewed
        # reference is a blocker, even when the file itself is unowned.
        for name, stamp in self.files.items():
            if not stamp.startswith("f:") or name in self.moves or name in retained:
                continue
            consumer = name in {"AGENTS.md", "README.md", ".gitlab-ci.yml"} or name.startswith(
                (".github/workflows/", ".beadloom/_graph/", "docs/", "tests/")
            )
            if not consumer:
                continue
            consumer_bytes = (self.source / name).read_bytes()
            if (self.recipe.old_home + "/").encode() not in consumer_bytes:
                continue
            if (
                self.recipe.old_home != self.recipe.home
                or self.relink(consumer_bytes, name, special) != consumer_bytes
            ):
                self.gap(name, "unreviewed_reference")
        # Check the effective policy, including additions read in place by read_policy.
        for name in (*OVERLAYS, *(f".beadloom/flow/templates/{t}.md" for t in templates())):
            body = self.images.get(name)
            if body is None and name in self.files:
                body = (self.source / name).read_bytes()
            if body and re.search(
                rb"setup-agentic-flow|shared writable (?:tree|checkout)|/task-init\b", body, re.I
            ):
                self.gap(name, "unsafe_instruction")


def relocated(item: Item, recipe: Recipe) -> Item:
    """Accept one complete binding under a known root, never mixed or partial paths."""
    kinds = [name for name, _ in item.approval.documents] + ["ACTIVE"]
    names = [f"docs/features/{item.created.key}/{kind}.md" for kind in kinds]
    paths = item.created.documents
    if len(paths) != len(names) or not any(
        set(paths) == {f"{home}/{name}" for name in names}
        for home in (recipe.old_home, "development", recipe.home)
    ):
        raise MigrationError("approval_changed")
    target = tuple(f"{recipe.home}/{name}" for name in names)
    return replace(item, created=replace(item.created, documents=target))


def preview(source: Path, recipe: Recipe) -> Preview:
    return _Inventory(source, recipe).plan()
