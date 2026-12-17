# Beadloom workflow checks

![Beadloom](avatar.png)

The Beadloom GitHub App reports `beadloom/workflow` on pull requests
to `main`. Its verifier runs outside the pull request. The App can
write check results. It has read access to code, pull requests, Actions
and branch protection. The owner retains merge authority.

## What contributors should expect

1. Link the change to a work item. Keep the patch within its approved
   scope. A maintainer sponsors changes from external contributors.
2. Run the project checks and request an independent review of the
   exact commit. Resolve any findings and refresh the review after a push.
3. A maintainer collects the review and the owner signs the decision
   outside the pull request. The decision covers the repository, PR,
   base, head, changed files, review and CI attempt. Never commit signing
   keys, private review records or approval files.
4. The service checks the evidence against GitHub and publishes its own
   result. A new head, changed base, rerun or expired approval requires
   fresh verification. A green result can become stale during an outage.

## Required sources

| Source | Results |
| --- | --- |
| GitHub Actions | `gate`, `tests (3.10)`, `tests (3.11)`, `tests (3.12)`, `tests (3.13)`, `site-build`, `tests-locale (C)`, `tests-locale (en_US.ISO-8859-1)` |
| Beadloom | `beadloom/workflow` |

Before merging, confirm that all nine results still apply to the current
head and base and that approval remains valid. If the check is missing
or blocked, inspect its details and ask the maintainer to reconcile the
evidence. Keep the protection rules in place during an outage.

This is the policy for the current project workflow. Switching to the
managed workflow requires the full trusted journal and a separate
activation decision. The owner signature alone cannot authorise that
transition.

The [App avatar](avatar.png) is a 200 × 200 rendering of the
[project mark](../brand/beadloom-icon.svg).
