"""Join the declared feedback ledger, its archive and numbered observations."""

from __future__ import annotations

import re
from bisect import bisect_right
from dataclasses import dataclass
from itertools import accumulate
from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from beadloom.application.site.markdown_positions import normalise
from beadloom.application.site.markdown_source import Autolink, read_markdown
from beadloom.application.work.project_model import OPEN, Historical
from beadloom.doc_sync.issue_numbers import read_log_numbers

from .storage import MigrationError, relative, sha

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping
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


def _heading(line: str) -> tuple[int, str] | None:
    match = re.match(r"^ {0,3}(#{1,6})(?:[ \t]+(.*)|$)", line)
    if not match:
        return None
    title = re.sub(r"[ \t]+#+[ \t]*$", "", (match[2] or "").rstrip("\r\n"))
    return len(match[1]), " ".join(title.casefold().split())


def _retired_numbers(text: str) -> set[int]:
    """Only a single dedicated section can reserve numbers without numbered entries."""
    seen = reading = False
    reserved: set[int] = set()
    for line in _structure(text.splitlines()):
        heading = _heading(line)
        if heading:
            level, title = heading
            if level <= 2:
                reading = False
            if re.match(r"retired numbers\b", title):
                if seen or level != 2 or title != "retired numbers":
                    raise MigrationError("ambiguous_retirement_index")
                reading = seen = True
        # Nested headings are part of the index and may carry a number themselves.
        if reading:
            reserved.update(int(v) for v in re.findall(r"(?<!\w)#(\d+)\b", line))
    return reserved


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


def _text(body: str) -> str:
    """Compare descriptions across platforms without changing the bytes used for pins."""
    return body.replace("\r\n", "\n").replace("\r", "\n")


def _same_description(
    log: _Record, archive: _Record, approved: tuple[str, str] | None = None
) -> bool:
    """Compare exact records. An operator can bind a short index to a full entry."""
    details = _text(log.body).partition("\n")[2].strip()
    evidence = _text(archive.body).partition("\n")[2].strip()
    if log.title == archive.title:
        return approved is None and (not details or not evidence or details == evidence)
    if log.heading != _CLOSED_INDEX or log.status != "closed" or details or not evidence:
        return False
    pointer = re.fullmatch(r"~~(.+)~~ \*\*CLOSED\*\*(.*)", log.title)
    if not pointer:
        return False
    summary = pointer[1]
    # Decorations on a legacy closed heading are outside its literal title.
    decorated = re.fullmatch(r"~~(.+?)~~ \*\*(?:CLOSED|WITHDRAWN) \(.*?\)\*\*.*", archive.title)
    if summary == (decorated[1] if decorated else archive.title):
        return approved is None
    # A shared ID, date or similar wording cannot authenticate another
    # description. Require an exact pair in the independently reviewed recipe.
    return approved == (sha(log.body.encode()), sha(archive.body.encode()))


def _issue_pairs(entries: tuple[tuple[int, str, str], ...]) -> dict[int, tuple[str, str]]:
    pairs: dict[int, tuple[str, str]] = {}
    for entry in entries:
        if not isinstance(entry, tuple) or len(entry) != 3:
            raise MigrationError("invalid_issue_pair")
        number, stub, full = entry
        if (
            type(number) is not int
            or number <= 0
            or number in pairs
            or not all(
                isinstance(v, str) and re.fullmatch("[0-9a-f]{64}", v) for v in (stub, full)
            )
        ):
            raise MigrationError("invalid_issue_pair")
        pairs[number] = (stub, full)
    return pairs


def _check_issue_references(lines: list[str], active: list[tuple[int, int]]) -> None:
    """A reference that depends on another part of the log cannot move by itself."""
    if not active or not any("]:" in line for line in lines):
        return
    # Match the parser's character offsets even for CRLF logs. Keep the
    # original bytes for the archive and all source evidence.
    text = normalise("".join(lines))
    offsets = list(accumulate((len(normalise(line)) for line in lines), initial=0))
    spans = [(offsets[start], offsets[end]) for start, end in active]
    document = read_markdown(text, front_matter=False)
    definitions: dict[str, tuple[int, int]] = {}
    for definition in document.definitions:
        # Markdown resolves the first definition, including when a second
        # definition inside the record would silently take over after a split.
        definitions.setdefault(definition.reference, definition.lines)
    for link in document.links:
        if link.reference is None:
            continue
        position = link.opener[0]
        index = bisect_right(spans, position, key=lambda span: span[0]) - 1
        if index < 0 or position >= spans[index][1]:
            continue
        start, end = spans[index]
        definition_span = definitions.get(link.reference)
        if definition_span is None or not (
            start <= definition_span[0] < definition_span[1] <= end
        ):
            raise MigrationError("shared_issue_reference")


def _issue_links(text: str, offset: int = 0) -> dict[int, tuple[int, str, str]]:
    """Bind each rendered link to its exact position and effective destination."""
    document = read_markdown(text, front_matter=False)
    definitions: dict[str, tuple[int, int]] = {}
    for definition in document.definitions:
        definitions.setdefault(definition.reference, definition.destination)
    links = {}
    for link in document.links:
        destination = link.destination
        if destination is None:
            destination = definitions.get(link.reference or "")
        if destination is None:
            raise MigrationError("unresolved_issue_link")
        start, end = destination
        target = text[start:end]
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        kind = "image" if link.image else "link"
        links[offset + link.opener[0]] = (offset + link.tail[-1][1], kind, target)
    for part in document.parts:
        if isinstance(part, Autolink):
            links[offset + part.start] = (offset + part.end, "autolink", part.destination)
    return links


def _check_merged_links(body: str, claim: str) -> None:
    """The reservation must neither capture a label nor turn plain text into a link."""
    prefix = normalise(body + "\n")
    expected = _issue_links(normalise(body))
    expected.update(_issue_links(normalise(claim), offset=len(prefix)))
    if _issue_links(prefix + normalise(claim)) != expected:
        raise MigrationError("changed_issue_links")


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
    active: list[tuple[int, int]] = []
    heading = ""
    cursor = 0
    for i, entry in enumerate(numbers.entries):
        start = entry.line - 1
        end = numbers.entries[i + 1].line - 1 if i + 1 < len(numbers.entries) else len(lines)
        for line in visible[cursor:start]:
            if (h := _heading(line)) and h[0] <= 2:
                heading = h[1] if h[0] == 2 else ""
        cursor = start + 1
        status = _disposition(heading, default)
        markers = {s for s in ("closed", "retired") if f"**{s.upper()}**" in entry.title}
        if markers:
            if len(markers) > 1 or (heading and status not in markers):
                raise MigrationError("conflicting_issue_disposition")
            status = markers.pop()
        severity = re.search(r"\[(critical|high|medium|low|info)\]", entry.title, re.I)
        for n in range(start + 1, end):
            if (h := _heading(visible[n])) and h[0] <= 4:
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
        if status in OPEN:
            active.append((start, end))
        result[entry.number] = _Record(
            title,
            severity[1].lower() if severity else "unspecified",
            status,
            body,
            heading,
        )
    _check_issue_references(lines, active)
    return result


def import_history(
    source: Path,
    files: Mapping[str, str],
    home: str,
    config: dict[str, object],
    supplements: tuple[tuple[int, int, int, str], ...] = (),
    issue_pairs: tuple[tuple[int, str, str], ...] = (),
    *,
    project: Callable[[str, str, dict[str, str]], str],
) -> tuple[list[Historical], dict[str, str]]:
    pairs = _issue_pairs(issue_pairs)
    declaration = config.get("issue_log")
    if declaration is None:
        if pairs:
            raise MigrationError("unused_issue_pair")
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
    raw = (source / path).read_bytes().decode("utf-8")
    opened = _bodies(raw, "open")
    closed = {}
    destinations = {path: "archive/Issues-source.md", ledger: ""}
    if archive in files:
        closed = _bodies((source / archive).read_bytes().decode("utf-8"), "closed")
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
        claims[number] = (name, text)
        destinations[name] = f"Issues/{number:04d}.md"
    reserved = _retired_numbers(raw)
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
        if number in reserved and record.status in OPEN:
            raise MigrationError("conflicting_issue_disposition")
        body = record.body
        if number in closed and number in opened:
            # The section heading determines status but is outside the saved body.
            archived = closed[number]
            if record.status in OPEN or record.status != archived.status:
                raise MigrationError("conflicting_issue_disposition")
            if not _same_description(record, archived, pairs.pop(number, None)):
                raise MigrationError("conflicting_issue_description")
            if _text(archived.body) != _text(body):
                body += "\n" + archived.body
        # Only the active projection moves links. Compare descriptions and
        # verify source pins above on the original bytes. The allocation may
        # have a different base directory from the issue that embeds it.
        if record.status in OPEN:
            body = project(body, path if number in opened else archive, destinations)
        if number in claims:
            origin, claim = claims[number]
            if record.status in OPEN:
                claim = project(claim, origin, destinations)
                _check_merged_links(body, claim)
            body += "\n" + claim
        records.append(Historical(number, record.title, record.severity, record.status, body))
    if pairs:
        raise MigrationError("unused_issue_pair")
    return records, destinations
