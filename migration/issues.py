"""Join the declared feedback ledger, its archive and numbered observations."""

from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from beadloom.application.work.project_model import Historical
from beadloom.doc_sync.issue_numbers import read_log_numbers

from .storage import MigrationError, relative, sha

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def _structure(lines: list[str]) -> list[str]:
    """Mask fenced examples without changing the line numbers of the original text."""
    visible = []
    fence = ""
    for line in lines:
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
        elif match := re.match(r"^\s*(~{3,}|`{3,})", line):
            fence = match[1]
        else:
            visible.append(line)
            continue
        visible.append("\n")
    return visible


def _bodies(text: str, default: str) -> dict[int, tuple[str, str, str, str]]:
    # Reuse the shipped fence-aware reader for both historical list styles.
    lines = text.splitlines(keepends=True)
    visible = _structure(lines)
    parsed = "".join(
        re.sub(r"^- (\d{1,6}\. )", r"\1", line) if default == "closed" else line
        for line in visible
    )
    numbers = read_log_numbers(parsed)
    result: dict[int, tuple[str, str, str, str]] = {}
    for i, entry in enumerate(numbers.entries):
        start = entry.line - 1
        end = numbers.entries[i + 1].line - 1 if i + 1 < len(numbers.entries) else len(lines)
        heading = next((x.lower() for x in reversed(visible[:start]) if x.startswith("## ")), "")
        status = (
            "excluded" if "excluded" in heading else "closed" if "closed" in heading else default
        )
        if "**CLOSED**" in entry.title:
            status = "closed"
        if "**RETIRED**" in entry.title:
            status = "retired"
        severity = re.search(r"\[(critical|high|medium|low|info)\]", entry.title, re.I)
        for n in range(start + 1, end):
            if visible[n].startswith(("## ", "### ", "#### ")):
                end = n
                break
        title = entry.title.strip()
        if not title or entry.number <= 0:
            raise MigrationError("missing_issue_body")
        body = "".join(lines[start:end])
        if entry.number in result:
            prior = result[entry.number]
            if (
                default != "closed"
                or {prior[2], status} != {"closed", "excluded"}
                or prior[0].strip("~")[:64] != title.strip("~")[:64]
            ):
                raise MigrationError("duplicate_number")
            body = prior[3] + "\n" + body
            status = "excluded"
        result[entry.number] = (
            title,
            severity[1].lower() if severity else "unspecified",
            status,
            body,
        )
    return result


def import_history(
    source: Path,
    files: Mapping[str, str],
    home: str,
    config: dict[str, object],
    supplements: tuple[tuple[int, int, int, str], ...] = (),
) -> tuple[list[Historical], dict[str, str]]:
    declaration = config.get("issue_log")
    if declaration is None:
        if any(name.startswith(home + "/") and "issues" in name.lower() for name in files):
            raise MigrationError("undeclared_issue_log")
        return [], {}
    if not isinstance(declaration, dict) or not all(
        isinstance(declaration.get(k), str) for k in ("path", "ledger")
    ):
        raise MigrationError("invalid_issue_log")
    path = relative(declaration["path"])
    ledger = relative(declaration["ledger"])
    if not path.startswith(home + "/") or not ledger.startswith(home + "/") or path not in files:
        raise MigrationError("missing_issue_log")
    for candidate in ("UX-Issues.md", "Issues.md", "BDL-UX-Issues.md"):
        other = f"{home}/{candidate}"
        if other != path and other in files:
            raise MigrationError("competing_issue_log")
    if files.get(ledger, "").split(":")[0] != "d":
        raise MigrationError("missing_issue_ledger")
    archive = f"{home}/archive/{PurePosixPath(path).stem}-closed.md"
    raw = (source / path).read_text(encoding="utf-8")
    opened = _bodies(raw, "open")
    closed = {}
    destinations = {path: "archive/Issues-source.md", ledger: ""}
    if archive in files:
        closed = _bodies((source / archive).read_text(encoding="utf-8"), "closed")
        destinations[archive] = "archive/Issues-history.md"
    claims = {}
    for name in files:
        if not name.startswith(ledger + "/"):
            continue
        match = re.fullmatch(r"(\d{1,6})\.md", name[len(ledger) + 1 :])
        if not match:
            raise MigrationError("unowned_reservation")
        number = int(match[1])
        if number in claims or number < 1:
            raise MigrationError("duplicate_reservation")
        if number not in opened and number not in closed:
            raise MigrationError("missing_issue_body")
        text = (source / name).read_text(encoding="utf-8")
        header = re.search(r"^#\s+(\d+)\b", text, re.M)
        if not text.strip() or (header and int(header[1]) != number):
            raise MigrationError("reservation_conflict")
        claims[number] = text
        destinations[name] = f"Issues/{number:04d}.md"
    retired = "".join(_structure(raw.splitlines(keepends=True))).partition("## Retired numbers")[2]
    reserved = {int(v) for v in re.findall(r"(?<!\w)#(\d+)\b", retired)}
    # Dated summaries may describe retired numbers without defining a
    # numbered entry. Never infer an issue from a mention alone.
    if supplements:
        source_lines = (source / archive).read_bytes().splitlines(keepends=True)
        for n, first, last, expected in supplements:
            selected = b"".join(source_lines[first - 1 : last])
            body = selected.decode("utf-8")
            if (
                n not in reserved
                or n in opened
                or n in closed
                or not 1 <= first <= last <= len(source_lines)
                or sha(selected) != expected
                or not re.search(rf"#{n}\b", body)
            ):
                raise MigrationError("unverified_history")
            closed[n] = (f"Archived decision #{n}", "unspecified", "retired", body)
    missing = reserved - (opened.keys() | closed.keys())
    if missing:
        raise MigrationError("missing_issue_history:" + ",".join(map(str, sorted(missing))))
    records = []
    for number in sorted(opened.keys() | closed.keys()):
        title, severity, status, body = opened.get(number) or closed[number]
        if number in closed and number in opened:
            # The section heading determines status but is outside the saved body.
            if status == "open":
                raise MigrationError("conflicting_issue_disposition")
            if closed[number][3] != body:
                body += "\n" + closed[number][3]
        if number in claims:
            body += "\n" + claims[number]
        records.append(Historical(number, title, severity, status, body))
    return records, destinations
