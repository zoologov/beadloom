"""Measured capabilities of a running one-job execution boundary."""
# beadloom:domain=infrastructure
# beadloom:component=work-host

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


@dataclass(frozen=True)
class Boundary:
    identity: str
    workspace: Path
    writable: bool
    denied: frozenset[str]
    exposed_credentials: frozenset[str]
    revocable: bool
