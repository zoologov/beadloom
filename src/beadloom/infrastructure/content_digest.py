# beadloom:domain=infrastructure
# beadloom:component=content-digest
"""The digest of a file's content: the sha256 of its bytes as stored.

One definition, reached by every reader that hashes a file for freshness: the reindex, which
records the hashes a pair's baselines are taken from (``file_index``, ``code_symbols``,
``docs``), and ``sync-check``, which hashes the files again and compares (BDL-UX #370). They
used to hash one file two ways -- the index the bytes, the check the text ``read_text()``
returns after newline translation -- so an unchanged CRLF file never equalled its own
baseline, and a checkout with ``core.autocrlf`` read every code file stale on every run.

The content is the bytes, by the owner's ruling of 2026-10-21, rather than a newline-normalised
text: nothing is decoded, so no codec, error handler or newline rule can make two readers
disagree, and a line-ending conversion is a change of content, as it is for git. A checkout
that switches ``core.autocrlf`` therefore re-attests its pairs once.

It sits in infrastructure because readers in three layers call it -- ``application``,
``doc_sync`` and ``context_oracle`` -- and the answer belongs to none of them.
"""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def content_digest(data: bytes) -> str:
    """The digest of *data*, a file's content: its sha256, in hexadecimal."""
    return hashlib.sha256(data).hexdigest()


def file_digest(path: Path) -> str:
    """The digest of the file at *path*, read as bytes; ``OSError`` when it cannot be read."""
    return content_digest(path.read_bytes())
