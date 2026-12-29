"""Load a detached certificate only under the verifier's independent, current commitments."""
# beadloom:component=work-flow

from __future__ import annotations

import json
import os
import re
import stat
from dataclasses import asdict
from typing import TYPE_CHECKING, Any

from beadloom.application.work.acceptance import (
    Certificate,
    GateSource,
    MissingEvidenceError,
    Requirements,
    Target,
)
from beadloom.application.work.authority import AssignmentSpec
from beadloom.application.work.item import unpack_decision
from beadloom.application.work.plan_model import canonical
from beadloom.application.work.projection import digest
from beadloom.application.work.role_model import Subject, Witness
from beadloom.application.work.tracker import TrackerError

if TYPE_CHECKING:
    from pathlib import Path


def _unique(values: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(values)
    if len(result) != len(values):
        raise ValueError("duplicate_field")
    return result


def _read(directory: Path, name: str) -> dict[str, Any]:
    path = directory / name
    owner = os.geteuid()
    folder = directory.lstat()
    if (
        directory.resolve(strict=True) != directory
        or not stat.S_ISDIR(folder.st_mode)
        or folder.st_uid != owner
        or folder.st_mode & 0o077
    ):
        raise MissingEvidenceError("unsafe_evidence_directory")
    limit = 8 * 1024 * 1024
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != owner
            or info.st_nlink != 1
            or info.st_mode & 0o077
            or info.st_size > limit
        ):
            raise MissingEvidenceError("unsafe_evidence_file")
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise MissingEvidenceError("oversized_evidence")
    result = json.loads(data, object_pairs_hook=_unique)
    if not isinstance(result, dict):
        raise MissingEvidenceError("invalid_evidence")
    return result


def _common(raw: dict[str, Any]) -> dict[str, Any]:
    return {**raw, "paths": tuple(raw["paths"]), "required": Requirements(**raw["required"])}


def _certificate(raw: dict[str, Any]) -> Certificate:
    before = canonical(raw)
    values = _common(raw)
    for name in ("allowed", "authors"):
        values[name] = tuple(raw[name])
    for name in ("reviews", "finished"):
        values[name] = tuple(unpack_decision(event) for event in raw[name])
    values["assignments"] = tuple(
        AssignmentSpec(
            **{**row, "refs": tuple(row["refs"]), "dependencies": tuple(row["dependencies"])}
        )
        for row in raw["assignments"]
    )
    values["obligations"] = tuple(
        Witness(**{**w, "subject": Subject(**w["subject"]), "findings": tuple(w["findings"])})
        for w in raw["obligations"]
    )
    values["tests"] = tuple(tuple(pair) for pair in raw["tests"])
    certificate = Certificate(**values)
    if canonical(asdict(certificate)) != before:
        raise MissingEvidenceError("invalid_certificate")
    return certificate


def external_gate(root: Path, directory: Path) -> GateSource:
    """Open one operator-owned generation. Only the trusted supervisor may choose these paths.

    The authority publishes current.json atomically after independently verifying each
    witness, assignment, resolution and test. Removal or replacement revokes this view.
    Local permissions are an additional check. The worker must run under a different
    security principal with no access to this directory or its ancestors.
    """
    try:
        if (
            os.name != "posix"
            or root.resolve(strict=True) != root
            or directory.is_relative_to(root)
            or root.is_relative_to(directory)
        ):
            raise MissingEvidenceError("unsafe_evidence_directory")
        approved = _read(directory, "current.json")
        item = approved["target"]
        target = Target(**_common(item))
        proofs = approved["witnesses"]
        if (
            set(approved) != {"target", "witnesses"}
            or canonical(asdict(target)) != canonical(item)
            or type(target.sequence) is not int
            or target.sequence < 1
            or not isinstance(proofs, list)
            or not proofs
            or not all(
                isinstance(p, str) and re.fullmatch(r"sha256:[0-9a-f]{64}", p) for p in proofs
            )
            or len(set(proofs)) != len(proofs)
        ):
            raise MissingEvidenceError("invalid_commitments")
        known = frozenset(proofs)
        pinned = canonical(approved)
    except (OSError, KeyError, ValueError, TypeError, RecursionError) as exc:
        raise MissingEvidenceError("commitments_unavailable") from exc

    def current(checkout: Path) -> Target:
        try:
            if checkout != root or canonical(_read(directory, "current.json")) != pinned:
                raise MissingEvidenceError("publication_revoked")
            return target
        except (OSError, ValueError, TypeError, RecursionError) as exc:
            raise MissingEvidenceError("publication_revoked") from exc

    def load(expected: Target) -> Certificate:
        try:
            if expected != current(root):
                raise MissingEvidenceError("target_changed")
            raw = _read(directory, "certificate.json")
            if digest(canonical(raw).encode()) != expected.fingerprint:
                raise MissingEvidenceError("publication_changed")
            return _certificate(raw)
        except (
            OSError,
            KeyError,
            ValueError,
            TypeError,
            AttributeError,
            RecursionError,
            TrackerError,
        ) as exc:
            raise MissingEvidenceError("certificate_unavailable") from exc

    def verified(proof: Witness) -> bool:
        return digest(canonical(asdict(proof)).encode()) in known

    return GateSource(current, load, verified)
