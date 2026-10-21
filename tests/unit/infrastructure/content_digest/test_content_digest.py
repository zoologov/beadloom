"""The digest of a file's content is the sha256 of its bytes as stored (BDL-UX #370).

``beadloom-tvap``. The index and the freshness check hashed one file two ways: the index the
bytes, the check the text ``read_text()`` returns after newline translation, so an unchanged
CRLF file never compared equal to its own baseline. The owner's ruling of 2026-10-21 names
one content for both, the bytes, and one function both reach. These tests pin that function:
it reads nothing into the bytes, so a line-ending conversion is a different digest and bytes
that are not UTF-8 have one.
"""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

import pytest

from beadloom.infrastructure.content_digest import content_digest, file_digest

if TYPE_CHECKING:
    from pathlib import Path

_LF = b"def f():\n    return 1\n"
_CRLF = b"def f():\r\n    return 1\r\n"


def test_the_digest_is_the_sha256_of_the_bytes() -> None:
    assert content_digest(_CRLF) == hashlib.sha256(_CRLF).hexdigest()


def test_a_line_ending_conversion_is_a_different_digest() -> None:
    assert content_digest(_CRLF) != content_digest(_LF)


@pytest.mark.parametrize(
    "data", [_LF, _CRLF, b"caf\xe9\r\n", b""], ids=["lf", "crlf", "latin-1", "empty"]
)
def test_a_files_digest_is_the_digest_of_its_bytes(tmp_path: Path, data: bytes) -> None:
    path = tmp_path / "module.py"
    path.write_bytes(data)
    assert file_digest(path) == content_digest(data)


def test_a_file_that_is_not_there_is_an_error_not_a_digest(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        file_digest(tmp_path / "absent.py")
