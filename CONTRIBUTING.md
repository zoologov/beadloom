# Contributing to Beadloom

Thank you for your interest in contributing to Beadloom! This document provides guidelines and instructions for contributing.

## Development Setup

### Prerequisites

- Python 3.10 or later
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- Git

### Getting Started

```bash
# Clone the repository
git clone https://github.com/zoologov/beadloom
cd beadloom

# Install in development mode with all dev dependencies
uv sync --all-extras

# Run tests
uv run pytest

# Run linter
uv run ruff check src/ tests/

# Run type checker
uv run mypy

# Install globally for CLI usage
uv tool install -e .
```

## Project Structure

```
beadloom/
├── src/beadloom/          # Main package
│   ├── context_oracle/    # BFS traversal, code indexer, cache, search
│   ├── doc_sync/          # Doc-code sync engine
│   ├── graph/             # YAML loader, rule engine, import resolver, diff
│   ├── infrastructure/    # SQLite DB, reindex, health snapshots
│   ├── onboarding/        # Bootstrap, doc generation, presets
│   ├── services/
│   │   ├── cli.py         # Click CLI (29 commands)
│   │   └── mcp_server.py  # MCP server (14 tools, stdio)
│   └── tui/               # Interactive terminal dashboard
├── tests/                 # pytest test suite
├── docs/                  # Project documentation (indexed by beadloom)
├── .beadloom/             # Beadloom data directory
│   └── _graph/            # YAML graph definitions
└── pyproject.toml         # Project configuration
```

## Running Tests

```bash
# Run all tests
uv run pytest

# Run tests with coverage
uv run pytest --cov=beadloom --cov-report=term-missing

# Run specific test file
uv run pytest tests/test_sync_engine.py -v

# Run tests matching a pattern
uv run pytest -k "test_stale" -v
```

## Code Style

We use [ruff](https://docs.astral.sh/ruff/) for linting and formatting:

```bash
# Check for lint issues
uv run ruff check src/ tests/

# Auto-fix lint issues
uv run ruff check --fix src/ tests/

# Format code
uv run ruff format src/ tests/
```

### Type Checking

We use mypy in strict mode:

```bash
uv run mypy
```

### Style Guidelines

- Follow PEP 8 conventions (enforced by ruff)
- Use type annotations for all function signatures
- Keep functions small and focused
- Write clear, descriptive variable names
- Add docstrings for public functions and classes
- Avoid `Any` / `# type: ignore` without a clear reason
- No bare `except:` — always specify exception types
- No mutable default arguments (`def f(x=[]):`)
- No `import *`
- No `print()` / `breakpoint()` in committed code

## Making Changes

### Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Add tests for new functionality
5. Run tests, linter, and type checker locally
6. Commit your changes with clear messages
7. Push to your fork
8. Open a pull request

### Commit Messages

Write clear, concise commit messages:

```
feat: add cycle detection for dependency graphs

- Implement recursive CTE-based cycle detection
- Add tests for simple and complex cycles
- Update documentation with examples
```

Prefix types: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`.

### Important: Don't Include .beadloom/ Database Changes

The `.beadloom/beadloom.db` file is the local index database. It is gitignored and should never be committed. The `.beadloom/_graph/` YAML files are tracked — changes to these are welcome.

### Pull Requests

- Keep PRs focused on a single feature or fix
- Include tests for new functionality
- Update documentation as needed
- Ensure CI passes before requesting review
- Respond to review feedback promptly
- Maintain or improve test coverage (target: 80%+)

## Testing Guidelines

### Writing Tests

We follow the AAA (Arrange-Act-Assert) pattern:

```python
def test_build_sync_state_creates_pairs(conn, project):
    # Arrange
    _setup_linked_data(conn, project)

    # Act
    pairs = build_sync_state(conn)

    # Assert
    assert len(pairs) >= 1
    assert pairs[0].ref_id == "F1"
```

Guidelines:

- Use pytest fixtures for shared setup
- Use `tmp_path` for filesystem tests
- Write descriptive test names that explain what is being tested
- Use parametrize for testing multiple scenarios
- Clean up resources in fixtures (use `yield` for teardown)
- Test both success and error paths

## Documentation

- Update `docs/` for user-facing changes (these files are indexed by beadloom itself)
- Update `README.md` for installation or usage changes
- Add inline code comments for complex logic
- Include examples in documentation

## Feature Requests and Bug Reports

### Reporting Bugs

Include in your bug report:
- Steps to reproduce
- Expected behavior
- Actual behavior
- Version of beadloom (`beadloom --version`)
- Python version and operating system

### Feature Requests

When proposing new features:
- Explain the use case
- Describe the proposed solution
- Consider backwards compatibility
- Discuss alternatives you've considered

## Code Review Process

All contributions go through code review:

1. Automated checks (tests, lint, type checking) must pass
2. At least one maintainer approval required
3. Address review feedback
4. Maintainer will merge when ready

## Development Tips

### Testing Locally

```bash
# Build and test your changes quickly
uv run beadloom init
uv run beadloom reindex
uv run beadloom status
uv run beadloom ctx <ref_id>
```

### Database Inspection

```bash
# Inspect the SQLite database directly
sqlite3 .beadloom/beadloom.db

# Useful queries
SELECT * FROM nodes;
SELECT * FROM edges;
SELECT ref_id, kind, summary FROM nodes WHERE kind = 'feature';
SELECT * FROM sync_state WHERE status = 'stale';
```

### MCP Server Testing

```bash
# Run the MCP server for testing
uv run beadloom mcp-serve
```

## Public API

Beadloom follows [Semantic Versioning](https://semver.org/), and the
version number is a promise about this list and nothing else (owner's ruling, 2026-10-08):

1. the commands, their options and their exit codes;
2. the keys of `.beadloom/config.yml`;
3. the keys and the value vocabularies of the JSON outputs: `ctx --json`, `status --json`,
   the debt report (`status --debt-report --json`) and `export`, whose artifact is JSON with
   no option;
4. the MCP tools;
5. the portal data file's schema;
6. the files generated for an adopter.

**Python import paths are not public API.** Modules under `beadloom.*` move when the graph
decomposes them, and no release promises otherwise.

[`docs/guides/public-api.md`](docs/guides/public-api.md) holds the same list with the references
for each item, the stability promise, and the table that turns a change into MAJOR, MINOR or
PATCH. A change to this list is a change to the promise: it is the owner's decision, and the
release that makes it says so in its change log.

## Release Process

A maintainer cuts releases after an explicit release decision. For the
unreleased workflow changes, first read the [API changes](docs/guides/public-api.md#workflow-changes)
and [operator procedure](docs/guides/workflow-upgrade.md). Require a
verified backup, a restore rehearsal and an independent acceptance
decision for the candidate. Keep the current installation in place while
any migration, host or protected-check requirement remains unresolved.

For the 10.0.0 candidate, also run the [exact scope check](.claude/development/docs/features/BDL-085/TRANSITION-PLAN.md#exact-scope-for-the-private-1000-delivery)
from a trusted reference against the reviewed commit. Preserve the two
original node findings and require both byte-level verifications. Check
every unowned path separately. Retain the original command, exit code,
findings and immutable report, including a refusal. The transition plan
requires a passing scope report before delivery. Record separately any
owner-authorised comparison for a specific review on its exact base,
head, tree and CI attempt. It cannot turn a refusal into a passing report.

For PR 114 the raw check on `4e17bafa` left 17 paths after the original
two verifications. Obtain the operator-held portal, indexing and PR 114
decisions (`RFC-PORTAL.md`, `RFC-REINDEX.md` and `RFC-PR114.md`) from the
approved reference. Compare the twelve portal paths and five indexing
paths with the exact files and revisions those decisions cover. Stop
if the approvals are missing, ambiguous or stale.
Record the old and new Git objects, decision, test evidence and independent
disposition per path. Verify the complete inventory and contributor
separation independently. Matching display names alone cannot prove
identity. A changed input requires fresh scope and archive comparisons.
Keep the operator records private. Neither report grants merge authority.

1. **Decide the version from the public API.** Classify every change since the last
   release against the [Public API](#public-api) list above, by the table in
   [`docs/guides/public-api.md`](docs/guides/public-api.md#how-a-change-sets-the-version).
   The highest row any change reaches decides MAJOR, MINOR or PATCH. A precedent from an
   earlier release is not a reason.
2. **Bump the version** in `src/beadloom/__init__.py` (`__version__`) — the single
   source of truth, read by `[tool.hatch.version]` and `beadloom --version`. Run
   `beadloom version-surface` before the bump: it lists every place the project states
   its version and the instrument that checks each one. Resolve older generated
   instructions through the reviewed migration plan. The new package no longer
   regenerates client files. The `(vX.Y.Z)` in the root node's `summary` in `.beadloom/_graph/beadloom.yml`
   is a CHECKED claim since BDL-062, so `beadloom lint --strict` fails on it rather than
   letting it fall two majors behind unnoticed, which is what it did.
3. **Update `CHANGELOG.md`** — move `[Unreleased]` into a dated `[X.Y.Z]` section,
   with *Breaking* first, then *Added*, *Changed* and *Fixed*, each line naming its pull
   request, and one sentence at the top saying which line made the version what it is.
   The CHANGELOG is where a release is NAMED. A domain document that says "until
   X.Y.Z ..." before X.Y.Z exists states a version nothing can hold it to, and
   `docs audit` reports it stale.
4. **Verify both distributions.** Start in a clean checkout of the reviewed
   release commit. Export only the release inputs into an empty directory
   outside the checkout. Hatch also copies ignore files found in the build
   root, so a build in the working tree is unsuitable for publication.
   The default `uv build` builds the wheel from the source archive.
   Set `REVIEWED_COMMIT` to the full 40-character lower-case Git ID from
   the independent review. Set `EVIDENCE` to an empty private directory
   outside the checkout. Use a trusted copy of the checker.

   ```bash
   set -euo pipefail
   export_dir=$(mktemp -d)
   dist_dir=$(mktemp -d)
   git archive HEAD -- pyproject.toml README.md LICENSE src/beadloom migration |
     tar -x -C "$export_dir"
   uv build "$export_dir" --out-dir "$dist_dir"
   python3 -I -S tests/release/check_distributions.py "$dist_dir" \
       --commit "$REVIEWED_COMMIT" --release X.Y.Z > "$EVIDENCE/inputs.json"
   python3 tests/release/verify_the_release.py \
       "$dist_dir"/beadloom-X.Y.Z-py3-none-any.whl \
       --release X.Y.Z --node-bin <a Node 22+ bin directory>
   ```

   The [archive check](tests/release/check_distributions.py) compares both
   member lists with the public file set and package contents with the checkout
   before any upload. The sdist adds the build files, README, license and the
   explicit list of [offline kit](migration/README.md) files. Keep conversion
   recipes and evidence outside that list. When adding a resource type, check
   both the Hatch configuration and the independent archive check. Test a
   clean install from each archive. Review the Git diff separately, including
   any tracker and planning records. Package exclusions do not protect Git.

   Keep the checkout and distributions unchanged throughout verification.
   The command requires the reviewed commit at the checkout's HEAD and reads
   its Git objects locally. Use `--project` to name a different checkout.
   The selected paths, bytes and executable flags must match the committed
   export and the archives. Executable files require owner execution.
   Files committed without execution must grant it to nobody. The checker
   reads through the gzip trailer and checks each wheel member's CRC.
   Keep `src/beadloom/__init__.py` to an optional module docstring and
   one literal string assignment to `__version__`. The version, archive
   filenames and both package metadata records must agree. Omitting
   `--release` and `--commit` runs the checkout comparison alone and
   produces no record.

   Keep the JSON only on exit 0. It records the commit, release, SHA-256
   of each archive and separate counts and SHA-256 digests for all inputs
   and the kit subset. Each input digest covers the sorted repository paths
   in UTF-8, each followed by a NUL and the file's raw 32-byte SHA-256.
   This checks correspondence of files. It cannot authenticate the build,
   establish approval or verify every generated packaging field. Retain the
   [separate comparison](#compare-a-staged-pair-with-a-separate-acceptance-record)
   for approved hashes and the installation checks for behaviour.

   The release verifier installs the wheel with its `languages` extra into a fresh environment with
   `UV_NO_CACHE=1`, writes a throwaway adopter project and runs the release's behaviour on it.
   Exit 0 means every check that ran holds. The three npm checks (`portal build`,
   `portal assets`, `portal lint:fsd`) need Node 22 or later and npm. Without `--node-bin`
   they run only when `PATH` holds both, and otherwise they are skipped: left out of the
   verdict, which then reads `VERDICT: N of N checks that ran hold (exit 0)`, and named under
   it as `Not run by this run: … (<reason>)`. Steps 4 and 7 pass `--node-bin`, which keeps the
   npm checks required in a release: a directory without a Node 22+ and npm stops the run with
   exit 2. Exit 3 means a version check failed; 4 means a behaviour check failed; 2 means the
   run could not start or a step could not run, so the checks it did not reach were not
   judged.
   When a run has more than one, the exit is the first of 3, 4, 2: a check that ran and failed
   already settles that the artifact is not the release. So an exit 2 means no check that ran
   failed, and the run is repeated once the step it names can run. Pass `--release`: its
   default is the release the script was last updated for.
5. **Open one PR to `main`** and verify all required checks on its final head.
   Run the tests and type checks as separate jobs. A local `beadloom ci` result
   that says `migration_required` does not verify managed acceptance. Follow
   the repository's merge policy and obtain the maintainer's decision.
6. **Publish only after acceptance.** For the workflow transition, first switch
   Beadloom to the verified unpublished candidate and confirm stable operation
   on a new task. Keep the approved release commit separate from the task merge.
   Require a separate publication decision. Follow the
   [staging and promotion requirements](#stage-and-promote-an-accepted-release)
   before publishing a final GitHub Release. Pre-releases cannot publish packages.
7. **Verify the downloaded release**, the same way, on the pin rather than the wheel:

   ```bash
   python3 tests/release/verify_the_release.py beadloom==X.Y.Z \
       --release X.Y.Z --node-bin <a Node 22+ bin directory>
   ```

   This is the artifact adopters install, so a green step 4 does not stand in for it. Exit 3
   with "the index holds no beadloom==X.Y.Z" right after the upload is the index not serving
   the new version yet; run it again once it does.
8. **The portal** redeploys from `main` via `deploy-site.yml` (`beadloom docs site` + VitePress).

When removing a top-level directory, grep every `.github/workflows/*` and `.gitlab-ci.yml`
for stale path references before releasing.

### Compare a staged pair with a separate acceptance record

Keep the accepted wheel and source hashes and the reviewed release
commit under independent control. Resolve the proposed tag or approved
build revision separately. Use the complete commit ID from that source.
A working checkout can contain uncommitted changes, so its HEAD alone
does not identify the inputs to a local rehearsal.

Copy only the two archives to an empty staging directory. Keep it
immutable during the check and while passing the files to the publisher.
Use a trusted copy of the verifier. Supply lower-case full Git IDs and
SHA-256 digests. The directory must contain exactly the expected regular
files. Include neither a manifest nor the build tool's ignore file.

```bash
python3 -I -S tests/release/verify_artifact_hashes.py "$ABS_STAGING" \
  --release 10.0.0 \
  --accepted-commit "$ACCEPTED_COMMIT" \
  --current-commit "$CURRENT_COMMIT" \
  --wheel-sha256 "$WHEEL_SHA256" \
  --sdist-sha256 "$SDIST_SHA256"
```

A comparison exits 0 for a matching pair, 1 for a mismatch and 2 for
invalid arguments. Request help separately. Run the same check on
downloads from each registry. The tool has no permission to approve a
commit, authenticate the source of the values or upload artifacts.
Continue to run the separate archive content and installation checks.
### Stage and promote an accepted release

Before enabling `.github/workflows/pypi-publish.yml`, verify the trusted
publisher mappings separately for TestPyPI and PyPI. Each must match the
repository, workflow and its own protected environment (`testpypi` or
`pypi`). Require independent reviewers, restrict deployments to protected
release tags and disallow bypass. Keep publishing disabled while any of
these arrangements is unverified. The workflow checks for reviewer rules
but cannot establish registry ownership or the integrity of the approvers.

From the independent acceptance record, set repository variables
`BEADLOOM_RELEASE_COMMIT` (full commit), `BEADLOOM_WHEEL_SHA256` and
`BEADLOOM_SDIST_SHA256` (lowercase hex). Do not compute those expectations
from the release job. Attach the exact accepted wheel and source archive
to the draft release. Publish the release only for its approved final
`vX.Y.Z` tag. An event with assets stages the attached distributions.
An event without assets builds from the committed inputs. A different
rebuild, missing file or mismatched tag stops the promotion.

The jobs without publishing permission check the inventory and hashes
and install both files. Both publishers consume the same artifact ID and
compare both hashes again. Approve TestPyPI separately. The read-back job
checks the versioned registry metadata, downloads both files, compares
their hashes and installs each in a clean environment. Review that result
before approving the production environment. Repeat the read-back on PyPI.
Existing filenames stop publication. After a partial upload, preserve its
evidence and reconcile both registry inventories against the acceptance
record before any separately authorised recovery. Do not retry blindly.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Code of Conduct

Be respectful and professional in all interactions. We're here to build something great together.

---

Thank you for contributing to Beadloom!
