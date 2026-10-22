# Watcher

File watcher for automatic reindex on file system changes.

Source: `src/beadloom/application/watcher.py`

## Specification

### Purpose

The watcher module monitors project directories for file changes and automatically triggers reindex operations. It uses the `watchfiles` library for efficient file system monitoring with configurable debounce. Graph YAML changes trigger a full reindex; all other changes (docs, code) trigger an incremental reindex. A callback mechanism supports programmatic consumers beyond the default Rich console output.

### Data Structures

#### WatchEvent (frozen dataclass)

| Field | Type | Description |
|-------|------|-------------|
| `files_changed` | `int` | Number of relevant files in the debounced batch |
| `is_graph_change` | `bool` | `True` if any changed file is inside `.beadloom/_graph/` |
| `reindex_type` | `str` | Either `"full"` or `"incremental"` |

### Constants

#### `DEFAULT_DEBOUNCE_MS`

```python
DEFAULT_DEBOUNCE_MS = 500
```

Default debounce interval in milliseconds. Changes within this window are batched into a single reindex.

#### `WATCH_EXTENSIONS`

Frozen set of file extensions that the watcher considers relevant: the index's one list of code
extensions, `infrastructure.scan_paths.CODE_EXTENSIONS` (20 extensions), beside the graph's
YAML and the documents.

```python
_GRAPH_AND_DOCUMENT_EXTENSIONS = frozenset({".yml", ".yaml", ".md"})
WATCH_EXTENSIONS = CODE_EXTENSIONS | _GRAPH_AND_DOCUMENT_EXTENSIONS
```

The TUI's file watcher (`tui/file_watcher.py`) reads this set through `filter_relevant`, so the
two watchers react to one set of files. Until BDL-UX #376 (`beadloom-gzla`) each kept a list of its own, `.yml`,
`.yaml`, `.md` and seven code extensions (`.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.go`, `.rs`).
An edit to a `.vue`, `.mjs`, `.cjs`, `.kt`, `.kts`, `.java`, `.swift`, Objective-C or C-family
file under a watched folder therefore started no reindex, although the reindex reads that file.

### Watched Directories

`watched_paths(project_root)` builds the list of directories to monitor: the paths the index
reads, in this order, each once, and only those that are directories on disk.

| Directory | Read from | Purpose |
|-----------|-----------|---------|
| `.beadloom/_graph/` | fixed | Graph YAML definitions |
| the docs directory | `docs_dir` in `.beadloom/config.yml` (`infrastructure.doc_roots.resolve_docs_dir`, default `docs`) | Markdown documentation |
| each scan path | `scan_paths` in `.beadloom/config.yml` (`infrastructure.scan_paths.resolve_scan_paths`, default `src`, `lib`, `app`) | Source code |

A scan path that is a file, or that does not exist, is not watched: the index reads nothing from
it either. A path named twice is watched once.

Until BDL-UX #377 (`beadloom-ywff`) the list was four fixed folders, `docs`, `src`, `lib` and
`app`, beside the graph directory. On a project whose code lives under `frontend/` and
`backend/`, the shape of the monorepo fixture and of the first client's repository, the watcher
watched the graph and the documents and no code folder, so an edit to a frontend file started no
reindex. A project that declares neither key watches what it did before, because the defaults of
both keys are the folders the fixed list named.

`watched_paths_line(project_root, paths)` is the first line both watchers print: how many paths
they watch and which, project-relative, zero included.

```
4 path(s) watched: .beadloom/_graph, docs, backend/src, frontend/src
0 path(s) watched: none
```

The line read `Watching: .beadloom/_graph, docs` on the monorepo fixture before BDL-UX #377,
which named the paths and not how many, and a project with nothing to watch printed
`No directories to watch.` instead of a count. When the count is zero the watcher prints the line
and returns.

### Change Classification

Changes are classified by path to determine reindex type:

- **Graph change**: File path starts with `<project_root>/.beadloom/_graph/` (checked by `_is_graph_file`).
- **Non-graph change**: All other relevant files.

If any file in a debounced batch is a graph change, the entire batch triggers a **full reindex**. Otherwise, an **incremental reindex** is triggered.

### Filtering Logic

`filter_relevant(changes, project_root)` is the one filter both watchers read. The TUI's file
watcher kept a copy of it, `_filter_paths`, until BDL-UX #377. It applies the following filters
to raw file system events:

1. **Temp file exclusion**: Skip files whose name starts with `~` or ends with `.tmp`.
2. **Extension filter**: Skip files whose suffix is not in `WATCH_EXTENSIONS`.
3. **Relative path check**: Skip files that are not relative to `project_root`.
4. **Hidden directory exclusion**: Skip files inside hidden directories (name starts with `.`), with the explicit exception of `.beadloom`. Only directory components are checked, not the filename itself.

### Watch Loop

`watch(project_root, debounce_ms, callback)` operates as follows:

1. Resolve watch paths via `watched_paths`.
2. Print the first line, `watched_paths_line` (`N path(s) watched: ...`), via Rich console.
3. If no paths, return. Otherwise print the debounce configuration.
4. Enter `watchfiles.watch()` loop with configured debounce.
5. For each batch:
   a. Filter to relevant changes via `filter_relevant`.
   b. If no relevant changes remain, skip.
   c. Determine if any graph file changed.
   d. Execute full or incremental reindex accordingly.
   e. Print timestamped summary (UTC `HH:MM:SS` format) with reindex type and file count.
   f. If `callback` is provided, invoke it with a `WatchEvent`.
6. On `KeyboardInterrupt`, print stop message and return.

### CLI Interface

```
beadloom watch [--debounce MS] [--project DIR]
```

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--debounce` | `int` | `500` | Debounce delay in ms |
| `--project` | `Path` | `None` (current directory) | Path to the project root |

The CLI command (`watch_cmd` in `src/beadloom/services/commands/dashboard.py`) performs two pre-flight checks before invoking `watch()`:
1. Verifies that `watchfiles` is importable; exits with error and install instructions if missing.
2. Verifies that the `.beadloom/_graph/` directory exists; exits with error suggesting `beadloom init` if missing.

The command also wraps the `watch()` invocation in a second `try/except ImportError` as a safety net, catching cases where the import succeeds at module-load time but fails at call time (e.g., partial installation).

## API

### Public Functions

```python
def watch(
    project_root: Path,
    debounce_ms: int = DEFAULT_DEBOUNCE_MS,
    callback: Callable[[WatchEvent], None] | None = None,
) -> None
```

Watch project files and auto-reindex on changes. This function blocks until interrupted by `KeyboardInterrupt`. The `callback` parameter enables programmatic consumers to receive `WatchEvent` notifications after each reindex.

```python
def watched_paths(project_root: Path) -> list[Path]
```

The directories both watchers watch: the graph directory, the docs directory and the scan paths,
those on disk, each once (see *Watched Directories*). The TUI's file watcher imports it.

```python
def watched_paths_line(project_root: Path, paths: list[Path]) -> str
```

The first line both watchers print, `N path(s) watched: <paths>`, `none` when there are none.

```python
def filter_relevant(
    changes: Iterable[tuple[object, str]],
    project_root: Path,
) -> list[tuple[object, str]]
```

Filter raw `watchfiles` change events to only relevant changes. Each change is a `(change_type, path_str)` tuple. The one filter both watchers read (see *Filtering Logic*).

### Internal Functions

```python
def _is_graph_file(path_str: str, project_root: Path) -> bool
```

Check if a file path string is inside the `.beadloom/_graph/` directory by comparing against the directory prefix string.

```python
def _format_time() -> str
```

Return current UTC time as `HH:MM:SS` string.

### Public Classes

```python
@dataclass(frozen=True)
class WatchEvent:
    files_changed: int
    is_graph_change: bool
    reindex_type: str  # "full" | "incremental"
```

### Public Constants

```python
DEFAULT_DEBOUNCE_MS: int = 500
```

## Invariants

- Graph YAML changes (files inside `.beadloom/_graph/`) always trigger a full reindex, never incremental.
- Only one reindex executes per debounced batch. Multiple file changes within the debounce window are coalesced.
- The `callback` is invoked after the reindex completes, not before.
- `WatchEvent.reindex_type` is always either `"full"` or `"incremental"` -- no other values.
- `filter_relevant` never passes through temp files or files with non-watched extensions.
- Both watchers watch the paths `watched_paths` returns and filter through `filter_relevant`.
  `tests/unit/application/watcher/test_one_filter_serves_both_watchers.py` fails while a second
  function in the source tree filters a change by the watched extensions.
- The first line names the number of paths watched, zero included.

## Constraints

- Requires the `watchfiles` optional dependency. It is not installed by default; install via `beadloom[watch]` extra (or `pip install beadloom[watch]`). The CLI command catches `ImportError` at two points (import and invocation) and provides install instructions.
- The CLI command also requires `.beadloom/_graph/` to exist; it exits with an error suggesting `beadloom init` if the directory is missing.
- `KeyboardInterrupt` is the only supported mechanism to stop the watch loop. There is no programmatic stop/cancel API.
- The watcher does not recurse into hidden directories except `.beadloom`. Files in `.git/`, `.venv/`, or other dotdirs are never watched.
- Watch paths are resolved once at startup. A scan path created after the watcher starts, or one added to `config.yml`, is not picked up until the watcher is restarted.
- The watcher uses `watchfiles.watch()` which internally uses the `notify` Rust crate for platform-native file system events. Behavior on network file systems may be unreliable.
- Console output uses Rich formatting. In non-TTY environments the formatting degrades gracefully but timestamps and messages are still emitted.

## Testing

Test files: `tests/unit/application/watcher/test_watcher.py`,
`tests/unit/application/watcher/test_the_watcher_sees_every_extension_the_index_reads.py`,
`tests/unit/application/watcher/test_the_watcher_watches_the_paths_the_index_reads.py`,
`tests/unit/application/watcher/test_one_filter_serves_both_watchers.py`,
`tests/integration/tui/test_the_file_watcher_sees_every_extension_the_index_reads.py`,
`tests/integration/tui/test_the_file_watcher_watches_the_paths_the_index_reads.py` and the
scenarios of `tests/acceptance/application/watcher/an_edit_to_any_file_the_index_reads_starts_a_reindex.feature`
and `tests/acceptance/application/watcher/watch_watches_the_paths_the_index_reads.feature` (the
monorepo fixture: the first line names `backend/src` and `frontend/src`, and a `.ts` edit under
`frontend/` starts an incremental reindex).

Tests should cover the following scenarios:

- **`watched_paths`**: Verify the scan paths and the docs directory of `config.yml` are returned in order, only those on disk, each once. Verify the defaults when nothing is declared and an empty list when nothing exists.
- **`watched_paths_line`**: Verify the count and the paths, and `0 path(s) watched: none`.
- **`_is_graph_file`**: Verify `True` for paths inside `.beadloom/_graph/` and `False` for all other paths.
- **`filter_relevant` -- temp files**: Verify files starting with `~` or ending with `.tmp` are excluded.
- **`filter_relevant` -- extension filter**: Verify files with non-watched extensions (e.g., `.pyc`, `.log`) are excluded.
- **`filter_relevant` -- hidden directories**: Verify files in `.git/` or `.venv/` are excluded, but files in `.beadloom/_graph/` are included.
- **`filter_relevant` -- outside project root**: Verify files not relative to `project_root` are excluded.
- **`WatchEvent` construction**: Verify correct field values for graph changes (full reindex) and non-graph changes (incremental reindex).
- **`_format_time`**: Verify output format matches `HH:MM:SS`.
- **Watch loop integration**: Mock `watchfiles.watch` to yield controlled batches, verify correct reindex functions are called and callback receives expected `WatchEvent` values.
- **No watch paths**: Verify `watch()` prints `0 path(s) watched: none` and returns when no directories to watch exist.
