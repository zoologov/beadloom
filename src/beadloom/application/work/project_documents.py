"""Deterministic project documents, with one body per numbered record."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

import html
import re
from typing import TYPE_CHECKING

from beadloom.application.work.catalog import filled_template
from beadloom.application.work.project_model import OPEN, Observation

if TYPE_CHECKING:
    from beadloom.application.work.project_model import Book, Entry


def _plain(text: str) -> str:
    return re.sub(r"([\\|*_~\[\]\x60])", r"\\\1", html.escape(" ".join(text.split()), quote=False))


def _body(entry: Entry, tasks: dict[str, str]) -> str:
    notes = []
    reports = []
    impacts = []
    decisions = []
    for position, event in enumerate(entry.history, 1):
        tag = f"- {event.day} ({position})"
        if isinstance(event, Observation):
            issue = event.issue
            notes.append(
                f"{tag} {_plain(issue.summary)} · {_plain(issue.surface)}"
                f" · {_plain(event.environment)} · {event.key}"
                f" {_plain(event.task)} · {_plain(event.candidate)}"
            )
            reports.append(
                f"{tag} Expected {_plain(issue.expected)}. Observed {_plain(issue.observed)}."
                f" Evidence {_plain(issue.evidence_id)}."
            )
            impacts.append(
                f"{tag} {issue.severity} · {_plain(issue.impact)}"
                + (f" · Workaround {_plain(issue.workaround)}" if issue.workaround else "")
            )
        else:
            decision = event.decision
            detail = (
                f"{tag} {decision.status} · {_plain(decision.reason)}"
                f" · {_plain(decision.owner)} · {_plain(decision.candidate)}"
                f" · {_plain(decision.evidence)}"
            )
            if decision.revisit:
                detail += " · Revisit " + _plain(decision.revisit)
            if decision.duplicate_of:
                detail += f" · [#{decision.duplicate_of}]({decision.duplicate_of:04d}.md)"
            decisions.append(detail)
    if entry.original:
        notes.insert(0, entry.original + "\n")
    links = [f"{key} {tasks.get(key, '')}".rstrip() for key in entry.keys]
    decisions.append(f"Current status · {entry.status}")
    if links:
        decisions.append("Work · " + ", ".join(links))
    return filled_template(
        "ISSUE",
        tuple("\n".join(lines) for lines in (notes, reports, impacts, decisions)),
        title=f"Issue {entry.number} — {_plain(entry.title)}",
    )


def render(book: Book, features: str) -> dict[str, bytes]:
    """Fold the exact same set into both views. Callers verify every body on disk."""
    files = {}
    opened: list[str] = []
    history: list[str] = []
    tasks = {key: ", ".join(_plain(t) for t in item.tasks) for key, item in book.work.items()}
    for n, entry in sorted(book.entries.items()):
        name = f"Issues/{n:04d}.md"
        files[name] = _body(entry, tasks).encode()
        rows = opened if entry.status in OPEN else history
        rows.append(
            f"{n}. [#{n} · {_plain(entry.title)}]({name})"
            f" · {_plain(entry.severity)} · {entry.status}"
            f" · {', '.join(entry.keys) or '—'}"
        )
    files["Issues.md"] = filled_template(
        "ISSUES", ("\n".join(opened), "\n".join(history))
    ).encode()
    goals = [f"- {o.id} · {_plain(o.title)}" for o in book.outcomes]
    priorities = [f"- {o.id} · {_plain(o.priority)} · {_plain(o.decision)}" for o in book.outcomes]
    milestones = ["| Work | Outcome | Status | Tasks | Issues |", "|---|---|---|---|---|"]
    for key, item in sorted(book.work.items()):
        ids = [f"[#{i}](Issues/{i:04d}.md)" for i in book.linked(key)]
        link = f"[{key}]({features}/{key}/ACTIVE.md)" if item.tasks else key
        milestones.append(
            f"| {link} | {item.outcome} | {item.status} | {tasks[key] or '—'} |"
            f" {', '.join(ids) or '—'} |"
        )
    managed = filled_template(
        "ROADMAP", ("\n".join(goals), "\n".join(priorities), "\n".join(milestones))
    )
    prefix = book.strategy + "\n\n" if book.strategy else ""
    files["ROADMAP.md"] = (
        prefix + "<!-- managed:roadmap -->\n" + managed + "<!-- /managed:roadmap -->\n"
    ).encode()
    return files
