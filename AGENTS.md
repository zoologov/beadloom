# Working on Beadloom

Start with [the project instructions](.beadloom/AGENTS.md) and
[the roadmap](.claude/development/ROADMAP.md). The repository keeps its existing
planning documents under `.claude/development/docs/features/<KEY>/`. Any client
can read them. The directory name does not select an executor.

- Run `beadloom prime` or MCP `prime`. Prefer the checkout's `.venv/bin/beadloom`
  when it exists. Check `git status --short --branch` before editing.
- For an independent review use `beadloom review-brief <id>` first. Withhold
  author comments until the verdict. For other existing assignments, start
  with `bd show <id>` and `bd comments <id>`.
  Verify the work-item key, graph refs, actual revision, ownership and next step
  against the relevant BRIEF or CONTEXT and ACTIVE when present. Use
  `beadloom ctx <ref-id>` and `beadloom why <ref-id>` to check scope.
- For new work, inspect `bd ready --limit 0`. Claim a ready task before writing.
  Respect existing claims and unrelated edits. If a link is missing, resolve
  the ambiguity before creating or modifying records. Do not retry `task_init`
  blindly.
- Preserve decisions, changes, exact checks, omissions, blockers and next action
  in the task record and working documents. Verify each write. Follow the
  [repository rules](.beadloom/flow/claude/CLAUDE.md) for shared work and landing.
  Run the relevant tests and the checks in the project instructions.
  `beadloom ci` does not run the test suite. Merge through a PR.
  Only Beadloom Merge can update `main`. Keep all nine required checks.
  Before conversion, workflow approval and a merge order are separate.
  The approved automatic policy applies only to enrolled journal-backed
  work after the switch. See the [integration guide](ops/github_app_vps/INTEGRATION.md).

The [BDL-085 requirements](.claude/development/docs/features/BDL-085/PRD.md) are
approved. The [technical design](.claude/development/docs/features/BDL-085/RFC.md)
and [single CLI workflow](.claude/development/docs/features/BDL-085/agent-flow.md)
are approved for implementation. The development branch supports read-only
`beadloom flow` discovery and `beadloom flow templates`. These commands
cannot claim work. The flow requires guarded transitions, protected integration
and isolated writes together. Keep using the current commands and shared
[process rules](.claude/CLAUDE.md) until the
[one-time migration](.claude/development/docs/features/BDL-085/claude-migration.md)
is verified and applied. It will switch the whole project together. Recovery
will use a verified backup.
