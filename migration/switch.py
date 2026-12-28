"""One fenced, resumable conversion to a new installation. Never edit the original."""

from __future__ import annotations

import json
import secrets
import stat
import tempfile
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Any

from beadloom.application.work.policy import read_policy
from beadloom.application.work.projection import WorkingFiles
from beadloom.application.work.protection import assess
from beadloom.application.work.records import BindingError, specifications
from beadloom.application.work.tracker import TrackerError
from beadloom.infrastructure.work_host.journal import Journal
from beadloom.services.bd_seam.client import BdUnavailableError, run_bd
from beadloom.services.bd_seam.work import BeadsTracker, embedded_identity

from .assignments import bind, revalidate
from .assignments import read_rows as _rows
from .inventory import Gap, Preview, Recipe, preview, relocated, verify_native
from .storage import (
    MigrationError,
    atomic,
    copy_verified,
    fingerprint,
    folded,
    locked,
    record,
    root,
    tree,
    unique_fields,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from beadloom.application.work.protection import ControlChannel

    from .assignments import Hold
    from .inventory import Rule


@dataclass(frozen=True)
class Operator:
    """Independent host capabilities. No callback is loaded from a repository."""

    frozen: Callable[[], bool]
    live: Callable[[Path], bytes]
    restore_check: Callable[[Path, Path], bool]
    verify: Callable[[Path, str], ControlChannel | None]
    approve: Callable[[Preview], bool]
    check_rule: Callable[[Rule], bool]
    rebind: Callable[[Path, list[dict[str, Any]]], None] | None = None
    check_hold: Callable[[Hold], bool] | None = None


@dataclass(frozen=True)
class Installation:
    root: Path
    epoch: str
    phase: str


def _require(value: bool, reason: str) -> None:
    if value is not True:
        raise MigrationError(reason)


def native_export(repo: Path, *, tracker_project_id: str) -> bytes:
    """Run bd only on a verified private copy. Even a read can stage an auto-export."""
    root(repo)
    _require(bool(tracker_project_id), "tracker_identity")
    verify_native(repo, tracker_project_id)
    source = repo / ".beads/embeddeddolt"
    metadata = repo / ".beads/metadata.json"
    settings = metadata.read_bytes()
    try:
        identity = embedded_identity(repo, tracker_id=tracker_project_id)
        snapshot = tree(source)
        with tempfile.TemporaryDirectory(prefix="beadloom-tracker-") as folder:
            isolated = Path(folder).resolve()
            _require(
                not isolated.is_relative_to(repo)
                and not any((p / ".git").exists() for p in isolated.parents),
                "unsafe_tracker_scratch",
            )
            target = isolated / ".beads/embeddeddolt"
            target.parent.mkdir(mode=0o700)
            copy_verified(source, target, snapshot)
            atomic(target.parent / "metadata.json", settings)
            verify_native(isolated, tracker_project_id)
            scratch = BeadsTracker(isolated, tracker_id=tracker_project_id)
            output = isolated / "snapshot.jsonl"
            result = run_bd(
                ["export", "--readonly", "--sandbox", "--db", str(target), "-o", str(output)],
                cwd=str(isolated),
            )
            _require(result.ok and output.is_file() and not output.is_symlink(), "tracker_export")
            data = output.read_bytes()
            _require(
                scratch.identity == embedded_identity(isolated, tracker_id=tracker_project_id),
                "tracker_changed",
            )
        _require(
            identity == embedded_identity(repo, tracker_id=tracker_project_id)
            and metadata.read_bytes() == settings
            and tree(source) == snapshot,
            "tracker_changed",
        )
        return data
    except (TrackerError, BdUnavailableError, OSError) as exc:
        raise MigrationError("tracker_export") from exc


def _rebind_intent(files: dict[str, str], expected: str) -> str:
    """Pin every path outside the export and the live embedded database."""
    retained = {
        path: stamp
        for path, stamp in files.items()
        if not path.startswith((".beads/embeddeddolt/", ".beads/embedded/"))
    }
    export = ".beads/issues.jsonl"
    if export in retained:
        retained[export] = retained[export].rpartition(":")[0]  # Keep type and permissions.
    return fingerprint((retained, expected))


def _recovery_input(path: Path) -> Path:
    """An original volume may be absent. Existing components must still be real directories."""
    if not path.is_absolute() or ".." in path.parts or path.resolve() != path:
        raise MigrationError("unsafe_root")
    for part in (*reversed(path.parents), path):
        try:
            mode = part.lstat().st_mode
        except FileNotFoundError:
            return path
        if not stat.S_ISDIR(mode):
            raise MigrationError("unsafe_root")
    return root(path)


@dataclass(frozen=True)
class Switch:
    source: Path
    private: Path
    vault: Path
    recipe: Recipe
    operator: Operator

    def _layout(self, *, recovery: bool = False) -> None:
        check = _recovery_input if recovery else root
        roots = (check(self.source), check(self.private), self.vault)
        root(self.vault.parent)
        if not self.vault.is_absolute() or self.vault.resolve() != self.vault:
            raise MigrationError("unsafe_vault")
        # Even missing path components can alias a store on case-insensitive volumes.
        locations = tuple(Path(folded(p.as_posix())) for p in roots)
        for i, path in enumerate(locations):
            for other in locations[i + 1 :]:
                if path.is_relative_to(other) or other.is_relative_to(path):
                    raise MigrationError("overlapping_store")

    def preview(self) -> Preview:
        self._layout()
        plan = preview(self.source, self.recipe)
        missing = Gap(".beads/issues.jsonl", "missing_export")
        if missing.path not in plan.inventory and missing not in plan.blockers:
            plan = replace(plan, blockers=(*plan.blockers, missing))
        store = self._identity(self.source) if not plan.blockers else ""
        return replace(plan, digest=fingerprint((plan.digest, tree(self.private), store)))

    def _check(self, plan: Preview, approved: str) -> None:
        _require(self.operator.frozen(), "writers_not_fenced")
        _require(not plan.blockers, "preview_blocked")
        _require(plan.digest == approved, "source_changed")
        _require(self.operator.approve(plan), "approval_required")
        check_hold = self.operator.check_hold
        for hold in self.recipe.holds:
            _require(check_hold is not None and check_hold(hold), "hold_unverified")
        for rule in plan.rules:
            _require(
                self.operator.check_rule(rule), f"missing_rule_evidence:{rule.path}:{rule.group}"
            )
        _require(
            ".git/HEAD" in plan.inventory and ".git/index" in plan.inventory,
            "git_history_required",
        )
        _require(
            not any(p.startswith((".git/worktrees/", ".git/modules/")) for p in plan.inventory),
            "external_worktree",
        )
        _require(".git/objects/info/alternates" not in plan.inventory, "external_git_objects")
        _require(
            (self.private / "release.txt").is_file()
            and (self.private / "release.txt").stat().st_size > 0,
            "missing_environment",
        )
        self._tracker(self.source)

    def _identity(self, repo: Path) -> str:
        project_id = self.recipe.tracker_project_id
        verify_native(repo, project_id)
        if not project_id:
            return ""
        try:
            return embedded_identity(repo, tracker_id=project_id)
        except TrackerError as exc:
            raise MigrationError("tracker_identity") from exc

    def _tracker(self, repo: Path, *, expected: str | None = None) -> None:
        export = repo / ".beads/issues.jsonl"
        _require(export.is_file() and not export.is_symlink(), "missing_export")
        identity = self._identity(repo)
        if identity and repo == self.source:
            _require(
                all(item.tracker_id == identity for item in self.recipe.items), "tracker_identity"
            )
        saved = _rows(export.read_bytes())
        observed = fingerprint(saved)
        _require(observed == fingerprint(_rows(self.operator.live(repo))), "tracker_mismatch")
        _require(identity == self._identity(repo), "tracker_identity")
        if expected is not None:
            _require(observed == expected, "rebinding_mismatch")
        bound = bind(saved, self.recipe, converted=repo == self.vault / "candidate")
        if saved != bound:
            _require(self.operator.rebind is not None, "rebinding_required")
            if repo == self.vault / "candidate":
                raise MigrationError("rebinding_unconfirmed")

    def _rebind(self, state: dict[str, Any]) -> None:
        out = self.vault / "candidate"
        _require(state["tracker"] == self._identity(out), "tracker_identity")
        previous = _rows((self.vault / "backup/repository/.beads/issues.jsonl").read_bytes())
        expected = bind(previous, self.recipe)
        digest = fingerprint(expected)
        staged = tree(out)
        untouched = fingerprint(staged) == state["candidate"]
        if previous == expected or state.get("rebound"):
            _require(untouched, "candidate_changed")
            self._tracker(out, expected=digest)
            return
        _require(self.operator.frozen(), "writers_not_fenced")
        intent = _rebind_intent(staged, digest)
        if "rebinding" in state:
            _require(intent == state["rebinding"], "unrelated_change")
        else:
            _require(untouched, "candidate_changed")
        if untouched:
            # A stale export alone cannot prove the previous call had no effect.
            _require(
                fingerprint(_rows(self.operator.live(out))) == fingerprint(previous),
                "tracker_mismatch",
            )
            adapter = self.operator.rebind
            if not adapter:
                raise MigrationError("rebinding_required")
            _require(staged == tree(out), "candidate_changed")
            state["rebinding"] = intent
            self._store(state, "staged")
            _require(self.operator.frozen(), "writers_not_fenced")
            adapter(out, expected)
        # A lost acknowledgement permits read-back only, never another write.
        now = tree(out)
        _require(_rebind_intent(now, digest) == intent, "unrelated_change")
        self._tracker(out, expected=digest)
        _require(now == tree(out), "candidate_changed")
        del state["rebinding"]
        state["candidate"] = fingerprint(now)
        state["rebound"] = True
        self._store(state, "staged")

    def _read(self) -> dict[str, Any]:
        path = self.vault / "state.json"
        if path.is_symlink():
            raise MigrationError("unsafe_state")
        if not path.exists():
            return {}
        state = json.loads(path.read_bytes(), object_pairs_hook=unique_fields)
        _require(
            state.get("project") == self.recipe.project and state.get("version") == 1,
            "wrong_authority",
        )
        return dict(state)

    def active(self) -> Installation | None:
        self._layout(recovery=True)
        if not self.source.is_dir() or not self.private.is_dir() or not self.vault.exists():
            return None
        state = self._read()
        if state.get("phase") != "active":
            return None
        return self._installation(state)

    def _installation(self, state: dict[str, Any]) -> Installation:
        candidate = self.vault / "candidate"
        _require(state.get("tracker") == self._identity(candidate), "tracker_identity")
        return Installation(candidate, state["epoch"], "active")

    def _store(self, state: dict[str, Any], phase: str) -> None:
        state["phase"] = phase
        record(self.vault / "state.json", state)

    def _copy(self, folder: Path, inventory: dict[str, str], private: dict[str, str]) -> None:
        backup = self.vault / "backup"
        folder.mkdir(exist_ok=True, mode=0o700)
        root(folder)
        copy_verified(backup / "repository", folder / "repository", inventory)
        copy_verified(backup / "private", folder / "private", private)
        _require(
            self.operator.restore_check(folder / "repository", folder / "private"),
            "restore_unverified",
        )
        self._tracker(folder / "repository")
        _require(
            tree(folder / "repository") == inventory and tree(folder / "private") == private,
            "restore_changed",
        )

    def _backup(self, plan: Preview, state: dict[str, Any]) -> None:
        backup = self.vault / "backup"
        backup.mkdir(mode=0o700, exist_ok=True)
        root(backup)
        private = tree(self.private)
        copy_verified(self.source, backup / "repository", plan.inventory)
        copy_verified(self.private, backup / "private", private)
        self._copy(self.vault / "rehearsal", plan.inventory, private)
        manifest = {"repository": plan.inventory, "private": private}
        record(self.vault / "recovery.json", manifest)
        state["backup"] = fingerprint(manifest)
        self._store(state, "verified")

    def _verify_backup(self, state: dict[str, Any]) -> dict[str, Any]:
        path = self.vault / "recovery.json"
        _require(not path.is_symlink() and path.is_file(), "unsafe_recovery_manifest")
        manifest = json.loads(path.read_bytes(), object_pairs_hook=unique_fields)
        _require(fingerprint(manifest) == state["backup"], "recovery_changed")
        for name in ("repository", "private"):
            _require(tree(self.vault / "backup" / name) == manifest[name], "backup_changed")
        return dict(manifest)

    def _stage(self, plan: Preview, state: dict[str, Any]) -> None:
        output = self.vault / "candidate"
        copy_verified(self.vault / "backup/repository", output, plan.inventory)
        removed: set[Path] = set()
        for path, destination in plan.destinations.items():
            src = output / path
            if path != destination and src.is_file():
                src.unlink()
                removed.update(src.relative_to(output).parents)
        for folder in sorted(removed, key=lambda x: len(x.parts), reverse=True):
            target = output / folder
            if folder.parts and target.is_dir() and not any(target.iterdir()):
                target.rmdir()
        # A moved file has already been unlinked from the staged copy. Use its
        # frozen mode, never special privilege bits, for a new destination.
        moved_modes = {
            dest: int(plan.inventory[src].split(":")[1], 8) & 0o777
            for src, dest in plan.destinations.items()
            if dest and src != dest and plan.inventory[src].startswith("f:")
        }
        for name, data in plan.images.items():
            dest = output / name
            mode = dest.stat().st_mode & 0o777 if dest.exists() else moved_modes.get(name, 0o600)
            atomic(dest, data, mode)
            _require(
                dest.read_bytes() == data and stat.S_IMODE(dest.stat().st_mode) == mode,
                "output_mismatch",
            )
        (output / self.recipe.home / "Issues").mkdir(exist_ok=True)
        result = tree(output)
        collection = f"{self.recipe.home}/Issues/"
        _require(
            {name for name in result if name.startswith(collection)}
            == {f"{collection}{number:04d}.md" for number in plan.book.entries},
            "unexpected_issue",
        )
        for name, stamp in plan.inventory.items():
            if (
                stamp.startswith("f:")
                and name not in plan.destinations
                and name not in plan.images
            ):
                _require(result.get(name) == stamp, "unrelated_change")
        # Read the actual staged files with the same scope and route checks as
        # the worker. A competing root or an invalid Axes table must fail here.
        for item in self.recipe.items:
            refs = sorted({r for spec in item.approval.assignments for r in spec.refs})
            try:
                docs, declared = specifications(
                    output, f"{self.recipe.home}/docs/features", item.created.key, refs
                )
                files = WorkingFiles(output, f"{self.recipe.home}/docs/features", item.created.key)
                files.bindings(relocated(item, self.recipe), include_active=True)
            except (BindingError, TrackerError, UnicodeError) as exc:
                raise MigrationError("approval_changed") from exc
            _require(
                declared
                and {d["kind"]: d["digest"] for d in docs} == dict(item.approval.documents),
                "approval_changed",
            )
        state["candidate"] = fingerprint(result)
        state["tracker"] = self._identity(output)
        self._store(state, "staged")

    def _bind(self, plan: Preview, state: dict[str, Any]) -> None:
        out = self.vault / "candidate"
        _require(state["tracker"] == self._identity(out), "tracker_identity")
        policy = read_policy(out)
        _require(policy.project == self.recipe.project, "project_mismatch")
        epoch = state["epoch"]
        path = self.vault / "authority"
        book = replace(plan.book, policy=policy.digest)
        payloads = {"@project-records": book.pack()}
        for original in self.recipe.items:
            old = revalidate(original)
            claims = {
                key: replace(c, lease=fingerprint((epoch, key, c.owner)) if c.owner else "")
                for key, c in old.claims.items()
            }
            item = replace(
                relocated(old, self.recipe),
                tracker_id=state["tracker"] or old.tracker_id,
                claims=claims,
                policy=policy.digest,
            )
            payloads[item.created.key] = item.pack("{}")
        if not path.exists():
            # Only expose an initialized authority at the resumable path. An
            # interrupted private build never becomes an existing journal.
            with tempfile.TemporaryDirectory(dir=self.vault, prefix=".initialise-") as work:
                pending = Path(work) / "authority"
                Journal.initialise(
                    pending, self.recipe.project, epoch, conversion=(plan.digest, payloads)
                )
                pending.rename(path)
        journal = Journal(path, self.recipe.project, epoch)
        journal.stage_conversion(plan.digest, payloads)
        state["journal"] = fingerprint(tree(path))
        self._store(state, "bound")

    def _verify_candidate(self, state: dict[str, Any]) -> None:
        out = self.vault / "candidate"
        _require(state["tracker"] == self._identity(out), "tracker_identity")
        _require(fingerprint(tree(out)) == state["candidate"], "candidate_changed")
        _require(
            fingerprint(tree(self.vault / "authority")) == state["journal"], "journal_changed"
        )

    def _controls(self, state: dict[str, Any]) -> None:
        self._verify_candidate(state)
        out = self.vault / "candidate"
        self._tracker(out)
        controls = self.operator.verify(out, state["epoch"])
        if not controls:
            raise MigrationError("controls_unavailable")
        b = controls.binding
        _require(
            b.root == out
            and b.epoch == state["epoch"]
            and b.project == self.recipe.project
            and b.policy == read_policy(out).digest
            and assess(controls).eligible
            and controls.current() == b,
            "controls_unverified",
        )

    def apply(
        self, approved: str, *, checkpoint: Callable[[str], None] = lambda _: None
    ) -> Installation:
        self._layout()
        if self.vault.exists():
            original = self._read()
            if original.get("phase") == "active":
                _require(original["approved"] == approved, "different_conversion")
                return self._installation(original)
        plan = self.preview()
        self._check(plan, approved)
        with locked(self.vault):
            state = self._read()
            if not state:
                state = {
                    "version": 1,
                    "project": plan.project,
                    "approved": approved,
                    "epoch": secrets.token_hex(32),
                    "holds": [asdict(hold) for hold in self.recipe.holds],
                }
                self._store(state, "frozen")
            _require(state["approved"] == approved, "different_conversion")
            _require(state["holds"] == [asdict(h) for h in self.recipe.holds], "hold_unverified")
            _require(
                state["phase"] in {"frozen", "verified", "staged", "bound", "published"},
                "conversion_closed",
            )
            if state["phase"] == "frozen":
                self._backup(plan, state)
            self._verify_backup(state)
            if state["phase"] == "verified":
                self._stage(plan, state)
                checkpoint("staged")
            if state["phase"] == "staged":
                self._rebind(state)
                self._bind(plan, state)
                checkpoint("bound")
            if state["phase"] == "bound":
                self._check(self.preview(), approved)
                self._controls(state)
                self._store(state, "published")
                checkpoint("published")
            self._controls(state)
            self._check(self.preview(), approved)
            self._verify_backup(state)
            _require(self.operator.frozen(), "writers_not_fenced")
            self._verify_candidate(state)
            self._store(state, "active")
            return self._installation(state)

    def restore(self) -> Path:
        """Recover exclusively from the recorded backup. Never create the original roots."""
        self._layout(recovery=True)
        _require(self.operator.frozen(), "writers_not_fenced")
        _require(self.vault.is_dir(), "backup_missing")
        with locked(self.vault):
            state = self._read()
            _require("backup" in state, "backup_missing")
            self._store(state, "restoring")
            manifest = self._verify_backup(state)
            target = self.vault / "restored"
            self._copy(target, manifest["repository"], manifest["private"])
            _require(self.operator.frozen(), "writers_not_fenced")
            self._store(state, "restored")
            return target / "repository"
