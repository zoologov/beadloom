# TUI — Interactive Architecture Dashboard

Beadloom TUI is a multi-screen terminal application built on Textual (>=0.80) for browsing the architecture graph, monitoring debt, running lint checks, and tracking documentation health -- all from a single keyboard-driven interface.

## Prerequisites

The TUI requires the optional `tui` dependency group:

```bash
pip install beadloom[tui]
# or
uv tool install beadloom[tui]
```

This installs `textual>=0.80` and `watchfiles>=0.20`.

## Launch

```bash
beadloom tui [--project DIR] [--no-watch]
beadloom ui  [--project DIR] [--no-watch]    # backward-compatible alias
```

| Flag | Description |
|------|-------------|
| `--project DIR` | Project root directory (default: current directory) |
| `--no-watch` | Disable the file watcher (useful for CI or testing) |

The TUI opens the SQLite database and initializes 7 data providers before displaying the Dashboard screen. The screen paints immediately; the debt score and git activity are filled in by a background worker (see [Startup Responsiveness](#startup-responsiveness)).

## Screens

The TUI has three screens, accessible via the `1`, `2`, and `3` keys. Each screen includes a description label below its header explaining the screen's purpose, and an action bar at the bottom with keybinding hints for available actions.

### Dashboard (key: 1)

Main overview showing architecture health at a glance.

```
+------------------------------------------------------+
|  beadloom tui -- ProjectName              Debt: 23 ^  |
+------------------------------------------------------+
|  Architecture overview: graph structure, git ...      |
+------------------------+-----------------------------+
|  Graph Tree            |  Activity + Lint            |
|  (left, 40%)           |  (right, 60%)               |
|                        |                             |
+------------------------+-----------------------------+
|  Node summary bar (selected node info)                |
+------------------------------------------------------+
|  [1]dash [2]explore [3]docs  [r]eindex [q]uit  * ok   |
+------------------------------------------------------+
|  [Enter]explore [r]eindex [l]int [s]ync-check ...     |
+------------------------------------------------------+
```

**Widgets:**

- **DebtGaugeWidget** -- Debt score with severity coloring (green 0-20, yellow 21-50, red 51+) and direction arrow. Shows `Debt: computing…` until the background worker reports a score.
- **Screen description** -- A label describing the screen purpose ("Architecture overview: graph structure, git activity, lint & debt health").
- **GraphTreeWidget** -- Interactive tree built from `part_of` edges showing the architecture hierarchy. Each node label includes a doc status indicator (green circle = fresh, yellow triangle = stale, red X = missing) and an edge count badge, which says how many of those edges only tests import through when any does (`[2 edges, 1 from tests]`; a node without one reads `[2 edges]`, BDL-UX #371). Nodes are sorted by kind (service > domain > feature) then alphabetically. Selecting a node emits a `NodeSelected` message that updates the summary bar.
- **ActivityWidget** -- Per-node git activity (BDL-078 F-activity): each node's bar is its changed lines in 30 days relative to the busiest node shown, styled by its level (`LEVEL_STYLES`: `hot` bold green, `warm` yellow, `cool` cyan, `quiet` and `dormant` dim), followed by the lines and level in words (`412 lines, hot`, `1 line, cool`) or, for `quiet` and `dormant`, `no change in 30 days, quiet` / `no change in 90 days, dormant`. The words come from `NO_CHANGE_WORDS` and `count_in_words`, re-exported by `application/graph_reads`, so they match `ctx` and the node card. An activity recorded before changed lines were counted reads as 0 lines. Shows `Analyzing git history…` until the background worker reports results.
- **LintPanelWidget** -- Violation counts with severity icons (error, warning, info) and individual violation details (rule name, affected node, description). A row stating how much of its edge set a layer rule judged LEADS the list and renders its MESSAGE, where the numbers are: such a row carries no `from_ref_id` and the rule description beside it describes the boundary rather than how much of it was looked at, so the panel used to print `architecture-layers (?)` and the rule's own description (BDL-070 A4). It leads for the reason `lint --format github` puts its `::notice::` first — the reach of a check is what the findings under it are true of. The header counts are unchanged: a population is counted exactly as every other finding is.
- **StatusBarWidget** -- Node count, edge count with how many of the edges come from tests, zero included (`823 edges, 0 from tests`, BDL-UX #371), doc count, a count of stale doc-code PAIRS rendered as `N stale pair(s)`, watcher status indicator, and last action message. Supports auto-dismissing notifications. It printed a bare `N stale` until BDL-069 `beadloom-rqma.5`; the sentence now comes from `stale_pairs_phrase` over the shared `StaleCount`, the same one the `s` key's notification uses. Over an index the sync check could not read the count is not printed: the bar reads `stale pairs not read: <error>` in SQLite's words (`stale pairs not read: database is locked` over a locked index), where it read `0 stale pair(s)` until `beadloom-8rc9`; an index older than the sync table is the empty index it is and reads `0 stale pair(s)`.
- **Action bar** -- Keybinding hints at the bottom of the screen showing available actions: `[Enter]explore`, `[r]eindex`, `[l]int`, `[s]ync-check`, `[S]napshot`, `[?]help`.

### Explorer (key: 2)

Deep-dive into a selected architecture node.

```
+------------------------------------------------------+
|  Explorer: context-oracle                             |
+------------------------------------------------------+
|  Node deep-dive: detail, dependencies, context bundle |
+------------------------+-----------------------------+
|  Node Detail           |  Dependencies / Context     |
|  (connections, symbols)|  (why tree or ctx preview)  |
|                        |                             |
+------------------------+-----------------------------+
|  [u]pstream [d]ownstream [c]ontext [o]pen  [Esc]back  |
+------------------------------------------------------+
```

The Explorer screen loads the node selected on the Dashboard (tracked via `NodeSelected` messages at the app level). You can also navigate directly via `BeadloomApp.open_explorer(ref_id)`.

**Widgets:**

- **Header** -- `coverage_header(rows)` in `widgets/doc_health.py`: coverage %, the NODES with a stale pair, and the node total. Every number is over nodes, one row per node, so the stale number is named `N node(s) with a stale pair` (the owner's ruling of 2026-10-20, `beadloom-r9t5`, BDL-UX #362); it printed `N stale` beside a status bar counting pairs. The rows come from `check_sync`, so the number is computed now and not marked `recorded`. When that check could not read the index, the error stands where the number would: `nodes with a stale pair not read: database is locked` (`beadloom-8rc9`).
- **Screen description** -- A label describing the screen purpose ("Node deep-dive: detail, dependencies, context bundle").
- **NodeDetailPanel** -- Shows ref_id, kind, summary, source path, a Connections summary (outgoing/incoming counts of the code edges, grouped by edge kind), the edges only tests import through under a `Test edges (N)` heading of their own after it, named `src —[depends_on]→ dst` as `beadloom why` names them and printed only when the node has one (BDL-UX #371), a Symbols list (top-level functions and classes from the code indexer with kind glyphs and line numbers), and documentation status (documented or missing).
- **DependencyPathWidget** -- Renders upstream or downstream dependency trees with connectors, edge types, and an impact summary (direct/transitive counts, and a `Recorded stale pairs:` row rendering the same count `beadloom why` prints, named by that count's own label). A tree line reached through an edge only tests import through reads `[depends_on, from tests]`, as in `beadloom why`; the test edges of the tree shown are listed under a `Test edges` heading when one exists, and the summary ends with `Test edges: N`, zero included. The widget shows one direction at a time, so it names and counts the test edges of that tree, where `beadloom why` counts both (BDL-UX #371). Toggle between `u`pstream and `d`ownstream views.
- **ContextPreviewWidget** -- Shows the context bundle for a node with estimated token count, character length, bundle keys, and the full bundle content. The widget supports vertical scrolling via `overflow-y: auto` for large context bundles.

### Doc Status (key: 3)

Documentation health overview with per-node status tracking.

```
+--------------------------------------------------------------------------+
|  Documentation Health -- 73% covered, 4 node(s) with a stale pair, 15 total |
+--------------------------------------------------------------------------+
|  Documentation health: coverage, freshness, ...       |
+------------------------------------------------------+
|  Node              Status    Doc Path     Reason      |
|  context-oracle    * fresh   README.md    --          |
|  graph             ^ stale   README.md    symbols     |
|  search            x missing --           --          |
+------------------------------------------------------+
|  [g]enerate  [p]olish  [Esc]back                      |
+------------------------------------------------------+
```

**Widgets:**

- **Header** -- `coverage_header(rows)` in `widgets/doc_health.py`: coverage %, the NODES with a stale pair, and the node total. Every number is over nodes, one row per node, so the stale number is named `N node(s) with a stale pair` (the owner's ruling of 2026-10-20, `beadloom-r9t5`, BDL-UX #362); it printed `N stale` beside a status bar counting pairs. The rows come from `check_sync`, so the number is computed now and not marked `recorded`. When that check could not read the index, the error stands where the number would: `nodes with a stale pair not read: database is locked` (`beadloom-8rc9`).
- **Screen description** -- A label describing the screen purpose ("Documentation health: coverage, freshness, staleness reasons").
- **DocHealthTable** -- DataTable with columns: Node, Status (indicator + label), Doc Path, Reason. Rows are sorted: stale first, then missing, then fresh. Color-coded by status. Supports row selection for generate/polish actions.
- **Action bar** -- Keybinding hints at the bottom showing available actions: `[g]enerate`, `[p]olish`, `[Esc]back`.

## Keyboard Bindings

### Global (available on all screens)

| Key | Action |
|-----|--------|
| `1` | Switch to Dashboard |
| `2` | Switch to Explorer |
| `3` | Switch to Doc Status |
| `Tab` | Cycle panel focus |
| `q` | Quit |
| `?` | Help overlay (keybinding reference) |
| `/` | Search overlay (FTS5 search) |
| `r` | Trigger reindex (runs `incremental_reindex`, refreshes providers -- debt and activity on a background thread) |
| `l` | Run lint check (shows violation count notification) |
| `s` | Run sync-check (notification `Sync: N stale pair(s)` — a count of doc-code pairs, as `sync-check` counts them; `Sync: stale pairs not read: <error>` when the check could not read the index) |
| `S` | Save snapshot (placeholder) |

### Dashboard

| Key | Action |
|-----|--------|
| `Enter` | Expand/collapse tree node or open detail |

### Explorer

| Key | Action |
|-----|--------|
| `d` | Show downstream dependents |
| `u` | Show upstream dependencies |
| `c` | Show context bundle preview |
| `o` | Open primary source file in `$EDITOR` |
| `Esc` | Return to previous screen |

### Doc Status

| Key | Action |
|-----|--------|
| `g` | Generate doc skeleton for selected node |
| `p` | View polish data for selected node |
| `Esc` | Return to previous screen |

## Overlays

### Search Overlay (`/`)

Modal screen for FTS5 full-text search across architecture nodes. When the `search_index` table is populated, search uses FTS5; otherwise it falls back to SQL LIKE matching on the `nodes` table. Results are displayed as a numbered list with kind, ref_id, and snippet. Press Enter to search, Enter again to navigate to the first result, or Esc to dismiss.

### Help Overlay (`?`)

Modal screen showing all keybindings organized by context (Global, Dashboard, Explorer, Doc Status). Dismissed with Esc.

## File Watcher

The TUI includes a background file watcher powered by `watchfiles` (optional dependency). It monitors the paths `beadloom watch` monitors, the application watcher's `watched_paths`:

- The graph YAML directory (`.beadloom/_graph/`)
- The docs directory (`docs_dir` in `.beadloom/config.yml`, default `docs`)
- Every scan path `.beadloom/config.yml` names (default `src`, `lib`, `app`), those on disk

Its first log line names them, as `beadloom watch`'s first line does: `4 path(s) watched: .beadloom/_graph, docs, backend/src, frontend/src` on the monorepo fixture. With nothing on disk to watch it logs `0 path(s) watched: none; the file watcher is disabled` as a warning and starts no worker. Until BDL-UX #377 (`beadloom-ywff`) it watched the source directories of the graph's nodes (`GraphDataProvider.get_source_paths()`), a population neither the index nor `beadloom watch` reads, and filtered through a copy of the application watcher's filter.

**Behavior:**

- 500ms debounce window to avoid event spam
- Filters through the application watcher's `filter_relevant`, which keeps a change to a file of `WATCH_EXTENSIONS`: the index's code extensions (`infrastructure.scan_paths.CODE_EXTENSIONS`) beside `.yml`, `.yaml` and `.md`. Until BDL-UX #376 it kept its own list of seven code extensions
- Skips temporary files (`~` prefix, `.tmp` suffix) and hidden directories (except `.beadloom`)
- Posts `ReindexNeeded` message with changed paths to the app
- Status bar shows "changes detected (N)" badge when files change
- Pressing `r` triggers reindex, refreshes providers (debt and activity on a background thread), and clears the badge

**Disable:** Use `--no-watch` to run without the file watcher. If `watchfiles` is not installed, the watcher is disabled gracefully with a log warning.

## Architecture

### Data Flow

```
BeadloomApp
  |-- on_mount: open DBs -> init providers -> install screens -> push Dashboard -> start watcher
  |
  Screens
  |-- DashboardScreen.on_mount -> load graph, lint, status bar; queue debt + activity
  |-- ExplorerScreen.set_ref_id -> load node detail, dependencies, context
  |-- DocStatusScreen.on_mount -> compute doc rows, coverage stats
  |
  Data Providers (thin read-only wrappers)
  |-- GraphDataProvider    -> SQLite: nodes, edges, hierarchy, doc_ref_ids, source_paths
  |-- LintDataProvider     -> rule_engine.load_rules() + evaluate_all()
  |-- SyncDataProvider     -> engine.check_sync()
  |-- DebtDataProvider     -> debt_report.collect_debt_data() + compute_debt_score()
  |-- ActivityDataProvider -> git_activity.analyze_git_activity()
  |-- WhyDataProvider      -> why.analyze_node() (on-demand per ref_id)
  |-- ContextDataProvider  -> builder.build_context() + estimate_tokens() (on-demand)
  |
  DashboardSlowWorker (threaded Textual Worker)
  |-- refreshes DebtDataProvider + ActivityDataProvider
  |-- posts results back via call_from_thread
  |
  FileWatcherWorker (threaded Textual Worker)
  |-- watches the graph dir, the docs dir and the scan paths
  |-- debounce 500ms
  |-- posts ReindexNeeded -> StatusBar badge
```

### Startup Responsiveness

Textual switches the terminal to the alternate screen buffer as soon as the app
starts, so anything the first paint waits on is time the user spends looking at
a blank terminal. The Dashboard therefore splits its load in two:

- **On the event loop** — the graph tree, lint panel and status bar counts. These
  are graph-index reads and return in milliseconds.
- **On a background thread** — `DebtDataProvider` and `ActivityDataProvider`.
  Debt walks the working tree (via test mapping) and activity shells out to
  `git log`; together they can take seconds on a large repository. The gauge
  shows `Debt: computing…` and the activity panel `Analyzing git history…`
  until the worker delivers real values through `call_from_thread`.

Pressing `r` (reindex) follows the same split: `BeadloomApp._refresh_providers()`
refreshes only the event-loop providers, and the Dashboard re-queues the worker
for debt and activity.

Because a thread worker cannot be pre-empted, a re-queued slow load can overlap
the one still running. The two slow providers therefore use a second SQLite
connection opened with `check_same_thread=False`, and every worker holds
`BeadloomApp.worker_conn_lock` while using it, so only one thread touches that
connection at a time. Workers also check `BeadloomApp.is_shutting_down` before
publishing results, and unmount skips closing the worker connection if a thread
still holds the lock rather than stalling quit.

### Module Structure

Each provider accepts `sqlite3.Connection` and `Path` (project_root), supports `refresh()` for reactive updates. Screens follow Textual's `Screen` pattern with `push_screen()`/`pop_screen()` navigation. CSS layout is defined in separate `.tcss` files per screen.

```
src/beadloom/tui/
  __init__.py             -- launch() entry point
  app.py                  -- BeadloomApp: screens, bindings, providers, watcher
  data_providers.py       -- 7 data provider classes
  file_watcher.py         -- FileWatcherWorker, ReindexNeeded message
  screens/
    dashboard.py          -- DashboardScreen
    explorer.py           -- ExplorerScreen
    doc_status.py         -- DocStatusScreen
  widgets/
    graph_tree.py          -- GraphTreeWidget + NodeSelected message
    debt_gauge.py          -- DebtGaugeWidget
    lint_panel.py          -- LintPanelWidget
    activity.py            -- ActivityWidget, LEVEL_STYLES
    domain_list.py         -- DomainList (OptionList of the domains; DomainSelected, NodeSelected messages)
    status_bar.py          -- StatusBarWidget
    node_detail_panel.py   -- NodeDetailPanel
    dependency_path.py     -- DependencyPathWidget
    context_preview.py     -- ContextPreviewWidget
    doc_health.py          -- DocHealthTable + compute helpers
    help_overlay.py        -- HelpOverlay (ModalScreen)
    search_overlay.py      -- SearchOverlay (ModalScreen)
  styles/
    app.tcss               -- app-level styles
    dashboard.tcss         -- dashboard layout
    explorer.tcss          -- explorer layout
    doc_status.tcss        -- doc status layout
```

## Constraints

- Requires `textual>=0.80` optional dependency (`beadloom[tui]`)
- Read-only database access (except reindex action which writes)
- No network access -- fully local
- Data providers are read-only wrappers -- no new DB tables
- No built-in LLM calls (agent-native principle)

## API

Module `src/beadloom/services/commands/dashboard.py` (CLI command layer):

- `_launch_tui(*, project, no_watch)` -- shared implementation for `tui`/`ui` Click commands; resolves `project_root`, validates that `.beadloom/beadloom.db` exists, then calls `beadloom.tui.launch()`. Exits with an error message if the `textual` optional dependency is missing or the database has not been created.
- `tui(*, project, no_watch)` -- Click command registered on the root CLI group; launches the interactive terminal dashboard.
- `ui(*, project, no_watch)` -- Click command alias for `tui`; identical behaviour, preserved for backward compatibility.

Module `src/beadloom/tui/__init__.py`:

- `launch(db_path, project_root, *, no_watch=False)` -- entry point

Module `src/beadloom/tui/app.py`:

- `BeadloomApp(db_path, project_root, *, no_watch=False)` -- main Textual App

Module `src/beadloom/tui/data_providers.py`:

- `GraphDataProvider` -- `get_nodes()`, `get_edges()`, `get_code_edges()`, `get_test_edges()`, `get_node(ref_id)`, `get_node_with_source(ref_id)`, `get_hierarchy()`, `get_edge_counts()`, `get_test_edge_counts()`, `get_doc_ref_ids()`, `get_source_paths()`, `get_symbols(ref_id)`
- `LintDataProvider` -- `get_violations()`, `get_violation_count()`. Each row carries `rule_name`, `rule_type`, `severity`, `from_ref_id`, `to_ref_id`, `description` and `message`. This provider is one of the two surfaces in the product that call `evaluate_all` without ever building a `LintResult`, so a finding is the only thing that reaches it — and the layer rule states its population IN the message. `rule_type` and `message` were both dropped before BDL-070 A4, which is why the numbers never reached the screen
- `SyncDataProvider` -- `get_sync_results()`, `get_stale_count()`, `get_coverage()`, `get_not_read()`. Since BDL-061 S4b it passes the project's resolved document-section requirements into `check_sync`, so the dashboard sees the `incomplete` document-shape rows the CI gate sees rather than a quieter view of the same project. `get_not_read()` is the error the last check could not read past, in its own words, or `None`: only SQLite's `no such table` (asked through `application.graph_reads.is_missing_table_error`) is read as an index with no pair, and every other error — a locked database, any other `OperationalError`, an `OSError` or a `ValueError` the check raises — leaves no result and is named, so no surface prints a zero it did not count (`beadloom-8rc9`, the rule of `evgb` and `vc0c`). It caught `(OSError, ValueError, sqlite3.OperationalError)` and kept `[]` before
- `DebtDataProvider` -- `get_debt_report()`, `get_score()`
- `ActivityDataProvider` -- `get_activity()`; passes the `part_of` containers (`graph_reads.get_part_of_containers`), so a box reads with its parts, and the project's `activity.exclude` patterns (`application.activity_settings.activity_exclusions`), as the reindex does (BDL-078); reads git activity through `application/graph_reads.analyze_git_activity`, never `infrastructure.git_activity` directly — the `tui-no-direct-infra` boundary forbids it, and since BDL-UX #172 the rule can actually say so
- `WhyDataProvider` -- `analyze(ref_id, reverse=False)`
- `ContextDataProvider` -- `get_context(ref_id)`, `estimate_tokens(text)`

Module `src/beadloom/tui/file_watcher.py`:

- `start_file_watcher(app, project_root, *, debounce_ms=500)` -- returns `Worker` or `None`. It took the graph's node sources as `source_paths` until BDL-UX #377
- `ReindexNeeded(changed_paths)` -- custom Textual message

## Testing

TUI tests use Textual's headless pilot framework (`app.run_test()`).

```bash
uv run pytest tests/integration/tui/test_tui.py -v
```

Tests cover all 7 data providers, app shell instantiation, screen switching, CLI commands (`tui` and `ui`), all dashboard and explorer widgets, file watcher integration, overlays, keyboard actions, and status bar notifications.
