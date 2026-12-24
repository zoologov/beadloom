"""One vocabulary for workflow entry points, role duties and document previews."""
# beadloom:domain=application
# beadloom:component=work-flow

from __future__ import annotations

from dataclasses import dataclass

VERSION = 1


@dataclass(frozen=True)
class Entry:
    """An entry describes a protocol. Its presence does not grant permission."""

    purpose: str
    selectors: tuple[str, ...]
    actions: tuple[str, ...]


ENTRIES = {
    "task-init": Entry(
        "Explore scope and confirm the planning route before allocating work.",
        ("key", "target"),
        ("submit_plan", "decide_plan", "create"),
    ),
    "coordinator": Entry(
        "Check ownership, dependencies and the next eligible assignment.",
        ("key",),
        ("claim", "record_check", "review", "return_for_changes", "finish_role", "complete"),
    ),
    "checkpoint": Entry(
        "Reconcile progress, decisions and project records before transferring work.",
        ("task",),
        ("checkpoint", "offer", "accept", "withdraw"),
    ),
    "templates": Entry("List or preview the project's document templates.", (), ()),
}

DUTIES = {
    "explore": "Report affected scope, evidence and unresolved questions before typing.",
    "dev": "Reproduce the failure, work within approved scope and record exact changes.",
    "test": "Verify the candidate and record commands, counts, environment and omissions.",
    "review": "Judge independently against the approved intent and identify the revision.",
    "tech-writer": "Check documents and project records, then recheck any changed candidate.",
}


@dataclass(frozen=True)
class Template:
    """The preview and the required section names come from the same definition."""

    title: str
    sections: tuple[tuple[str, str], ...]

    def render(self) -> str:
        blocks = [f"# {self.title}"]
        blocks.extend(f"## {title}\n\n{prompt}" for title, prompt in self.sections)
        return "\n\n".join(blocks) + "\n"


_SCOPE = ("Axes", "Derive impact, record unresolved sites and obtain decisions with reasons.")
_TASKS = ("Beads", "| ID | Tracker | Name | Priority | Depends On |\n|---|---|---|---|---|")
_RECORDS = ("Project links", "Approved roadmap outcome, related issues and decision sources.")
_ACCEPTANCE = ("Acceptance Criteria", "Define observable results and refusal cases.")
_TEMPLATES = {
    "PRD": Template(
        "PRD: [work key] — [goal]",
        (
            ("Problem", "Who is affected and what can they reproduce?"),
            ("Impact", "Name the evidence and scale of the problem."),
            ("Goals", "Specify measurable outcomes."),
            ("Non-goals", "List exclusions and boundaries."),
            ("User Stories", "Link each need to its acceptance scenarios."),
            _ACCEPTANCE,
            _RECORDS,
        ),
    ),
    "RFC": Template(
        "RFC: [work key] — [decision]",
        (
            ("Overview", "Summarise the change and its boundaries."),
            ("Motivation", "Link the observed problem to the approved requirement."),
            ("Technical Context", "Name constraints, dependencies and affected interfaces."),
            _SCOPE,
            ("Proposed Solution", "Describe the behaviour, interfaces and recovery path."),
            ("Alternatives Considered", "Record trade-offs against the same criteria."),
            ("Risks", "Name a mitigation and verification method for each risk."),
            ("Open Questions", "Identify which decisions still require the owner."),
        ),
    ),
    "CONTEXT": Template(
        "CONTEXT: [work key] — [goal]",
        (
            ("Goal", "State the approved outcome."),
            ("Key Constraints", "Record scope, exclusions and mandatory checks."),
            ("Code Standards", "Reference the applicable project rules."),
            ("Architectural Decisions", "Record each decision, source and reason."),
            ("Related Files", "Link specifications and affected graph references."),
            ("Current Phase", "Record the next permitted action."),
            _RECORDS,
        ),
    ),
    "PLAN": Template(
        "PLAN: [work key] — [delivery]",
        (
            ("Epic Description", "Identify the approved result and dependencies."),
            ("Dependency DAG", "Specify blockers by logical assignment key."),
            _TASKS,
            ("Bead Details", "List roles, graph refs, allowed paths and evidence per assignment."),
            _RECORDS,
        ),
    ),
    "BRIEF": Template(
        "BRIEF: [work key] — [goal]",
        (
            ("Problem", "State the observed and expected behaviour."),
            ("Solution", "Describe the smallest approved change and its constraints."),
            _SCOPE,
            _TASKS,
            _ACCEPTANCE,
            _RECORDS,
        ),
    ),
    "ACTIVE": Template(
        "ACTIVE: [work key] — [focus]",
        (
            ("Current Bead", "Identify the assignment, owner and required outcome."),
            ("Progress", "Record checkpoint, decisions, remaining work and blockers."),
            ("Results", "| Bead | Status | Details |\n|---|---|---|"),
            ("Notes", "Include evidence, omissions, unresolved issues and next action."),
        ),
    ),
    "ROADMAP": Template(
        "Project roadmap",
        (
            ("Outcomes", "State the owner-approved goals and stable outcome IDs."),
            ("Priorities", "Record priority decisions with date, owner and rationale."),
            ("Milestones", "Link work, issues and evidence for each delivery milestone."),
        ),
    ),
    "ISSUE": Template(
        "Issue [number] — [summary]",
        (
            ("Observation", "Record the date, surface, context, environment and revision."),
            ("Reproduction", "Compare expected and observed behaviour. Link evidence."),
            ("Impact", "State severity, affected users and any workaround."),
            ("Disposition", "Record decisions, owner, related work and verification history."),
        ),
    ),
    "ISSUES": Template(
        "Project issues",
        (
            ("Open", "| Number | Summary | Severity | Status | Work |\n|---|---|---|---|---|"),
            ("History", "Generate links to closed, excluded and duplicate records."),
        ),
    ),
}


def filled_template(name: str, values: tuple[str, ...], *, title: str | None = None) -> str:
    """Share the preview's title and section order with verified project records."""
    original = _TEMPLATES[name]
    return Template(
        title or original.title,
        tuple((s[0], value) for s, value in zip(original.sections, values, strict=True)),
    ).render()


def templates() -> dict[str, str]:
    """Return all default previews without writing a scaffold."""
    return {name: template.render() for name, template in _TEMPLATES.items()}
