"""Join the declared feedback ledger, its archive and numbered observations."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from beadloom.application.work.project_model import OPEN, Historical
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


_CLOSED_INDEX = "closed numbers that must stay written"
_DATE = r"\d{4}-\d{2}-\d{2}"


@dataclass(frozen=True)
class _Record:
    title: str
    severity: str
    status: str
    body: str
    heading: str = ""


def _disposition(heading: str, default: str) -> str:
    if not heading:
        return default
    if heading == "improvements":
        return "open"
    if heading == "retired numbers":
        return "retired"
    if heading == _CLOSED_INDEX:
        return "closed"
    match = re.fullmatch(
        r"(open|unclosed|reopened|closed|excluded|deferred|retired)(?: issues)?", heading
    )
    if match:
        return "open" if match[1] == "unclosed" else match[1]
    # Older closed archives also group entries by the release that resolved them.
    if default == "closed" and re.fullmatch(
        rf"closed by [\w-]+(?: \(pr #\d+, {_DATE}\))?"
        rf"|moved from improvements on {_DATE}(?: — .+)?"
        rf"|[\w-]+-\d+ (?:s\d+|release preparation) · {_DATE}",
        heading,
    ):
        return "closed"
    raise MigrationError("unknown_issue_disposition")


def _same_description(log: _Record, archive: _Record) -> bool:
    """Distinguish two full reports from a one-line index and its evidence."""
    details = log.body.partition("\n")[2].strip()
    evidence = archive.body.partition("\n")[2].strip()
    if log.title == archive.title:
        return not details or not evidence or details == evidence
    if log.heading != _CLOSED_INDEX or details or not evidence:
        return False
    pointer = re.fullmatch(r"~~(.+)~~ \*\*CLOSED\*\*(.*)", log.title)
    if not pointer:
        return False
    summary = pointer[1].casefold()
    full = archive.title.removeprefix("~~").partition("~~")[0].casefold()
    if full == summary or full.startswith(summary + ": "):
        return True
    # A rewritten synopsis needs a matching date, label and a shared
    # task or pull request in the resolution, beyond the issue number.
    stamp = re.match(rf"\[{_DATE}\] \[\w+\] ", summary)
    if not stamp or not full.startswith(stamp[0]):
        return False
    references = re.fullmatch(r"\s*\(([^()]*)\)\s*\.?\s*", pointer[2])
    if not references:
        return False
    # Compare complete reference fields, not free-text mentions in a note.
    listed = {
        token for field in references[1].split(",") if (token := _reference(field.strip(), "list"))
    }
    if not listed:
        return False
    # A recognised "Closed by" heading can identify a PR, not a task.
    pr = re.fullmatch(rf"closed by [\w-]+ \((pr #\d+), {_DATE}\)", archive.heading)
    if pr and pr[1] in listed:
        return True
    visible = _structure(evidence.splitlines(keepends=True))
    for pos, line in enumerate(visible):
        label = re.match(r"^\s*(?:\*\*Bead:\*\*|Evidence for)\s+", line)
        if label and _reference(line[label.end() :].strip(), "field") in listed:
            return True
        resolution = re.match(rf"^\s*\*\*Resolution(?:, {_DATE})?[.:]\*\*\s*", line)
        if not resolution:
            continue
        paragraph = [line[resolution.end() :].strip()]
        for extra in visible[pos + 1 :]:
            if not extra.strip() or extra.lstrip().startswith(("**", "#")):
                break
            paragraph.append(extra.strip())
        if _reference(" ".join(paragraph), "resolution") in listed:
            return True
    return False


def _reference(text: str, kind: str) -> str:
    """Match an explicitly attributed ID. Preserve task case and normalise PR only."""
    pattern = r"(?<![\w.-])(?:[a-z][a-z0-9_]*-[a-z0-9]+(?:\.\d+)*|(?i:pr) #\d+)(?![\w-]|\.\w)"
    match = re.search(pattern, text)
    if not match or not re.search(r"\d", match[0]):
        return ""
    start, end = match.span()
    if start and text[start - 1] == "`":
        if text[end : end + 1] != "`":
            return ""
        start, end = start - 1, end + 1
    prefix, suffix = text[:start], text[end:]
    if kind == "list":
        recognised = not prefix and not suffix
    elif kind == "field":
        recognised = not prefix and (suffix in {"", "."} or suffix.startswith((", ", " (")))
    else:
        # In a resolution, require an attribution phrase or an affirmative
        # action by the named task. Never accept a bare mention in prose.
        attribution = re.fullmatch(
            r"(?:Fixed|Resolved|Verified)(?: locally)?(?: on copies)? (?:by|in|under) ",
            prefix,
        )
        subject = not prefix or prefix == "On copies, " or prefix.endswith(". ")
        action = re.match(r" (?:added|fixed|resolved|verified|implemented|marked)\b", suffix)
        recognised = (
            attribution is not None and (suffix in {"", "."} or suffix.startswith(". "))
        ) or (subject and action is not None)
    if not recognised:
        return ""
    return match[0].casefold() if " #" in match[0] else match[0]


def _bodies(text: str, default: str) -> dict[int, _Record]:
    # Reuse the shipped fence-aware reader for both historical list styles.
    lines = text.splitlines(keepends=True)
    visible = _structure(lines)
    parsed = "".join(
        re.sub(r"^- (\d{1,6}\. )", r"\1", line) if default == "closed" else line
        for line in visible
    )
    numbers = read_log_numbers(parsed)
    result: dict[int, _Record] = {}
    for i, entry in enumerate(numbers.entries):
        start = entry.line - 1
        end = numbers.entries[i + 1].line - 1 if i + 1 < len(numbers.entries) else len(lines)
        heading = next(
            (x[3:].strip().casefold() for x in reversed(visible[:start]) if x.startswith("## ")),
            "",
        )
        status = _disposition(heading, default)
        markers = {s for s in ("closed", "retired") if f"**{s.upper()}**" in entry.title}
        if markers:
            if len(markers) > 1 or (heading and status not in markers):
                raise MigrationError("conflicting_issue_disposition")
            status = markers.pop()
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
                or {prior.status, status} != {"closed", "excluded"}
                or prior.title.strip("~")[:64] != title.strip("~")[:64]
            ):
                raise MigrationError("duplicate_number")
            body = prior.body + "\n" + body
            status = "excluded"
        result[entry.number] = _Record(
            title,
            severity[1].lower() if severity else "unspecified",
            status,
            body,
            heading,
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
            closed[n] = _Record(f"Archived decision #{n}", "unspecified", "retired", body)
    missing = reserved - (opened.keys() | closed.keys())
    if missing:
        raise MigrationError("missing_issue_history:" + ",".join(map(str, sorted(missing))))
    records = []
    for number in sorted(opened.keys() | closed.keys()):
        record = opened.get(number) or closed[number]
        body = record.body
        if number in closed and number in opened:
            # The section heading determines status but is outside the saved body.
            archived = closed[number]
            if record.status in OPEN or record.status != archived.status:
                raise MigrationError("conflicting_issue_disposition")
            if not _same_description(record, archived):
                raise MigrationError("conflicting_issue_description")
            if archived.body != body:
                body += "\n" + archived.body
        if number in claims:
            body += "\n" + claims[number]
        records.append(Historical(number, record.title, record.severity, record.status, body))
    return records, destinations
