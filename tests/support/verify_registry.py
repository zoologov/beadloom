"""Read back both fixed Beadloom artifacts from one index before installing them."""

# beadloom:feature=ci-gate
from __future__ import annotations

import hashlib
import http.client
import json
import re
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import urlsplit

if TYPE_CHECKING:
    from collections.abc import Callable

_HOSTS = {
    "testpypi": ("test.pypi.org", "test-files.pythonhosted.org"),
    "pypi": ("pypi.org", "files.pythonhosted.org"),
}
_MAX_BYTES = 64 * 1024 * 1024


def _get(host: str, path: str) -> bytes:
    conn = http.client.HTTPSConnection(host, timeout=30)
    try:
        conn.request("GET", path, headers={"User-Agent": "beadloom-release-check"})
        response = conn.getresponse()
        if response.status == 404:
            raise FileNotFoundError("Published files are not visible yet")
        if response.status != 200:
            raise ValueError(f"Unexpected registry response {response.status}")
        body = response.read(_MAX_BYTES + 1)
        if len(body) > _MAX_BYTES:
            raise ValueError("Oversized response")
        return body
    finally:
        conn.close()


def download(
    registry: str,
    version: str,
    wheel: str,
    source: str,
    out: Path,
    *,
    get: Callable[[str, str], bytes] = _get,
) -> None:
    """Compare actual bytes with independently accepted values. Never follow a redirect."""
    if registry not in _HOSTS or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", version):
        raise ValueError("Expected a release and a known package index")
    if not all(re.fullmatch("[0-9a-f]{64}", digest) for digest in (wheel, source)):
        raise ValueError("Missing or invalid accepted hashes")
    index, files = _HOSTS[registry]
    report = json.loads(get(index, f"/pypi/beadloom/{version}/json"))
    if report["info"]["name"] != "beadloom" or report["info"]["version"] != version:
        raise ValueError("Wrong published release")
    expected = {
        f"beadloom-{version}-py3-none-any.whl": wheel,
        f"beadloom-{version}.tar.gz": source,
    }
    urls = report["urls"]
    names = {row["filename"] for row in urls}
    if not isinstance(urls, list) or len(urls) != len(names) or not names <= expected.keys():
        raise ValueError("Unexpected registry inventory")
    paths = {}
    for row in urls:
        name = row["filename"]
        url = urlsplit(row["url"])
        if (
            url.scheme != "https"
            or url.netloc != files
            or not url.path.startswith("/packages/")
            or not url.path.endswith("/" + name)
            or url.query
            or url.fragment
            or row["yanked"] is not False
            or row["digests"]["sha256"] != expected[name]
        ):
            raise ValueError("Unexpected registry metadata")
        paths[name] = url.path
    # Propagation may expose one archive first. Validate anything visible
    # before allowing a bounded read retry. Never repeat the upload.
    if paths.keys() != expected.keys():
        raise FileNotFoundError("Both approved archives are not visible yet")
    payloads = {}
    for name, path in paths.items():
        payload = get(files, path)
        if hashlib.sha256(payload).hexdigest() != expected[name]:
            raise ValueError("Downloaded bytes differ from the accepted package")
        payloads[name] = payload
    out.mkdir(mode=0o700, exist_ok=False)
    for name, payload in payloads.items():
        (out / name).write_bytes(payload)


if __name__ == "__main__":
    index_name, release, whl, sdist, directory = sys.argv[1:]
    for attempt in range(6):
        try:
            download(index_name, release, whl, sdist, Path(directory))
            break
        except FileNotFoundError:
            if attempt == 5:
                raise
            time.sleep(10)
