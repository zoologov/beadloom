# Agent Prime

Compact project context for CLI and MCP sessions.

## Layers

1. **Project guide.** Bootstrap writes `.beadloom/AGENTS.md` with the MCP catalog,
   architecture rules and conventions. The generated list covers the installed server's
   graph tools plus `work_inspect` and `work_apply`. A server connected to a workflow host
   exposes only the workflow pair to its scoped client. The guide grants no permissions.

2. **Workflow discovery.** `beadloom flow --json` shows the proposed project guidance,
   role duties and command purposes. See [project overlays](../../../../guides/project-overlays.md)
   for the sources and [workflow upgrades](../../../../guides/workflow-upgrade.md) for
   conversion. Bootstrap registers no editor or MCP client. Its result keeps
   `mcp_editor=None` and `rules_files=[]` for callers. Both `init` and `bootstrap_project()`
   refuse to replace a declared workflow, even when the caller requests a forced init.

3. **The ignore block** (one write) — `bootstrap_project()` also calls
   `ignore_block.ensure_ignore_block()`, so the derived state bootstrap is about to create
   under `.beadloom/` (the index, and later the guard firing record) does not arrive as
   untracked churn in the adopter's repository. It is appended once and never rewritten,
   the result is returned as `ignore_added` / `ignore_skipped_reason`, and `beadloom init`
   prints it. The same call names the portal's output directory, `/site/`, with
   `ensure_portal_ignored()` (BDL-076 `beadloom-ujzb.13`), returned as `portal_ignore`; it
   writes nothing when a line already decides for `site/` or when `site/` already holds files,
   except untracked files of the portal `docs site` wrote, which the `is_portal` probe the CLI
   hands to `bootstrap_project()` recognises (`beadloom-ujzb.24`, m4). Such a top-level folder
   is not scanned either; `bootstrap_project()` returns it as `generated_portals`, and `init`
   prints a `Not scanned: site/ - ...` line for it.
   See the [ignore-block component](../../components/ignore-block/DOC.md).

4. **The domain-parent post-condition** (one invariant, two writers) — every node
   `bootstrap_project()`
   writes leaves the function with at least one outgoing `part_of` edge, to its classified
   parent where one exists and to the root service node otherwise. It reads no kind since
   BDL-067 `.17`: until then it said `kind: domain`, the kind today's generated rules require
   a parent for, while `generate_rules` also writes `feature-needs-parent` and the sibling
   statement in `import_docs` already covered every kind — two writers of one invariant
   disagreeing about its population (the review of `.16`, minor 2). One node is carved out
   and the sentence says so since BDL-067 `.6`: a node whose `ref_id` is the root's own gets
   no edge, because an edge from a node to itself is not a parent.
   That `ref_id` collision was reachable on `src/<project>/` until BDL-069 and is not
   produced by either writer now — see *Two nodes never share a ref_id* below; the carve-out
   stays because this function also runs over a graph a hand edit can reach. The
   same call writes `domain-needs-parent` into the adopter's `rules.yml` whenever it writes a
   domain, so a domain without that edge makes `init` exit 0 over a graph the very next
   `lint --strict` rejects — measured as rc 0 then rc 1 on a flat TypeScript project
   (BDL-UX #192). `parent_edges.missing_parent_edges(nodes, root_ref_id, parented)` enforces
   it over the whole node list rather than inside the branch that was reported, and reads
   *root_ref_id* back from the root node instead of recomputing it, because cluster refs pass
   through `_sanitize_ref_id` and the root ref does not.

   `import_docs()` is the **second** writer of `domain` nodes and did not receive the
   invariant until BDL-067 `.14`: every document the classifier could not place became a
   domain with no parent, in `imported.yml`, in the same run that wrote
   `domain-needs-parent` at error severity — so `init --yes --mode both` exited 0 and the
   next `lint --strict` exited 1 on three nodes, BDL-UX #192's signature on a branch the
   epic had declared covered. It calls the SAME function `bootstrap_project` calls, and
   `_existing_graph(graph_dir)` finds the root by reading the graph on disk: the one node of
   kind `service` that no `part_of` edge leaves. It attaches every kind, not only the two the
   generated rules require a parent for, because a post-condition that tracked today's rule
   set would go stale the next time `generate_rules` gains a rule. With no single root — an
   import-only run on a virgin project, or a graph with two unparented services — no parent
   is named rather than one guessed.

   **Two nodes never share a `ref_id`, and that is a writer's duty rather than the loader's.**
   The graph identifies a node BY its `ref_id`, so a writer that emits one name twice does not
   write two nodes: it writes one, and the report it prints counts two. On the ordinary
   single-package src-layout — a project called `myapp` holding `src/myapp/` — the root
   service takes its name from the manifest and the package takes its from the directory, and
   those are one string. Measured on the published 4.0.0 wheel: `init --yes --mode bootstrap`
   reported `Graph: 2 nodes` and `beadloom status` then reported `Nodes: 1`. The node dropped
   was the one carrying `source: src/myapp/`, so the package the project is named after was
   absent from every answer the graph gave, and `domain-needs-parent` went inert rather than
   red — a rule cannot fail over a node the graph does not hold (BDL-UX #214). The same shape
   reached `import_docs` through the document's file name: two documents called `setup.md` in
   two directories, or one named after the project, asked for a `ref_id` the graph already
   held.

   `scanner/ref_ids.RefIdAllocator` hands out every `ref_id` both writers use. `take(preferred,
   qualifier=...)` returns *preferred* when it is free — which is every node on every project
   the collision does not touch — then `preferred-qualifier`, then `preferred-qualifier-2` and
   upwards. Callers pass the node's kind as the qualifier, so the second `myapp` is written as
   `myapp-domain` and reads as what it is. WHICH asker keeps the plain name is the caller's
   judgement and not the allocator's: `bootstrap_project` gives the root the project's name
   first, before any cluster asks, because that `ref_id` titles the architecture document and
   is what `generate_rules` names as the parent every domain must have. `import_docs` seeds
   the allocator with the `ref_ids` already on disk (`_existing_graph(...).ref_ids`), because
   it adds to a graph another writer produced; `imported.yml` is not among the files read, so
   a re-import hands out the `ref_ids` it handed out last time.

   A rename reaches the EDGES as well as the node. Three passes used to recompute a cluster's
   `ref_id` from its directory name — the manifest dependency loop, `_quick_import_scan` and
   the top-level attachment loop — and a rename that reached only the node would have traded a
   lost node for an edge naming nothing, which the loader drops just as quietly. All three
   read the `ref_id` the cluster was written under, and `_quick_import_scan` takes that
   mapping as a parameter rather than recomputing it. The attachment loop's old carve-out —
   skip the cluster whose sanitized name equals the project's — is gone with the collision it
   worked around.

   One post-condition, one implementation, since BDL-067 `.21`. Until then the two writers
   carried the same private name in two modules with the same loop body, differing in a
   `str()` call and in their parameter order, and the only thing binding them was a docstring
   naming a symbol `.17` had renamed away. They had already drifted once and been repaired by
   editing both — one covered every kind, the other only `domain` (the review of `.16`, minor
   2; the review of `.20`, major 3). `scanner/parent_edges.py` now holds
   `missing_parent_edges(nodes, root_ref_id, parented)` and `parented_by(edges)`, and both
   writers import them. What stays each writer's own is the one thing that genuinely differs:
   where `parented` comes from. The bootstrap produces the whole graph and reads it off the
   edges it is about to write; the importer adds to a graph and reads it off the one on disk.
   A THIRD writer of nodes is caught rather than repaired afterwards:
   `tests/test_one_parent_post_condition_over_every_writer.py` derives the writers from the
   source — every function that reaches `write_yaml_atomic` and builds a payload holding
   `nodes` — and fails when that set changes.

   ONE POLICY FOR THE READING SIDE TOO, since BDL-067 `.24`.
   `graph_files.each_graph_file(graph_dir, *, also_skip=frozenset())` states the skip
   policy once: a file whose name is not a graph file's is skipped, a file that will not read
   or will not parse is skipped, and a file that parses to anything other than a mapping is
   skipped — so a caller may read `data["nodes"]` without asking again whether it can.
   `rules.yml` belongs to the policy, because a rules file is not a graph file for any reader;
   `also_skip` is the one genuine difference between the callers and is passed at the call
   site, by `doc_classify._existing_graph` alone, naming `imported.yml` because the run that
   asks is about to replace it. There were four bodies with four policies until `.24` —
   `doc_generator._load_graph_from_yaml`, `doc_generator._patch_docs_field`,
   `doc_classify._existing_graph` and `setup._graph_file_of_each_node` — and two carried no
   guard at all. `.21` removed `generate_skeletons`' node-list parameter, so `init
   --bootstrap` began reading the tree through an unguarded one and a hand-edited
   `.beadloom/_graph/legacy.yml` that does not parse reached the adopter as a raw
   `yaml.parser.ParserError` traceback, while the same commit added exactly that guard to two
   of the siblings and listed it as delivered (the review of `.23`, major 3). The mapping
   guard is separate from the parse guard and is needed separately: a graph file holding a
   top-level list parses without complaint and then raises `AttributeError` on `data.get`.
   `tests/test_graph_files_are_read_under_one_policy.py` derives the readers from the source
   — a function that both LISTS a directory and PARSES YAML, by any name the standard library
   or PyYAML offers for either — and fails when a fifth body appears under `onboarding/` or in
   `setup.py`. The detector was widened at BDL-067 `.25`: `.24`'s asked for `glob` with the
   literal `"*.yml"` and for `yaml.safe_load` by name, which is the spelling `each_graph_file`
   happens to use rather than what makes a body a reader, and five bodies that read the
   directory were measured passing it.

   The policy covers the readers `init`'s own modules hold and no others, which is a scope and
   not a claim about the command. `init` still ends in a Python traceback on a graph file it
   cannot handle, and BDL-067 did not close that (BDL-UX #220, open). MEASURED at `.25` over
   `init`'s own eight (entry point x mode) cells crossed with three shapes of a hand-edited
   `.beadloom/_graph/legacy.yml`: 24 runs, of which the 15 that reach the file traceback —
   `--bootstrap`, `--import` and all three wizard modes, on a file that does not parse, on a
   file whose top level is a list, and on a file carrying an unquoted date. Two frames, both
   outside `onboarding`: `application/reindex/indexing.read_declared_docs` and
   `graph/loader.load_graph`. The date shape is the one that shows a parse guard would not be
   enough — every reader `init` owns yields that file happily. `--yes` reaches none of them,
   and not because a guard works: `non_interactive_init` returns `skipped` when `.beadloom/`
   already exists, and `--force` deletes the directory first. `graph/diff.py`,
   `reindex/change_detection.py` and `services/commands/index_ops.py` walk the directory too.
   The measurement is pinned in the same test file, which fails as soon as somebody closes it.

   "No single root" counts DISTINCT ref_ids since BDL-067 `.17`. The candidates were
   collected into a list and counted there, and `bootstrap_project` produces one root under
   two node entries on an ordinary project shape: it writes the root service node under the
   project name and its top-level attachment loop skips the cluster whose sanitized name
   equals that name. A repository named after one of its own source directories therefore
   read as two candidates, the import attached nothing, and `init --yes --mode both` exited 1
   on every run — measured on a project named `core` holding `src/core/` and `src/orders/`
   (the review of `.16`, major 1). The graph identifies a node by its ref_id and the loader
   keeps one node per ref_id, so the population the uniqueness test ranges over is the
   distinct ref_ids.

   An import-only run on a virgin project leaves those domains unparented and is green,
   which rests on one fact and no longer on two: no `rules.yml` is on disk, so `lint --strict`
   evaluates nothing. The second reason — that `--mode import` reached no verdict at all —
   was withdrawn in `.17`. It held only until the next `init` on the same tree, because the
   wizard's re-init does not delete `.beadloom/`, so `imported.yml` survived into a later
   bootstrap that wrote the rule and met the nodes. Every branch of `init` that writes a file
   under `.beadloom/_graph/` now takes the verdict.

5. **`beadloom prime`** (dynamic) — CLI command and MCP tool that queries the DB for current project state: architecture summary, stale doc-code pairs, lint violations, domain list.

6. **One order for all three entry points** (BDL-067 `.18` and `.21`, BDL-UX #216) — `init`
   bootstraps, then imports, then generates the doc skeletons, whether the mode arrived
   through `--yes --mode`, through `--bootstrap` or through the wizard's prompt. `non_interactive_init()` used to generate
   the skeletons inside its bootstrap block and import after them, so under `--mode both` it
   classified the documents it had written seconds earlier. Measured on a project with
   `src/orders/`, `src/catalog/` and one document of the adopter's own: `--yes --mode both`
   imported four documents — `architecture`, `readme`, `readme`, `payments` — where the
   wizard answering `both` imported one. Three of the four are Beadloom's own scaffolding,
   and the two `readme` nodes are a single ref_id, because the importer names a node after
   the file stem and the loader keeps one node per ref_id: that graph had already dropped a
   document it claimed to describe. The defect predates this epic, and `.14` changed its
   character — the parent post-condition gives every imported node a `part_of` edge to the
   root, so the wrong graph became structurally valid and both runs exited 0.

   The ORDER fixes it rather than a filter over the import scan. An exclusion would have to
   name `docs/architecture.md` and `docs/domains/*/README.md`, and those are the ADOPTER's
   documents whenever the adopter wrote them first — `generate_skeletons()` never overwrites
   an existing file — so a filter would drop a real document from the graph and leave the two
   entry points disagreeing about a different population. `generate_skeletons()` reads every
   graph file on disk: rendering `docs/architecture.md` from the bootstrap's nodes alone
   produced a whole-tree document describing part of the tree, which is the same divergence
   one file further on.

   `.18` closed that between `--yes` and the wizard by changing one call. There are three
   entry points, and `--bootstrap` still passed its node list: on a tree carrying a graph
   file an earlier run had left, `init --bootstrap` and the wizard answering `bootstrap`
   left different trees — only the wizard wrote `docs/domains/ledger/README.md`, only the
   wizard's `docs/architecture.md` named `ledger`, and only the wizard's run patched that
   node's `docs:` field back into the file holding it (the review of `.20`, major 1).
   BDL-067 `.21` closed it by REMOVING the parameter rather than by editing the third call
   site: `generate_skeletons(project_root)` takes the project root and nothing else, so a
   document about the whole tree cannot be handed part of the tree by any caller, including
   one written later. That is an API change for anyone importing
   `beadloom.onboarding.generate_skeletons`.

1. **A path the render broke in half is a path nobody can copy.** The wizard's `edit` answer
   names the graph file to open, and `rich` hard-wraps at the console width — 80 when the
   output is not a terminal — inserting a real newline wherever the line runs out, token or
   no token. Whether that lands inside `.beadloom/_graph/services.yml` depends on how long
   the project's own path happens to be, so the assertion over it was green on macOS for
   nine consecutive runs and red on all six CI legs, whose temporary prefix is 68 characters
   and leaves exactly 12 before the break. The message now prints with `soft_wrap`, so the
   emitted text carries no inserted newline and the terminal folds it visually instead;
   `test_the_path_it_names_survives_the_render_whole` asserts the tail contiguously, which
   is the only form of the claim a wrap cannot satisfy by accident.

## What bootstrap reads per stack

BDL-076 B5–B7 and R2 measured `init` on one small project per claimed stack
(`tests/fixtures/site/`) and fixed what it drew. A cluster is a folder two levels below a source
directory unless a stack's layout says otherwise:

| Stack | Read from | Nodes | Scan paths | Edges in the quick scan |
|-------|-----------|-------|------------|-------------------------|
| Python, JS/TS, Rust and the rest | the folder tree | the folder clusters | the source directories | imports through the scan paths, relative JS/TS specifiers by file |
| Go | the folder tree, `go.mod`, `go.work` | the folder clusters | the source directories (`cmd`, `internal`, ...) | through the governing `go.mod` (`graph/go_modules.py`); the standard library and other modules draw none |
| Java, Kotlin | `scanner/jvm_layout.py`: every folder holding `src/<set>/<java\|kotlin>/` with a `.java` or `.kt` file | in the root module, the subpackages of the common base package, with their own subpackages as children; a module below the root is one cluster named by its path, with its top-level packages as children | the production roots, `src/<set>/<java\|kotlin>/`, and any other code folder in a module's folder | through the packages the files declare (`graph/jvm_packages.py`), so Kotlin's layout that omits the root package from the folders resolves; a package declared in several folders reaches the one holding the imported class, and draws no edge when different clusters hold the folders it reaches |
| Swift | `scanner/swift_layout.py`: every `Package.swift`, read as text | a library, executable, macro or plugin target whose folder holds `.swift`; a package below the root is one cluster with its targets as children | the target folders, and any other code folder in a package's folder | through the target the manifest declares |

**Which files the folder tree reads as code** is the index's one list,
`infrastructure/scan_paths.CODE_EXTENSIONS`, less `.swift`, which `init` reads through
`Package.swift` only. `scanner/constants._CODE_EXTENSIONS` is that set, and
`_READ_THROUGH_A_MANIFEST` names the Swift it leaves out; every walk of the scanner
(`scan_project`, the clustering, `unclaimed_code`, the FSD and Expo readers) reads it. Until
BDL-UX #376 the scanner kept a list of its own, which had `.rb` and lacked `.mjs`, `.cjs`,
`.kts` and the C family. A folder holding only ES modules or C code was then no source folder
to `init`, although the index reads both, and a folder holding only Ruby was one, although the
index reads no Ruby. Measured with `scan_project` on this repository's tree at `812ca26d`:
588 files (`.js` 172, `.py` 389, `.vue` 27) before and 592 after, the four `.mjs` files of
`src/beadloom/site_scaffold/` added. The bootstrapped graph differs in one line: the
`site_scaffold` summary counts symbols over the first 20 files of its cluster, which now open
with `.vitepress/*.mjs`, and reads `82 fns` where it read `104 fns`. The monorepo fixture
(22 files, `.py` and `.ts`) bootstraps the same graph before and after.

A test source set (`test`, `integrationTest`, `testFixtures`, `androidTest`, `it`) and a Swift
test target are never nodes and never scan paths: each is written into `tests.mirrors`, to the
production root or target it tests, and a written `mirrors` replaces the default trees. A
project whose languages include `.py` gets `tests.flat_tests: true` beside them (BDL-078). Each
layout reports the folders it `claimed`; `project_scan.unclaimed_code()` keeps every other
folder with code, so a Python or TypeScript service beside a JVM module or a Swift package keeps
its node, and `_cluster_with_children(claimed=...)` leaves claimed folders to their layout.

Since `beadloom-ujzb.24` (re-review finding m3) the scan paths leave out only the folders a
layout READS: `JvmLayout.read_folders` (each module's `src`) and `SwiftLayout.read_folders`
(each target's folder). Code elsewhere in a module's folder (`backend/scripts` beside
`backend/src`) is a scan path, and its files belong to the module's node, the deepest node whose
folder holds them. `bootstrap_project()` returns that as `beside_modules`, a
`CodeBesideModules(scanned, unread)`, and `init` prints its sentences:

```text
Also scanned: backend/scripts - code in a module's folder outside its source roots; its files belong to that module's node
Not read: services/run.py - a code file lying directly in a folder that holds a module; a scan path is a folder, and that one would scan the module's test tree too, so move the file into a folder of its own to have it read
```

With several unread files the second line counts them and names the first five. Both lines are
printed by `init --yes`, `init --bootstrap` and the wizard, and neither is printed when there is
nothing to say.

Not read, and said or known:

- **An Xcode project.** Its targets list their files in `project.pbxproj`, not by folder, so a
  folder node would carry no edge by construction. `swift_layout.unread_swift()` counts the
  `.swift` files outside every manifest target and the `.xcodeproj`/`.xcworkspace` found, and
  `init` prints `Not read: N .swift files outside any Package.swift target (Xcode: X.xcodeproj)`.
- **Gradle `sourceSets` with custom `srcDirs`, and Maven's `<sourceDirectory>`.** Modules are
  found by walking for the standard `src/<set>/<language>/` layout; no build file is parsed, so a
  project name is not taken from `artifactId` or `rootProject.name` either.
- **A code file lying directly beside a claimed module** (`services/x.py` next to
  `services/billing/` holding `src/main/java/`) is in a cluster and in no scan path, and `init`
  names it on its `Not read:` line.
- **A portal written below a top-level folder** (`docs site --out a/b`) is not recognised as
  the portal, so it is scanned like the project's code.
- **A flat Python `tests/test_*.py`** binds after `init` since BDL-078 (`beadloom-76mk`):
  `bootstrap_project` writes `tests: {flat_tests: true}` for a project whose languages include
  `.py`, and such a test binds to the node owning the module its name names, else to the one
  node its imports reach. A flat test that names no single module and imports into no single
  node stays unplaced, and `init` names it below its `Tests:` line. An adopter who ran `init`
  before this version adds the key or re-runs `init`.

## A Feature-Sliced frontend, Expo modules and Expo Router (BDL-080 S3)

### The `fsd` preset

`presets.detect_preset()` tries the `fsd` preset before every other one, the mobile short-circuit
to `monolith` included. A React Native project in the FSD layout is mobile and layered at once,
and read as a monolith its layers became domains and its slices their children, with no layer
rule to judge them. A project is FSD when both hold (`_is_fsd_frontend`):

- **the folders**: at least three of the six layers, `app`, `pages`, `widgets`, `features`,
  `entities`, `shared` (`FSD_LAYERS`), are folders under `src/` or at the project root;
  `presets.fsd_root()` reads `src/` first and returns the folder holding them (`""` for the
  root), else `None`;
- **a frontend** (BDL-080 S3f): a layer folder holds a `.js`, `.jsx`, `.ts`, `.tsx`, `.mjs`,
  `.cjs` or `.vue` file of the project's own (not under `node_modules`, `dist`, `build` or
  `vendor`), or a `package.json` sits at the project root or in the FSD root.

The second condition came from the S3 review: by folder names alone, a Python tree with
`src/app`, `src/entities`, `src/shared` and `src/infrastructure` was read as FSD, given a
frontend's rules and lost a node. That tree is `monolith` again. The same Python tree beside a
tooling `package.json` (husky, for one) is still FSD by this rule; that residual is the owner's
to rule on. `init --preset fsd` selects the preset by hand.

### What `init` writes for an FSD tree

`scanner/fsd_layout.py` (`read_fsd_layout()` -> `FsdLayout`, `fsd_nodes()` -> `FsdGraph`) reads
the tree slice by slice. Every node it writes is a `component` with one tag:

| Folder | Node | Tag | `part_of` |
|--------|------|-----|-----------|
| a slice of `pages`, `widgets`, `features` or `entities` holding code | `<layer>-<slice>` | `fsd-<layer>` | the root service |
| a slice inside a slice group (see below) | `<layer>-<group>-<slice>`, one name more per group inside a group | `fsd-<layer>` | the root service |
| `app/`, `shared/` | a container named `app` / `shared` | `fsd-app` / `fsd-shared` | the root service |
| a segment of `app/` or `shared/` holding code | `<layer>-<segment>` | `fsd-app` / `fsd-shared` | its container |
| a folder beside the layers holding code (`components`, `hooks`, `stores`, ...) | the folder's name | `fsd-legacy` | the root service |
| Expo Router's `app/` at the project root (see below) | `app-routes` | `fsd-app` | the `app` container, else the root |

A layer folder is no node: a node per layer would be a tagged container holding every slice in
it, and the layer rule reads two ends inside one tagged container as internal, so two widgets
importing each other would pass. Legacy folders are nodes because a graph that omits half the
code says by omission that it is not there; they stand outside every FSD rule. What the layout
claims (`FsdLayout.claimed`: the whole `src/` and the routes folder when the layers are under
`src/`, else the layer and legacy folders at the root) leaves the directory clustering.

**Slices and slice groups** (BDL-082 S2a, RFC D2, the owner's ruling of 2026-10-13). A folder
of a sliced layer is a slice when it holds a standard segment (`ui`, `model`, `api`, `lib`,
`config`: `DEFAULT_SLICE_SEGMENTS`) or an `index` code file at its top. A folder holding neither
is a group when it has no code file at its top and a slice below it, at any depth, or when it
has code at its top and a folder in it holds a standard segment; otherwise it is one slice. The
`index` is read by `graph.rules.is_index_file`, the public-API rule's own reader, over the same
extensions (`.ts .tsx .js .jsx .mjs .cjs .vue`), so `init` and `fsd-public-api` agree on which
folders have a public API. A group has no node. Each folder in it is read the same way in turn,
and each slice is named by the whole path (`features/auth/login` → `features-auth-login`;
`features/account/settings/profile` → `features-account-settings-profile`), so `register`
importing `login` is a crossing between two slices of one layer. A linked folder is not looked
into. Measured on 2026-10-13 by `beadloom-us5r.5`: the specification's group
`features/auth/{helpers.ts, login/{index, ui/}, register/{index, ui/}}` gives
`features-auth-login` and `features-auth-register`, with `register → login` one `fsd-layers`
error and `helpers.ts` one group-top `fsd-slice-shape` warning. A slice not yet split into
segments, `features/checkout/{Checkout.vue, store.ts, store2.ts, components/Total.vue,
components/Summary/{index.ts, Summary.vue}}`, stays one node, `features-checkout`, holding its
6 files. The code at a group's top belongs to no node, and the shape rule reports it.

**No import edge is frozen into the YAML.** On an FSD tree `bootstrap_project()` skips the quick
import scan, and the first reindex derives every `depends_on` edge from the code through tsconfig
`paths` and `imports.aliases:`. Measured by S3c on its synthetic tree: with scan edges written,
a cross-import removed from the code kept `fsd-layers` red, because the YAML edge was declared;
the reindex derived the same 17 of 17 edges.

**The rules it writes** (`rules_gen.generate_fsd_rules(frontend, rules_path)`, as commented text
through `write_text_atomic`; the count it returns is read back from that text). Eight rules
since BDL-082 S2a, where 9.0.0 wrote nine, each with the owner's reason in a comment beside it.
The file's header lists the 17 rules `@feature-sliced/steiger-plugin` 0.8.0 turns on in its
`recommended` set (`rules_gen.STEIGER_RECOMMENDED`), one line each with what it reports and the
rule here that judges the same thing, and it states the slice and group rule above:

| Rule | Type | Severity | What it judges |
|------|------|----------|----------------|
| `fsd-layers` | `layers`, titled `FSD architecture`, `scope:` the root service, `allow_skip: true`, `edge_kind: depends_on` | error | the six `fsd-<layer>` tags, top-down; an `@x` edge between two entities is no crossing |
| `fsd-public-api` | `slice_public_api`, tags `fsd-pages fsd-widgets fsd-features fsd-entities fsd-shared fsd-app` | error | an import into a slice or a segment from outside it lands on its `index` |
| `fsd-slice-shape` | `slice_shape`, the four sliced layers' tags, `segments: [ui, model, lib, api, config]`, `discouraged:` the 69 names of `DEFAULT_DISCOURAGED_SEGMENTS` | warn | a slice's top holds segments named by purpose and its `index`; a group's top holds no code |
| `fsd-cohesion-<layer>` (five) | `check`, `for: {kind: component, tag: fsd-<layer>}`, `max_symbols` | warn | widgets 80 symbols; `app`, `features`, `entities` and `shared` 60 (`FSD_COHESION_LIMITS`) |

No cohesion check is written for `pages`: FSD 2.1 is pages-first ("There's no limit to how much
code you can place in a page slice as long as your team still finds it easy to navigate"). An
existing `rules.yml` is never rewritten, so a project initialised by 9.0.0 keeps its
`fsd-cohesion-pages` until its owner removes it.

**Steiger's script** (`scanner/steiger_script.py`, `ensure_steiger_script(project_root,
fsd_root)` -> `SteigerScript`). `init` writes `"lint:fsd": "steiger ./<fsd root>"` (`steiger .`
for layers at the root) into `package.json`, unless a script is already named `lint:fsd` or runs
`steiger`, and prints one line. On the `rn-fsd` fixture it prints:

```text
Steiger: wrote the script 'lint:fsd' ('steiger ./src') into package.json, the file-level half of the FSD rules; install it with `npm install -D steiger @feature-sliced/steiger-plugin` and add a steiger.config.js with the plugin's recommended set
```

The file keeps its key order and the indentation of its second line (two spaces for a one-line
file), so the diff is the one script: measured by S3f on a tab-indented `package.json`,
`git diff --numstat` went from 13 insertions and 12 deletions to 2 and 1. It is written whole
through `write_text_atomic` and keeps its permission bits. A `package.json` that is not a JSON
object, or whose `scripts` is not an object, is left alone and the line says why.

**The aliases** (`scanner/alias_scan.py`, `scan_bundler_aliases(project_root)` -> `AliasScan`;
BDL-080 S3a). On every project, FSD or not, `init` reads the text of `babel.config.{js,cjs,mjs,json}`,
`.babelrc` and `vite.config.*` at the root, in that order, without running them. In an
`alias: { ... }` object it reads each entry whose key is a quoted string or a bare name; in an
`alias: [ ... ]` array, each `{ find, replacement }` whose `find` is a string. The folder is
built from the value's string literals in order (`path.resolve(__dirname, 'src', 'shared')` is
`src/shared`). A regular-expression alias, a value with no string literal and a folder outside
the project are named and not written. The usable aliases go under `imports.aliases:` in
`.beadloom/config.yml`, and `init` prints a line for the user to confirm them. On the `rn-fsd`
fixture it prints:

```text
Import aliases: 2 read from babel.config.js by a text scan, not by running it (@ -> src, @modules -> modules); written under imports.aliases: in .beadloom/config.yml - confirm them
```

**Its verdict names the code.** `init` lints the graph it wrote. When every error-severity
finding is a `layers`, `slice_public_api` or `slice_shape` finding, the code fails the rules,
not the scaffold, and `init` prints `Error: your code does not pass the rules this command wrote
alongside it.`, one line per finding, and that each line is a finding about the project, not a
defect in the scaffold. The exit code stays 1, what the Gate's lint step says, so a scripted
`init && ci` stops. Measured on 2026-10-13 on a copy of the `vue-fsd` fixture (21 nodes):
`init --yes` exits 1 with 3 errors, naming the cross-import from `features-apply-coupon`, the
crossing inside the group `features/payment` from `features-payment-pay-button`, and the deep
import at `src/widgets/product-grid/ui/ProductGrid.vue:3`. On a copy of `rn-fsd` (19 nodes) it
exits 0.

**The code it could not read** (BDL-082 S2a, `beadloom-us5r.2`). After its `Index:` line
`init` prints one line per language whose files the index holds and no installed parser reads,
most files first:

```text
8 TypeScript files, no parser installed — install with: uv tool install "beadloom[languages]"
```

The line is read from the index `init` has just written (`application.reindex.read_unread_code`),
and `_root._echo_unread_code` returns whether it printed, so `init --bootstrap` skips the older
`No parser available` warning where the line already named the files. No exit code moves on
it. `--yes` and `--bootstrap` print it whenever the index holds such files. The wizard prints
it when its own run re-indexed; answered `cancel` at the graph review, it re-indexes before its
verdict and prints no line (BDL-UX #324).

### Expo modules

`scanner/expo_layout.py` (`read_expo_layout()` -> `ExpoLayout`, `expo_nodes()` -> `ExpoGraph`;
BDL-080 S3b) reads every folder below the root that holds `expo-module.config.json`, on every
preset, outside an FSD root and a generated portal. Each is written as:

- component `<name>` (source the module folder, `part_of` the root service), whose own code is
  everything outside its two native folders;
- component `<name>-ios` when `ios/` holds `.swift`, `.m` or `.mm` code, and `<name>-android`
  when `android/` holds `.kt` or `.java` code (`Pods`, `build`, `.gradle` and `.cxx` skipped),
  each `part_of` its module.

The module folders leave the directory clustering and the JVM walk
(`jvm_layout.read_jvm_layout(project_root, *, skip=...)`), and Swift in them is not reported as
unread (`swift_layout.unread_swift(project_root, layout, *, read=...)`). Before S3b the JVM walk
took `android/` as a Gradle module with a node per package, part of the root, and the Swift in
`ios/` was in no node. Each module folder becomes a scan path, and the native suffixes join
`languages`. No `uses` edge is written into the YAML: the reindex derives one from the module to
each part its config links (see the
[import-resolver SPEC](../../../graph/features/import-resolver/SPEC.md#expo-module-bridges)).
`bootstrap_project()` returns the layout as `expo_modules`; `init` prints nothing about it.

Not read: a repository that is itself one Expo module (its config at the root), and native code
an `apple.podspecPath` or `android.path` moves out of the two folders.

### Expo Router

An Expo app in the FSD layout keeps its routes in `app/` at the project root, beside `src/`, and
FSD's guidance for Expo Router reads that folder as the top layer. `scanner/expo_router.py`
(`expo_router_routes(project_root)`; BDL-080 S3e) finds the routes folder **by the
dependency**: `package.json`'s `dependencies` name `expo-router` and `app/` is a folder at the
root. A file test such as `app/_layout.*` would miss a routes folder holding only `index.tsx`,
because the router makes the root layout optional, and would read a name other tools may use.
`devDependencies` are not read, because the router runs in the shipped app.

When the FSD layers are under `src/`, `fsd_layout` writes the routes folder as ONE node,
`app-routes` (source `app/`, tag `fsd-app`, `part_of` the `app` container, else the root), and
`FsdLayout.routes` names it. With the layers at the root, `app/` is the `app` layer itself and
no routes node is written. One node, not one per route: routes as nodes is `beadloom-mnuu`, after
this epic. Before S3e the clustering made a node of each route folder (`app/trail/` as `trail`,
outside every layer) and left `app/_layout.tsx` to the root. Measured on the `rn-fsd` fixture:
`fsd-layers` judged 12 of 15 `depends_on` edges before and 15 of 17 after.

Not read: the `root` option of the `expo-router` config plugin, and `src/app/` as the routes
folder, which in an FSD project is the `app` layer.

### The project name of `init --project .`

`project_scan._detect_project_name` resolves the path before taking the folder's name (BDL-080
S3e, BDL-UX #313). `init --project .` used to name the root service `''` whenever no
`pyproject.toml`, `package.json`, `go.mod` or `Cargo.toml` named the project. Measured on a copy
of the Java fixture: `init` exited 1 with two `domain-needs-parent` findings before the fix and 0
after, with the root named after the folder; S3T saw the same exit on the Kotlin and Swift
fixtures.

Since BDL-083 S2c the manifest half is `project_scan.manifest_project_name`, which returns the
name with the manifest's file name and no directory fallback. The composition of `CLAUDE.md`
reads it through `project_name.composition_project_name`, because a composition that takes the
directory's name differs between the main checkout, a `git worktree` and a clean room of the
same files (BDL-UX #334). `init` and `prime` keep the fallback. A `package.json` that cannot
be read or is not UTF-8 now names nothing and the next manifest is read; before, the read
raised `UnicodeDecodeError` out of `init`.

`manifest_project_name` reads the name from the manifest's project table only. In a
`pyproject.toml` that is `[project]`, then `[tool.poetry]` where `[project]` declares no
name, the order `_PYPROJECT_TABLES` gives the version reader. In a `Cargo.toml` it is
`[package]`. Each table is read through `project_facts._table_body`, the table reader of
BDL-UX #480, so the table ends at the next table header or array of tables and its comments
are removed. The file is decoded as `utf-8-sig`, as the readers of `project_facts` decode a
manifest, so a byte-order mark does not hide a `[project]` on the first line. A `go.mod`
names the project by its `module` line and a `package.json` by its top-level `name` key, as
before. A manifest whose project table declares no name names nothing, and the next manifest
is read, then the directory, exactly as when the file held no `name =` line at all.

Until BDL-UX #482 (`beadloom-v3os`) the first `name =` line of the file was taken, whichever
table held it. The name reaches the heading of the first composition of `CLAUDE.md`
(`setup-agentic-flow`), the root service `init --bootstrap` writes and the `# Project:` line
of `prime`. Measured on 2026-10-28 at `36b07a02` and with the change applied, one minimal
manifest each, the reader's answer:

| Manifest | Before | After |
|----------|--------|-------|
| `[tool.custom]` `name` before `[project]` `name = "real"` (the measured case) | `not-the-project` | `real` |
| `[[bin]]` `name` before `[package]` `name = "real"` (the measured case) | `tool` | `real` |
| `[[tool.mypy.overrides]]` `name` before `[project]` | the override's name | `real` |
| `[tool.poetry]` `name` before `[project]` `name` | Poetry's name | `[project]`'s |
| `[tool.poetry.group.dev.dependencies]` `name` before `[tool.poetry]` | the group's key | Poetry's name |
| `[package.metadata.docs]` `name` before `[package]` | `meta` | `real` |
| an indented `[project]` after a named `[tool.custom]` | `not-the-project` | `real` |
| `[project]  # comment` after a named `[tool.custom]` | `not-the-project` | `real` |
| CRLF line endings, single quotes, each after a named `[tool.custom]` | `not-the-project` | `real` |
| a `name = "fake"` line inside a multi-line string of a table before `[project]` | `fake` | `real` |
| `[project]` without a name beside a named `[tool.other]` | `not-the-project` | none: the directory |
| `[project]` without a name, a named `[tool.other]` and a `package.json` | `not-the-project` | the `package.json` name |
| no project table, a named `[tool.custom]` | `not-the-project` | none: the directory |
| a virtual Cargo workspace with a named `[workspace.metadata.x]` | `not-the-project` | none: the directory |
| `[project]` or `[package]` alone; either followed by a named table, a sub-table or `[[bin]]`; `[tool.poetry]` alone or after a `[project]` without a name; dependency sub-tables around `[package]`; a byte-order mark before `[project]` | the table's name | the same |
| `go.mod` `module` line, indented or not | its last segment | the same |
| `package.json` with a nested `"name"` in `"author"` or `"repository"` first | the top-level name | the same |
| `package.json` with a nested `"name"` only, a byte-order-marked `package.json`, no manifest, no `name` anywhere | none: the directory | the same |

The CLAUDE.md heading, the root `init` wrote and the line `prime` printed carried the reader's
answer in every row, before and after, and every command exited 0. Two cases keep their
answer and are open: a `name = "..."` line inside a multi-line string of `[project]` itself
is still read, because the key reader matches a line rather than a key outside strings, and
a `pyproject.toml` or `Cargo.toml` that is not UTF-8 still raises `UnicodeDecodeError`, which
is BDL-UX #483.
The population is held by
`tests/unit/onboarding/scanner/test_the_project_name_is_read_from_the_project_table.py`, and
the heading and the root by
`tests/acceptance/onboarding/agent-prime/the_project_name_is_read_from_the_project_table.feature`.

### Tests

Unit: `tests/unit/onboarding/test_an_fsd_project_is_detected_before_every_other_preset.py`,
`tests/unit/onboarding/scanner/test_an_fsd_layout_is_read_slice_by_slice.py`,
`tests/unit/onboarding/scanner/test_an_fsd_layout_reads_slice_groups.py`,
`tests/unit/onboarding/scanner/test_init_and_the_public_api_rule_read_one_index.py`,
`tests/unit/onboarding/scanner/test_init_writes_the_fsd_rules.py`,
`tests/unit/onboarding/scanner/test_init_gives_a_frontend_its_steiger_script.py`,
`tests/unit/onboarding/scanner/test_alias_scan.py`,
`tests/unit/onboarding/scanner/test_expo_layout.py`,
`tests/unit/onboarding/scanner/test_expo_router.py`,
`tests/unit/onboarding/scanner/test_init_scans_the_extensions_the_index_reads.py`. Integration:
`tests/integration/onboarding/scanner/test_init_writes_the_aliases_a_bundler_declares.py`,
`tests/integration/onboarding/scanner/test_lint_judges_an_fsd_projects_layers_straight_after_init.py`,
`tests/integration/onboarding/scanner/test_init_names_the_root_after_a_relative_project_path.py`,
`tests/integration/onboarding/scanner/test_init_writes_the_rules_the_specifications_examples_need.py`,
`tests/integration/services/commands/setup/test_the_init_wizard_names_the_code_it_could_not_read.py`.
Acceptance, under `tests/acceptance/onboarding/agent-prime/`:
`init_on_a_feature_sliced_frontend.feature`, `init_on_an_app_with_expo_modules.feature`,
`init_on_an_fsd_app_with_expo_router.feature`,
`init_reads_layer_named_folders_as_fsd_only_on_a_frontend.feature`,
`init_keeps_a_frontends_package_json_as_it_was_written.feature`,
`init_reads_slice_groups_and_pages_first.feature`,
`init_scans_the_files_the_index_reads.feature`.

## API

### `prime_context(project_root, *, fmt="markdown")`

Returns compact project context. Static layer (config, rules, AGENTS.md) always available. Dynamic layer (DB queries) degrades gracefully without DB.

- `fmt="markdown"` — human-readable output (~1000-1500 tokens)
- **The finding lists are bounded** (`MAX_LISTED_FINDINGS = 10`, BDL-061 S4). `prime` used to
  print one line per stale pair and per lint violation with no limit, which kept its size promise
  only while the lists were empty: opting this repository into `scenario-coverage` (68 findings)
  grew the output from 2.6 KB to 13.1 KB — five times the budget, in the artifact whose whole
  job is to fit in one. The **count is never truncated**, only the list, and the cut says how
  many are hidden and which command shows them (`beadloom lint` / `beadloom sync-check`)
- **The stale list counts and names PAIRS** (BDL-069 `beadloom-yn6i`). A pair is a document
  AND a code file, so three code files of one package give three stale pairs over one
  document. The health line reads `N stale pair(s)`, the section is `## Stale Pairs`, and each
  line is `- <doc> <-> <code> (<ref_id>)`, the pair as `sync-check`'s text renders it. Measured
  before the change on a repository with one README over three stale pairs: `Health: 3 stale
  docs` above three identical lines naming the README alone. The cut note says `stale pair(s)`
  for the same reason. `fmt="json"` is unchanged: `health.stale_docs` already carried
  `doc_path`, `code_path` and `ref_id` per pair. Since `beadloom-r9t5` (BDL-UX #362, the
  owner's ruling of 2026-10-20) the health line reads `N recorded stale pair(s)` and the cut
  note `recorded stale pair(s)`: the pairs are read from the index, so the number is the
  verdict the last `sync-check` recorded there
- **The health line states what the violation count was taken over** (BDL-070 A4). `N lint
  violations` says the same words whether the layer rule judged 357 of 365 live `depends_on`
  edges or all 365, so the line carries a clause per declared layer rule:
  `Health: 0 stale pair(s), 55 lint violations, architecture-layers judged 357 of 365 live
  depends_on edge(s) | Last reindex: …`, printed on this repository on 2026-09-13. The wording is
  `graph/rules/layer_reach.py::population_phrase`, shared with the Gate line and the four
  `lint` renderings, so one fact has one form. It is one clause per RULE and not per finding,
  so the bounded list above can grow without it growing; a project that declares no layer rule
  gets no clause. `fmt="json"` carries the same list under `health.layer_populations`. Both
  facts come from ONE `lint` run, held together on `prime.LintSnapshot`: reading them
  separately would lint twice, and a count and a denominator taken over two different indexes
  are worse than neither
- `fmt="json"` — structured dict for programmatic use

### `setup_rules_auto(project_root)`

Legacy Python helper for unbound fixtures. It uses markers to create or update
Beadloom pointers in `.cursorrules`, `.windsurfrules` and `.clinerules`, returning the
affected filenames. With a workflow declaration it returns `[]`. Neither bootstrap
nor configuration repair calls this helper.

### `generate_agents_md(project_root)`

Writes the guide with the rules from `rules.yml` and returns its path. On regeneration
it keeps text between `<!-- beadloom:custom-start -->` and `<!-- beadloom:custom-end -->`.
For older files it falls back to the legacy instruction comment or the `## Custom`
heading. Review and preserve additions outside the block before regenerating.
`beadloom prime --update` explicitly regenerates the guide. The more limited
[`config-check --fix`](../config-check/SPEC.md) creates it only when absent.

Each injected rule is labelled by `scanner/rules_gen._detect_rule_type()`, which reads the
authoring keys from `graph.rules.loader.AUTHORING_KEYS` rather than from a copy of its own
(BDL-073 B3), so every key the loader accepts has a label and the word `unknown` is left for a
rule that names none. `check` is labelled `cardinality` and `forbid` `forbid_edge`; every other
key is its own label. A rule naming two keys, which the loader rejects, is labelled by the first
one its author wrote.

### `refresh_claude_md(project_root, *, dry_run=False)`

This Python API and the region renderers below explain how earlier installations
produced their client files. Historical measurements refer to the retired
`setup-rules` and `setup-agentic-flow` commands. The installed CLI offers neither.

The helper regenerates the managed regions of `.claude/CLAUDE.md` between
`<!-- beadloom:auto-start SECTION -->` / `<!-- beadloom:auto-end -->` markers and
returns the names of the regions whose content changed. Three regions are
rendered:

- **`project-info`** — stack, dependencies, tests, linter, typing, packages and
  version, every one of them read from **the target project's** own manifest,
  tree and `flow.yml`. A fact that cannot be read is **omitted**, never
  substituted, and a section with nothing to say prints what it looked for
  rather than nothing at all.

  This sentence was already in this SPEC while the code did otherwise, which is
  worth stating plainly. Until BDL-UX #183 the version bullet was
  `application.doctor.get_actual_version()` — **Beadloom's** `__version__`,
  correct about Beadloom (BDL-UX #92) and false for every adopter — the
  architecture line said `DDD packages` whatever the project declared, the stack
  line matched the project's manifest against Beadloom's own dependency names
  (`sqlite`, `click`, `rich`, `tree-sitter`) and stated our Python floor as
  theirs, and the package scan fell back to looking for `src/beadloom/` inside
  the adopter's tree. Each read correct on this repository by coincidence.
  :mod:`beadloom.onboarding.scanner.project_facts` now owns every one of those
  reads, and `tests/support/adopter_project.py` renders non-Beadloom fixtures so a
  coincidence cannot pass for a measurement again.

  The tests, linter and type-checking lines are written for a tool the project declares by
  name. `- **Tests:**` names each framework on the list of test tools Beadloom knows (the
  `known_test_tools` section below) that is one of the names
  `declared_dependency_names(root)` returns, in the list's order and joined by
  `, `, each followed by ` + ` and each of its plugins the project declares:
  `- **Tests:** pytest + pytest-cov` for `pytest` and `pytest-cov`, `- **Tests:** jest` for
  `jest`. A plugin whose framework is not declared writes nothing, and no known framework
  writes no tests line. `- **Linter/formatter:** ruff` is written for `ruff`, and
  `- **Type checking:** mypy` for `mypy`, each with the qualifier described below. A name is
  compared as PEP 503 compares Python distribution names: neither case nor a run of `-`, `_`
  and `.` tells two names apart. `declared_dependency_names` is the reader doctor's
  test-framework sub-check reads the `**Tests:**` line against, and the list of known test
  tools is the one that sub-check reads, so the line the renderer writes names a test tool
  doctor finds declared and reads `OK`. Until BDL-UX #476 (`beadloom-cjwe`) the tool's name was looked for as a
  substring of the manifests' concatenated text, so a comment, another package's name, a
  module `go.mod` excludes and a `[tool.<name>]` configuration table each wrote the line.
  Measured on 2026-10-27 at `91843ae1` over the monorepo fixture with a `go.mod` that
  requires `example.com/real` and excludes `example.com/pytest-shim` in an `exclude (`
  block, with `stack: [typescript]`, `setup-rules --refresh` wrote `- **Stack:** TypeScript`
  and `- **Tests:** pytest`, and doctor over the refreshed file read
  `[warn] Test framework claim names nothing this project declares: pytest (declared: real)`
  and closed on `15 check(s): 0 error(s), 1 warning(s), 0 info`. With the change applied on
  `91843ae1` the refresh writes `- **Stack:** TypeScript` alone and doctor closes on
  `14 check(s) clean`. A `pyproject.toml` declaring `click`, with `pytest` only in a comment,
  moved the same way: the region lost its `- **Tests:** pytest` line and doctor its warning.

  Each tool line was measured the same day, before and after the change, with a minimal
  manifest of each format the renderer reads: `pyproject.toml` with a `[project]` table and
  with Poetry's tables, `package.json`, `Cargo.toml`, `go.mod`, a `Gemfile`, `build.gradle`
  and `pom.xml`.

  - A manifest declaring the tool writes the line it wrote before, byte for byte. Over the
    monorepo fixture with a `pyproject.toml` declaring `pytest>=8` at `1.2.3` and
    `stack: [python]`, the refresh writes `- **Stack:** Python — pytest`,
    `- **Tests:** pytest` and `- **Current version:** 1.2.3` before and after, and without a
    manifest or a `flow.yml` it writes the same fallback sentence. This repository's own
    region is unchanged too.
  - The tool's name only in a comment, or only in npm's `"//"` comment key of a
    `package.json`, wrote the line and writes none.
  - The tool's name inside another name (`pytest-shim`, `ruff-lsp`, `mypy-extensions`)
    wrote the line and writes none.
  - `pytest-cov` alone wrote `- **Tests:** pytest + pytest-cov` and writes no tests line.
    The plugin requires `pytest` itself, which makes `pytest` the plugin's dependency rather
    than one the project declares, and the line states which tool the project tests with.
  - A `[tool.pytest.ini_options]`, `[tool.ruff]` or `[tool.mypy]` table in a
    `pyproject.toml` that does not declare the tool wrote the line and writes none: a
    table configures a tool the project may install some other way, and declares nothing.
  - A manifest Beadloom cannot read contributes no name. A `package.json` that does not parse
    wrote every line its text named, and writes none. A manifest that is not UTF-8 wrote
    none and writes none. A manifest read beside it still writes its own lines.
  - No manifest writes no tool line, before and after.
  - `PyTest` and `pytest_cov` are the distributions `pytest` and `pytest-cov`. Beside each
    other they wrote `- **Tests:** pytest` and write `- **Tests:** pytest + pytest-cov`.

  What follows `ruff` and `mypy` is read from how the project configures the tool, through
  `scanner/tool_configuration.py`, and a word that is not read is dropped. ruff's modes are
  written in parentheses, `lint` before `format`: `ruff (lint)`, `ruff (format)` or
  `ruff (lint + format)`, and `ruff` alone when no mode is read. mypy is followed by `--strict`
  when the project sets it, and stands alone otherwise. Two sources are read:

  - **The configuration file the tool reads, in the tool's own lookup order.** mypy takes the
    first of `mypy.ini`, `.mypy.ini`, a `pyproject.toml` holding `[tool.mypy]` (or a table or
    an overrides array below it) and a `setup.cfg` holding `[mypy]`, passes over an INI file
    that does not parse, and reads its global `strict` as mypy converts a boolean (`true`,
    `"True"`, `yes`, `1`, `on`). ruff takes the first of `.ruff.toml`, `ruff.toml` and a
    `pyproject.toml` holding `[tool.ruff]`. `lint` is read from a `lint` section (a
    `[tool.ruff.lint]` table, a table below it, a dotted `lint.` key or an inline `lint`
    table, and `[lint]` in `ruff.toml`) and from the top-level rule settings ruff kept from
    before that section (`select`, `extend-select`, `ignore`, `extend-ignore`,
    `per-file-ignores`, `extend-per-file-ignores`). `format` is read from a `format`
    section in the same forms. A file later in the order is not read once an earlier one is
    the tool's, because the tool does not read it either.
  - **A hook in `.pre-commit-config.yaml`**: the ids `ruff` and `ruff-check` read as `lint`,
    `ruff-format` as `format`, and `--strict` among the `args` of the hook `mypy`.

  A command line in a script is not read: a Makefile, `tox.ini` or a CI workflow running
  `mypy --strict` or `ruff format` leaves the word out. Finding it would mean reading a command
  as text, the substring reading BDL-UX #476 removed, where a target that never runs reads the
  same as one that does. A configuration names no tool the project does not declare: with
  `ruff` and `mypy` undeclared, `[tool.mypy] strict = true` and a `ruff-format` hook write no
  line.

  Until BDL-UX #488 (`beadloom-b0jl`) the two lines were constants of the renderer,
  `ruff (lint + format)` and `mypy --strict`, which is this repository's toolchain. Measured
  on 2026-10-27 at `0b30d7f9` over the monorepo fixture with a `pyproject.toml` declaring
  `click`, with `ruff` and `mypy` in a dev group and `[tool.mypy] strict = false`,
  `setup-rules --refresh` wrote `- **Linter/formatter:** ruff (lint + format)` and
  `- **Type checking:** mypy --strict`. With the change applied on `0b30d7f9` it writes
  `- **Linter/formatter:** ruff` and `- **Type checking:** mypy`. Doctor reads neither line,
  so its rows and its closing line, `15 check(s) clean`, are the same before and after. This
  repository's region now reads `- **Linter/formatter:** ruff (lint)`, from
  `[tool.ruff.lint]`: it declares no `format` section and runs no formatter hook, and
  `ruff format --check src/ tests/` reported 540 files it would reformat that day.
  `- **Type checking:** mypy --strict` is kept, read from `[tool.mypy] strict = true`.

  The two lines were measured the same day over 38 configurations, each with the tool declared
  in seven ways: `[project]` dependencies, `[dependency-groups]`,
  `[project.optional-dependencies]`, `[tool.uv] dev-dependencies`, Poetry's
  `dev-dependencies` and `group.dev.dependencies` tables, and a `package.json`, its tool
  tables in a `pyproject.toml` that declares nothing. Each configuration rendered the same
  line in all seven, so the qualifier follows the configuration and not the manifest that
  declares the tool. 168 of the 266 rows changed: every configuration that leaves a word
  unsaid lost that word, and the configurations saying both words of ruff, or setting
  `strict`, kept the line byte for byte. The adopter fixtures of `tests/support/adopter_project.py` and the three
  doctor fixtures declare neither tool, and their regions are byte-identical.

  A region left with no line holds one sentence instead, because an empty region reads as a
  project with no facts. `scanner/no_facts_sentence.py` (`render_no_facts_line`) assembles it
  from the readers the lines come from, so it says what they found. It opens
  `No project facts read:` when no manifest was read and `No project facts listed:` when one
  was, and goes on in this order:

  - the manifests read, among the seven that `declared_dependency_names` reads:
    ``Beadloom read `pyproject.toml`, which declares no test framework Beadloom knows, no ruff and no mypy.``
    These are the three tool lines' sources, and `pytest-cov` alone is a plugin, not a
    framework. `no version` is added to the list only when every manifest read is a version
    manifest (`pyproject.toml`, `package.json`, `Cargo.toml`) and the version reader reports
    nothing it could not read or follow, since a `pom.xml` declares a version Beadloom never
    reads;
  - each file present that was not read, with its reason, from `unread_manifests` and then
    `unread_version_manifests`, each file once:
    ``Beadloom could not read `package.json` (not JSON: Expecting property name enclosed in double quotes at line 2, column 3).``
    A manifest read for its names whose version could not be read is named apart:
    ``Beadloom read no version from `pyproject.toml` (version is not a string).``;
  - a version declared and not followed, in the words of doctor's version row:
    `` `pyproject.toml` declares a dynamic version Beadloom did not follow (src/app/__init__.py does not exist). ``
    or
    `` `Cargo.toml` inherits its version from the workspace, which Beadloom did not find (no [workspace.package] table in Cargo.toml, and Beadloom reads no Cargo.toml above the project root). ``;
  - why no stack was read:
    ``The project has no `.beadloom/flow.yml` file to declare a stack.`` when there is no such
    file, and
    `` `.beadloom/flow.yml` is not a valid flow configuration, so no stack was read from it. ``
    when the loader refuses it. A `flow.yml` the loader accepts always declares a stack, so
    the region then has its `- **Stack:**` line and no sentence.

  `found no` is written only over a project with no manifest at all, and then names all
  seven:
  ``Beadloom found no `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, `build.gradle` or `pom.xml`.``
  The reasons are quoted as the readers give them, outside a code span, as doctor's rows
  quote them. Until BDL-UX #487 (`beadloom-y06r`) the region held one line whatever was
  read:
  ``- _No project facts read: Beadloom found no `pyproject.toml`, `package.json` or `Cargo.toml`, and no `.beadloom/flow.yml` declaring a stack._``
  Until #476 a tool line written from a substring of the manifest text hid it over a
  manifest that declares no tool.
  Measured on 2026-10-28 at `3cb37481` with `setup-rules --refresh` over 30 projects, ten
  manifest shapes by three `flow.yml` states (none, one declaring `python`, one listing
  `stack: [python]` that the loader refuses for naming no tool): the 20 with no line all
  held that sentence, among them a `pyproject.toml` declaring only `click`, one declaring
  a dynamic version under a hatch `path` that names a missing file, one whose version is
  `1`, a `go.mod`, a `package.json` with a `//` comment, a `pyproject.toml` that is not
  UTF-8, and a commented `package.json` beside a `Cargo.toml` declaring a version. With
  the change applied on `3cb37481` each of the 20 holds the sentence above for what it
  read. The 10 with a line are byte-identical, every line outside the region is
  byte-identical in all 30, and doctor's output is byte-identical in all 30, since no row of
  doctor reads the sentence.
- **`stack-commands`** — the commands of the Python STACK section, which the Python overlay of
  the composed core (`templates/claude/stack/python/CLAUDE.md.txt`) carries and
  `scanner/stack_commands.py` renders (`render_stack_commands_section`). The region is one
  fenced shell block, with a command for each tool the project declares:

  - `pytest`, for a declared `pytest`, commented `1. tests pass`;
  - `ruff check` when ruff's lint mode is read and `ruff format --check` when its format mode
    is, each naming `src/` and `tests/` where the project has a `src/` directory, and naming
    no directory otherwise, so ruff checks from the project root;
  - `mypy src/`, for a declared `mypy` in a project with a `src/` directory, commented
    `2. types (strict)` only when mypy's configuration sets `strict`, and followed by the loop
    `for v in $(beadloom rooms --dimension python); do mypy --python-version "$v" src/; done`;
  - `uv run` before each of them only when the project has a `uv.lock` or a `[tool.uv]` table
    (`declares_uv`), never because `uv` is named as a dependency;
  - `beadloom ci`, the Gate's command, for every project.

  A tool that gets no command is named in a comment saying why: pytest, ruff or mypy not
  among the names Beadloom read from the project's manifests, a ruff declared with no lint or
  format configuration read, or a mypy declared in a project with no `src/` directory. A
  region with no tool command therefore reads as what was looked for.

  The names and the qualifiers come from `scanner/declared_tooling.py`
  (`read_declared_tooling`, `DeclaredTooling`), the one reading both regions take: the names
  `declared_dependency_names` returns, ruff's modes and mypy's `strict` from
  `tool_configuration`, read only for a declared tool, and `declares_uv`. `_tool_lines`
  renders the project-info tool lines from the same reading, so the two regions of one file
  name the same tools with the same qualifiers, and the project-info lines are byte for byte
  what they were.

  Until BDL-UX #490 (`beadloom-w2dq`) the commands were fixed text of the overlay, outside
  every region: `uv run pytest`, `uv run ruff check src/ tests/` and `uv run mypy src/` for
  every Python project. Measured on 2026-10-28 at `599c4980` over a project whose
  `pyproject.toml` declares nothing but `[project]`, `setup-agentic-flow` wrote all three into
  `.claude/CLAUDE.md` and the Cursor core rule while the project-info region of the same file
  read `- **Stack:** Python` alone. When the same project then declared `pytest` and `ruff`
  with `[tool.ruff.lint]`, `config-check` exited 1 on `project-info` alone, and
  `setup-rules --refresh` left the three commands as they were. With the change applied the
  first composition writes three comments and `beadloom ci`, `config-check` exits 1 naming
  `project-info, stack-commands` in both files, and the refresh writes `pytest`,
  `ruff check` and a comment for mypy. This repository's region reads the commands it read
  before, without `(same check as CI)`, which no reader reads, and with the rooms loop the dev
  role carried until then.
- **`doc-language`** — the "ALL documents MUST be written in …" sentence,
  derived from `language:` in `.beadloom/flow.yml` (default `en`). The
  scaffolded flow used to state English unconditionally, so a team documenting
  in another language had to override the shipped default in prose
  (BDL-UX #136).

  The sentence ends with where its language came from, and names a key only when the file
  carries one. After the language's name, which is `English` for `en`, `Russian` for `ru`,
  the language part of a tag with a region (`Portuguese` for `pt-BR`) and the tag itself
  where no name is known (`xx`), it ends with one of four clauses:

  - ``set by `language: <tag>` in `.beadloom/flow.yml` `` — a valid `flow.yml` sets the tag;
  - ``Beadloom's default: `.beadloom/flow.yml` sets no `language:` tag`` — a valid
    `flow.yml` with no `language:` key, or with a key holding no value;
  - ``Beadloom's default: the project has no `.beadloom/flow.yml` file`` — no file at that
    path, a directory there included;
  - ``Beadloom's default: `.beadloom/flow.yml` is not a valid flow configuration, so no language was read from it``
    — a `flow.yml` that `build_flow_config` refuses: not YAML, not UTF-8, empty or not a
    mapping, a tag of the wrong shape (`""`, `EN`, `42`, `[en]`), or a valid tag beside a
    field the loader refuses, since the configuration is refused as a whole and its
    `language:` is not read.

  The three defaults are English. The composer reads the same field to prefer
  `<name>.<lang>.md.txt` fragments, and the sentence itself is English text for every tag.

  Until BDL-UX #489 (`beadloom-byad`) every case but the first ended with the first clause
  for `en`, a key the file did not carry or a file the project did not have, and this
  repository's own `flow.yml`, which carries no `language:` key, held that sentence in its
  CLAUDE.md. Measured on 2026-10-27 at `1563cc9c` over 18 `flow.yml` cases: the four that set
  a valid tag in a valid configuration read as before, and the other fourteen changed. The
  shipped template's body for the region held the same sentence. It now holds a placeholder
  worded like the `project-info` one, and no composition carries it, because
  the old scaffolder rendered both regions after writing the file.

### `refresh_auto_regions(path, project_root, *, dry_run=False)`

The refresh used by `refresh_claude_md` also works on other files with those markers.
An absent or unreadable file returns `[]`. The higher-level helper
`composed_core.refresh_core_regions` checks both historical client files on an unbound
project. With a workflow declaration it returns `{}` without touching either file.

### `known_test_tools` — the test tools Beadloom knows

`scanner/known_test_tools.py` holds the one list of test tools Beadloom knows by name,
`KNOWN_TEST_TOOLS`, and two readers read it: the project-info region's `**Tests:**` line and
doctor's test-framework sub-check (`known_test_tool(name)`). A line the renderer writes is
therefore a claim the sub-check reads `OK`, and a claim naming a declared dependency that is
not on the list reads `INFO … not verified` there. Until BDL-UX #506 (`beadloom-7dsh`) the
list existed on the renderer's side only, as the name `pytest` and its plugin `pytest-cov`,
while doctor counted any declared dependency as a test framework, so `**Tests:** click` over a
manifest declaring `click` read `OK`.

A name is compared as PEP 503 compares distribution names (`comparable_name`), and matched in
whichever manifest declares it. The ecosystem column says which manifests the tool's own
ecosystem declares it in: Python in `pyproject.toml`, JavaScript in `package.json`, Rust in
`Cargo.toml`, Go in `go.mod` (the module path's last segment that is not a major-version
suffix), Ruby in a `Gemfile`, and the JVM in `build.gradle` and `pom.xml` (the artifact). A
plugin is written after its framework and never alone.

| Name | Ecosystem | Plugin of | What it is |
|------|-----------|-----------|------------|
| `pytest` | Python | — | the test framework; the renderer's name before #506 |
| `pytest-cov` | Python | `pytest` | pytest's coverage plugin; the renderer's name before #506 |
| `hypothesis` | Python | — | property-based testing |
| `nose` | Python | — | the test runner nose2 replaced |
| `nose2` | Python | — | a unittest-based test runner |
| `behave` | Python | — | behaviour-driven testing in Gherkin |
| `jest` | JavaScript | — | the test framework |
| `vitest` | JavaScript | — | the Vite test framework |
| `mocha` | JavaScript | — | the test framework |
| `jasmine` | JavaScript | — | the test framework |
| `ava` | JavaScript | — | the test runner |
| `cypress` | JavaScript | — | end-to-end and component testing |
| `@playwright/test` | JavaScript | — | Playwright's test runner |
| `rstest` | Rust | — | fixture-based testing |
| `proptest` | Rust | — | property-based testing |
| `testify` | Go | — | the assertion, mock and suite toolkit |
| `ginkgo` | Go | — | behaviour-driven testing |
| `rspec` | Ruby | — | the test framework |
| `rspec-rails` | Ruby | — | RSpec for Rails, the gem a Rails project declares |
| `minitest` | Ruby | — | the test framework |
| `cucumber` | Ruby | — | behaviour-driven testing in Gherkin |
| `junit` | JVM | — | JUnit 4 |
| `junit-jupiter` | JVM | — | JUnit 5, the aggregate artifact |
| `junit-jupiter-api` | JVM | — | JUnit 5, the API artifact a Maven project declares |
| `testng` | JVM | — | the test framework |
| `spock-core` | JVM | — | Spock, testing in Groovy |

Not on the list, and why:

- A runner built into a language, `unittest`, `go test` and `cargo test`, which no manifest
  declares.
- Plugins of a framework other than `pytest-cov`, among them `pytest-bdd`, `pytest-asyncio`
  and `pytest-xdist`. A plugin is written after its framework, so each would lengthen every
  adopter's tests line, this repository's included, without changing a verdict.
- Tools that run or measure tests without being a framework: `tox`, `nox`, `coverage` and
  `mutmut`.
- Assertion, mocking and benchmark libraries: `gomega`, `assertj-core`, `mockito-core`,
  `mockall` and `criterion`.

Measured on 2026-10-28 at `2f5ee3cd` over the monorepo fixture with one root manifest of each
of the seven, each declaring a known test tool and a dependency that is none,
`setup-rules --refresh` wrote `- **Tests:** pytest` over the `pyproject.toml` and no tests line
over the other six. With the change applied on `2f5ee3cd` it writes `- **Tests:** pytest`,
`- **Tests:** jest`, `- **Tests:** rstest`, `- **Tests:** testify`, `- **Tests:** rspec`, and
`- **Tests:** junit-jupiter` over `build.gradle` and over `pom.xml`. This repository's
composed CLAUDE.md, regenerated by `setup-agentic-flow` and `setup-rules --refresh` into an
export of `2f5ee3cd`, is byte-identical before and after, its region reading
`- **Tests:** pytest + pytest-cov`.

### `project_facts` — what the TARGET project declares about itself

One module, one responsibility: read a fact out of somebody else's project.
Nothing in it may consult `beadloom.__version__`, our package layout, or
anything else true of this repository — every value comes from a file under
`project_root`.

| Function | Reads | Unknown |
|----------|-------|---------|
| `detect_project_version(root)` | `pyproject.toml` (`[project]`, `[tool.poetry]`, then a `dynamic` version via `[tool.hatch.version]` / `[tool.setuptools.dynamic]`), `package.json`, `Cargo.toml`; the first that declares a version, unless a file ahead of it was not read (BDL-UX #479); a `dynamic` version not followed stops the reading order (BDL-UX #495); a `Cargo.toml` `[package]` version inherited from the workspace is read from `[workspace.package]` of the same file, and one not followed stops the reading order (BDL-UX #496); a `pyproject.toml` version is returned in its PEP 440 normal form, a `package.json` or `Cargo.toml` one as written (BDL-UX #503) | `None` — the bullet is not rendered |
| `version_normal_form(text)` | the PEP 440 normal form of a version text through `packaging.version.Version`, the code hatchling, setuptools and poetry-core build with: `1.0.0-rc1` gives `1.0.0rc1`, `v1.0.0` gives `1.0.0` (BDL-UX #503) | `None` — PEP 440 does not accept the text |
| `detect_source_packages(root)` | `src/<pkg>/<child>/__init__.py` under the target | empty set |
| `detect_requires_python(root)` | `requires-python`, verbatim | `None` |
| `detect_declared_dependencies(root)` | `[project].dependencies` or `package.json` `dependencies`, first six, declared order | empty tuple |
| `declared_dependency_names(root)` | every dependency name the seven manifests `pyproject.toml`, `package.json`, `Cargo.toml`, `go.mod`, `Gemfile`, `build.gradle` and `pom.xml` declare, in any group, sorted (BDL-UX #473); the names the CLAUDE.md tool lines are written from (BDL-UX #476) | `None` when no manifest is read; `()` when the manifests read declare none |
| `unread_manifests(root)` | each of the seven manifests present that Beadloom could not read, as `UnreadManifest(file, reason)` (BDL-UX #478) | `()` — every manifest present was read, or there is none |
| `unread_version_manifests(root)` | each file present that `detect_project_version` could not read on its way to a version, as `UnreadManifest(file, reason)`: one of the three manifests, or the module a `dynamic` version points to (BDL-UX #479); a `pyproject.toml` whose static version PEP 440 does not accept, named `` the version `<text>` in [project] is not a PEP 440 version `` (BDL-UX #503) | `()` — the version was read, or every file present was read and declares none, or there is none |
| `unfollowed_dynamic_version(root)` | the `dynamic` version `pyproject.toml` declares in `[project]` and `detect_project_version` did not follow, as `UnfollowedVersion(manifest, reason)`: the module missing, hatch's default pattern matching no line of a hatch `path`'s module or the hatch table setting its own `pattern` (BDL-UX #500), the hatch table setting a `source` other than `regex` (BDL-UX #502), the module a setuptools `attr` names absent where setuptools looks for it (`<path>.py`, then `<path>/__init__.py`, BDL-UX #501), the attribute it names absent, no string literal or empty (its last dotted component, BDL-UX #497), a module giving a text PEP 440 does not accept, named `` the version `<text>` read from <path> is not a PEP 440 version `` (BDL-UX #503), or a build backend computing it through no pointer Beadloom reads (BDL-UX #495) | `None` — the version was read, a file was not read, or no manifest declares a dynamic version |
| `unfollowed_workspace_version(root)` | the version a `Cargo.toml` `[package]` inherits from the workspace (`version.workspace = true`, `version = { workspace = true }`) and `detect_project_version` did not follow, as `InheritedVersion(manifest, reason)`: no `[workspace.package]` table in the same file, a table declaring no version, or a version that is not a string; no `Cargo.toml` above the project root is read (BDL-UX #496) | `None` — the version was read, a dynamic version was not followed, or nothing inherits; a file ahead not read is named by `unread_version_manifests` beside it |

A VCS tag is deliberately **not** consulted: a tag is a release marker on a
commit rather than a statement the project makes about itself, and reading one
would need the infrastructure layer `onboarding` is forbidden to import.

The same reads back `beadloom doctor`'s audit of an adopter's `CLAUDE.md`.
Before BDL-UX #183 that audit compared four claims — version, packages, stack,
test framework — against **Beadloom's** state (`get_actual_version()`, a scan
for `src/beadloom/`, the literal keyword set `{python, sqlite}` and the literal
string `pytest`). A TypeScript adopter with a correct file was told their stack
claim was missing keywords and their test framework was not pytest. Each check
now reads the project, and a fact the project does not declare is reported
`INFO … not verified` rather than as drift — *unknown is not zero, and it is not
a verdict either*.

The test-framework claim is read against `declared_dependency_names(root)`, not
against the manifests' text: until BDL-UX #473 (`beadloom-geso`) each word of the
claim was looked for as a substring of the concatenated manifests, so
`jest for this project` read `OK` because `project` occurs in `[project]`. A claim
is now matched by a declared name occurring in it as a whole word. A declared name it holds
is a test framework when it is on the list of test tools Beadloom knows (the
`known_test_tools` section above), the list the renderer writes its `**Tests:**` line from: a
claim naming only declared dependencies off the list reads `INFO … not verified`
(BDL-UX #506).

A comment in a manifest declares no dependency. Until BDL-UX #475 (`beadloom-8xcv`, closing
`beadloom-xx30`) both readers of the `pyproject.toml` arrays collected every quoted string of
an array, a quoted string inside a `#` comment included. Measured on 2026-10-26 at `676f8c9f`,
`"click",  # replaces 'nose'` declared `nose` to `declared_dependency_names`, and the comment
line `# VitePress's own parser and markdown-it's port` between `click` and `rich` declared
`s` to `detect_declared_dependencies`, which `setup-rules --refresh` wrote into CLAUDE.md as
`- **Stack:** Python — click, s, rich`. With the change applied on `676f8c9f` the same
manifest writes `- **Stack:** Python — click, rich`.

Both functions now read the arrays through one reader, `_pyproject_arrays`, over the tables
`_toml_tables` returns with their comments removed. The removal is
`beadloom.onboarding.scanner.manifest_comments`, one function per syntax: it matches each
string whole, so a `#` inside a string stays and a quote inside a comment opens nothing. The
same module removes a `//` or `/* */` comment from `build.gradle`, a `<!-- -->` comment from
`pom.xml` and a `=begin` block from a `Gemfile`, and npm's `"//"` comment key in
`package.json` is no dependency. A `go.mod` comment and a Gemfile `#` comment needed no
removal: those readers read a declaration only at the start of a line, and both were
measured unfooled. The TOML is lexed rather than parsed: `tomllib` is 3.11+ and `tomli` is no
runtime dependency, so a parse would answer differently on 3.10.

Literal text declares no dependency either. A Gemfile reader removes each Ruby heredoc's body
and terminator while keeping its opening line, which can hold a real declaration; the POM reader
removes each CDATA body before looking for `<dependency>` elements (BDL-UX #531,
`beadloom-7kn9`). Measured on 2026-11-22 at `ccf1f2b0`, then with the fix applied to that
source, over the two coordinator fixtures and measured by beadloom 9.0.0 from
/Users/v.zoologov/beadloom/src/beadloom:

| Fixture | Surface | Before | After |
|---------|---------|--------|-------|
| Gemfile heredoc | declared names | `rails, rspec` | `rails` |
| Gemfile heredoc | doctor after refresh | `[ok] … rspec` | no test-framework row |
| Gemfile heredoc | CLAUDE.md | `- **Tests:** rspec` | no Tests line |
| POM CDATA | declared names | `junit, testng` | `junit` |
| POM CDATA | doctor after refresh | `[ok] … junit, testng` | `[ok] … junit` |
| POM CDATA | CLAUDE.md | `- **Tests:** junit, testng` | `- **Tests:** junit` |

All six rows over the two fixtures changed as shown. The real declarations `rails` and `junit`
are identical before and after. Doctor and the renderer continue to read the one
`declared_dependency_names` result.

BDL-UX #536 (`beadloom-dni5`) extends that measurement to quoted Gemfile delimiters.
In `<<"..."`, `<<'...'` and the backtick form the matching quote ends the label.
The reader compares the whole terminator line literally, including trailing spaces.
Only `<<-` and `<<~` allow indentation before it. Openers on one line consume bodies
in order. A comment or ordinary quoted string on the line cannot open a body.
An unmatched candidate leaves subsequent declarations visible because Ruby also
uses `<<` to append to an array. This is a manifest scanner. It does not evaluate
Ruby expressions or resolve local variables to disambiguate shift operators.

On 2026-12-15 Ruby 2.6.10 `-c` accepted 120 of 126 fixtures. Each paired one of
the three operators and one of the three quote characters with fourteen labels
(including an empty label, punctuation, non-ASCII text and whitespace). The six
rejections used a leading space in the label with an indentation-tolerant operator.
Each valid fixture declared rails before the body, named rspec inside it and
declared rack afterwards. The reader returned just rack and rails in 6 of 120 at
`a2f7a5ec` and 120 of 120 after the fix. On the `<<~"RUBY-1"` fixture the refreshed
Tests line and doctor's confirmation of rspec both disappeared.

BDL-UX #537 (`beadloom-ba9w.32`) covers the line boundary and the opening expression.
The Gemfile reader in `project_facts._manifest_text` normalizes CRLF to LF and
preserves bare carriage returns and other separators inside Ruby text. The internal
helper `ruby_declaration_text` expects that normalized input. A form feed cannot
start a terminator. On a declaration line the helper recognizes an opener in a `#{...}`
expression inside double quotes or backticks. A single-quoted or escaped example
stays literal. This scan does not implement a general Ruby parser.

On 2026-12-15 Ruby 2.6.10 accepted 33 additional fixtures. Ripper identified a
heredoc in 32 of them and literal example text in one. The reader agreed on
1 of 33 at `d48fbe3f` and 33 of 33 after the repair. The fixtures comprised
nine separators in both a body and a quoted label, twelve combinations of
operator and delimiter in interpolation, and three enclosing quote forms.

One reader changes one more answer: `detect_declared_dependencies` read the array up to the
first `]`, so a requirement with an extra (`"rich[jupyter]>=13"`) ended it and hid every name
after it. It now reads the array to its own closing bracket, as `declared_dependency_names`
did.

A manifest Beadloom cannot read is not a manifest that declares nothing. Until BDL-UX #478
(`beadloom-atvb`) `declared_dependency_names` returned `()` for a `package.json` that does
not parse — a `//` comment, a trailing comma, an empty file, a top level that is no object —
and skipped a manifest that was not UTF-8 as if it were absent, so doctor's row read
`(declared: no dependency)` over a file that declares `jest`. A present manifest is now read,
or named by `unread_manifests` with its reason, and contributes no name. `None` means no
manifest was read. A UTF-8 byte-order mark is dropped when a manifest is decoded: it hid the
first table of a `pyproject.toml` or a `Cargo.toml` and made a `package.json` fail to parse.

`detect_declared_dependencies` keeps its empty tuple for a manifest it cannot read, because
the project-info line omits a fact it cannot read rather than writing one. Measured on
2026-10-26 at `83790382` and again with the change applied on `83790382`,
`setup-rules --refresh` over the monorepo fixture with the commented `package.json` and
`stack: [typescript]` writes the same line, `- **Stack:** TypeScript`, with no dependency
named and no version bullet.

The version reader tells a file it could not read from one that declares no version too.
Until BDL-UX #479 (`beadloom-k33s`) `detect_project_version` read a `package.json` that does
not parse, a manifest that is not UTF-8 and a `version` that is not a string as declaring no
version, and went on to the next manifest. Doctor's row then said the project declares none,
and a later manifest's version stood for the project's: measured on 2026-10-27 at `b0236144`,
`setup-rules --refresh` over the monorepo fixture with a commented `package.json` declaring
`1.0.0` and a `Cargo.toml` declaring `2.0.0` wrote `- **Current version:** 2.0.0`. A file
present that is not read is now named by `unread_version_manifests` with its reason, and the
version is unknown when such a file comes ahead of the one declaring a version in the reading
order, since the file not read may declare the version that wins. With the change applied on
`b0236144` the same refresh writes no version bullet. Over that fixture the region's only
line is then the sentence of a region with no line, which said Beadloom found no manifest
until BDL-UX #487 (`beadloom-y06r`) and now names `Cargo.toml` as read and `package.json` as
not read, with its reason. A version file a `dynamic`
version points to is named when it is not UTF-8 or cannot be opened. A manifest that comes
after the one declaring the version is not read for it, so it cannot change the version.

A `dynamic` version Beadloom does not follow is a declaration too. Until BDL-UX #495
(`beadloom-eeje`) a `pyproject.toml` listing `version` in `[project]`'s `dynamic` array read
as declaring none when its `[tool.hatch.version]` `path` named a missing file, when the
module's `__version__` was no string literal or absent, and when the build backend computes
the version through no pointer Beadloom reads (setuptools-scm, flit, pdm, hatch-vcs). The
reading order went on to the next manifest: measured on 2026-10-27 at `38d1abcf` (its `src`
identical to `177ef466`), `setup-rules --refresh` over a hatch `path` naming a missing file
beside a `package.json` declaring `2.0.0` wrote `- **Current version:** 2.0.0`. The
declaration is now named by `unfollowed_dynamic_version` with its reason, the reading order
stops at it, and with the change applied on `38d1abcf` the same refresh writes no version
bullet. From BDL-UX #495 until BDL-UX #500 a hatch `path` module was read for its first
`__version__` assignment, an annotation allowed, and only a string literal at the start of the
value gave the version: before #495,
`__version__ = version("app")` wrote `- **Current version:** app` and an annotated
`__version__: str = "1.0.0"` wrote no bullet. With #495 the first wrote none and the second
wrote `- **Current version:** 1.0.0`. An f-string is no string literal, so
`__version__ = f"1.0.0"` no longer wrote its bullet. Since #500 none of the three writes a
bullet, because hatch's default pattern matches none of those lines.

A setuptools `attr` is read for the attribute it names. Until BDL-UX #497 (`beadloom-acev`)
the module it resolves to was read for `__version__` whatever the `attr` named: measured on
2026-10-27 on `75b6d3cd`'s `src`, `setup-rules --refresh` over `attr = "app.VERSION"` and a
`src/app/__init__.py` holding `__version__ = "9.9.9"` and `VERSION = "1.0.0"` rewrote
`- **Current version:** 1.0.0` to `- **Current version:** 9.9.9`. With the change applied
the same refresh leaves `- **Current version:** 1.0.0`, and over a region claiming `9.9.9` it
writes `1.0.0`. The attribute is the `attr`'s last dotted component, as setuptools'
`read_attr` splits it, and the rules above hold for it: the first assignment decides, an
annotation is allowed, and only a string literal gives the version. A module that does not
assign it is named `<path> assigns no VERSION` and writes no bullet. Setuptools reads every
target of a chained assignment, so under an `attr` `__version__ = VERSION = "1.0.0"` gives
`1.0.0` for either name, where it read as no string literal before. Under a hatch `path` the
chain is named for hatch's default pattern, which wants a string right after the first `=`
(BDL-UX #500).

A setuptools `attr` module is looked for where setuptools looks for it. Until BDL-UX #501
(`beadloom-ycv8`) the module was the whole dotted path before the attribute, looked for as
`src/<module>/__init__.py` and then `<module>/__init__.py`. Measured on 2026-10-28 at
`5d55efbc`, `setup-rules --refresh` over `attr = "VERSION"` and a root `__init__.py` holding
`VERSION = "1.0.0"` replaced a region holding `- **Current version:** 1.0.0` with the fallback
sentence, and so did `attr = "app.about.VERSION"` over an existing `app/about.py`. Setuptools
84.2.1 reads both modules and builds `1.0.0` from each. With the change applied both refreshes
write `- **Current version:** 1.0.0`. `scanner/setuptools_attr.py` (`setuptools_attr_lookup`)
computes the files as setuptools' `read_attr` computes them. The `attr` is split at its last
dot, and a bare `attr` names the module `__init__`. The module's path comes from the most
specific `[tool.setuptools]` `package-dir` mapping of the module or a package above it, else
the `""` mapping, else the single directory a `packages.find` `where` names, else `src` when
`src/` is a directory and no `packages`, `py-modules` or named mapping is declared, else the
project root. `<path>.py` is tried before `<path>/__init__.py`, and only the first that exists
is read: over `app.py` holding `VERSION = "2.0.0"` beside `app/__init__.py` holding
`VERSION = "1.0.0"` the refresh now writes `- **Current version:** 2.0.0`, the version
setuptools builds, where it wrote `1.0.0`. A module that exists and does not assign the
attribute is named for it, and no later file stands in. A module that is absent is named by
the two files setuptools tries, `neither app.py nor app/__init__.py exists`, and for a bare
`attr` `neither __init__.py nor __init__/__init__.py exists`. A compiled module setuptools
would try after them is no text Beadloom reads, and a package directory outside the project
is named and never read, as before.

A hatch `path` is read as hatch's default pattern reads it. Until BDL-UX #500
(`beadloom-9uia`) the module was read for its first `__version__` assignment by the rules
above, while hatchling builds the version from the first line its default pattern
`(?i)^(__version__|VERSION) *= *(['"])v?(?P<version>.+?)\2` matches. Measured on 2026-10-27
on `fe5868d4`'s `src`, `setup-rules --refresh` over a `src/app/__init__.py` holding
`VERSION = "1.0.0"` and then `__version__ = "9.9.9"` rewrote `- **Current version:** 1.0.0`
to `- **Current version:** 9.9.9`, where hatchling 1.32.4 builds `1.0.0`. It rewrote a claim of
`1.0.0` to `- **Current version:** v1.0.0` over `__version__ = "v1.0.0"`, and it left
`- **Current version:** 1.0.0` over `__version__: str = "1.0.0"` and over an indented
assignment, two modules hatch's build cannot read a version from. With the change applied the
first two refreshes leave `- **Current version:** 1.0.0`, and the last two write no version
bullet. The pattern takes the first line in file order assigning `__version__` or `VERSION`,
in any case, at the start of the line and without an annotation, and a quoted string of at
least one character with a leading `v` stripped. A module it matches nowhere is named
`no line of <path> matches hatch's default version pattern`. The module is decoded as UTF-8
with a byte-order mark kept, as hatch decodes it, so a first line behind a mark matches
nothing. A `[tool.hatch.version]` that sets its own `pattern` is named and not read by the
default one. A setuptools `attr` keeps the rules above.

Only hatch's `regex` source is read. Until BDL-UX #502 (`beadloom-58j7`) a `source` other
than `regex` with a `path` kept the module's first `__version__` string literal, while
hatch's `code` source executes the module and evaluates its `expression`, `__version__` by
default, so the version may be computed, reassigned or imported. Measured on 2026-10-27 on
`65c1230c`'s `src`, `setup-rules --refresh` over `source = "code"` and a
`src/app/__init__.py` holding `__version__ = "1.0.0"` and then `__version__ = "2.0.0"` left
`- **Current version:** 1.0.0`, and over a region claiming `2.0.0` rewrote it to
`- **Current version:** 1.0.0`, where hatchling 1.32.4 builds `2.0.0`. With the change applied
both refreshes write no version bullet. Beadloom executes no project code, so the code source
is named
`[tool.hatch.version] sets source "code", which executes the module for its version, and Beadloom does not execute project code`,
after a missing module is named `<path> does not exist`, as hatch checks the file first. An
empty `source`, which hatchling refuses, is named
`[tool.hatch.version] sets an empty source, which hatch refuses`, and any other source
(`env`, `vcs`, a plugin) is named
`[tool.hatch.version] sets source "<source>", and Beadloom follows only hatch's regex source`,
with or without a `path`; before, without a `path`, they read the no-pointer reason naming
the build backend.

A `Cargo.toml` version inherited from the workspace is read where Cargo reads it. Until
BDL-UX #496 (`beadloom-ihbb`) a `[package]` declaring `version.workspace = true` or
`version = { workspace = true }` held a version that is not a string, and the file was named
`Cargo.toml (version is not a string)` by `unread_version_manifests` although Beadloom had
read it. Measured on 2026-10-28 at `195706d6`, `setup-rules --refresh` over a `Cargo.toml`
whose `[workspace.package]` declares `1.0.0` beside that `[package]` replaced a region holding
`- **Current version:** 1.0.0` with the fallback sentence. With the change applied the same
refresh writes `- **Current version:** 1.0.0`. The version is read from `[workspace.package]`
of the same file. The package read is the project root's own `Cargo.toml`, so every directory
above it is above the project root, which bounds the search: no `Cargo.toml` above the project
root is read. A workspace table that is absent, declares no version or declares one that is
not a string is named by `unfollowed_workspace_version`, with the reasons
`which Beadloom did not find (no [workspace.package] table in Cargo.toml, and Beadloom reads no Cargo.toml above the project root)`,
`whose [workspace.package] table in Cargo.toml declares no version` and
`whose [workspace.package] version in Cargo.toml is not a string`, and no version bullet is
written. A `[package]` version that is a number or a table other than the workspace one is
still named `version is not a string`.

A version read from `pyproject.toml` is its PEP 440 normal form. Until BDL-UX #503
(`beadloom-uhbd`) the static `[project]` or `[tool.poetry]` version, the text a hatch `path`
gives and the literal a setuptools `attr` gives were written as the project spelled them.
Measured on 2026-10-28 at `e4f26e35`, `setup-rules --refresh` over a hatch `path` module
holding `__version__ = "1.0.0-rc1"` and a region claiming `1.0.0` wrote
`- **Current version:** 1.0.0-rc1`, where hatchling 1.32.4 names the wheel `1.0.0rc1`, and
over a triple-quoted `__version__` holding `1.0.0`, from which hatch's default pattern reads
`"` and the build fails, it wrote `- **Current version:** "`. With the change applied on
`e4f26e35` the first writes `- **Current version:** 1.0.0rc1` and the second writes no
version bullet. The text is passed through `packaging.version.Version`, the code hatchling,
setuptools and poetry-core build with, once, in the reader both doctor and this bullet read:
`1.0.0-rc1`, `1.0.0.rc1` and `1.0.0RC1` give `1.0.0rc1`, a leading `v` and surrounding
whitespace are no part of the version, and a pre-release, post, dev, local or epoch version
is written in the form PEP 440 gives it. A text PEP 440 does not accept (`1.0.0-`,
`not-a-version`, the `"`) is no version: a static one names `pyproject.toml` as not read with
the reason `` the version `<text>` in [project] is not a PEP 440 version ``, a dynamic one
names the dynamic version as not followed with
`` the version `<text>` read from <path> is not a PEP 440 version ``, and no later module,
pointer or manifest is read in its place. Hatchling keeps the text as written in its
`METADATA` `Version` field and uses the normal form for its file names; the normal form is
the spelling every backend measured agrees on. A `package.json` or `Cargo.toml` version
follows no PEP 440 and is written as declared.

A TOML table header written after indentation is a header. TOML ignores the spaces and tabs
before a header and before a key (TOML 1.0, "Table" and "Keys"). Until BDL-UX #480
(`beadloom-jdin`) `_toml_tables` looked for a header at the start of its line only, so
`  [dev-dependencies]` in a `Cargo.toml` and `  [project.optional-dependencies]` in a
`pyproject.toml` were no tables and `declared_dependency_names` read none of their names.
`_table_body`, through which the version reader reads `[project]`, `[tool.poetry]` and
`[package]`, looked for the header the same way: an indented `[project]` declared no
version, and the `version` of an indented table after `[project]` was read as the project's.
Measured on 2026-10-27 at `9823dd97`, `setup-rules --refresh` over the monorepo fixture with
a `pyproject.toml` whose `[project]` table is indented and declares `click` and `rich` at
`1.2.3`, with `stack: [python]`, wrote `- **Stack:** Python` and no version bullet. With the
change applied on `9823dd97` it writes `- **Stack:** Python — click, rich` and
`- **Current version:** 1.2.3`.

Both readers now take their headers from one function, `_toml_headers`, which finds a header
where TOML finds one: a line holding `[name]` or `[[name]]` after any spaces and tabs,
outside every string and every array. It walks the comment-free text with
`manifest_comments.TOML_STRING_PATTERN`, the pattern the comment remover is built from, so
the two agree on where a string ends. Two more answers move with it, both measured at
`9823dd97`. A line of a multi-line array or string that began with `[` at column one was a
header: `["a"]` inside `classifiers = [` hid `[project].dependencies`, and a
`[tool.poetry.dependencies]` line inside a multi-line description declared `dependencies` as
a name. Neither is a header now. An array of tables (`[[bin]]`, `[[tool.mypy.overrides]]`)
is no table a dependency is declared in: it ends the body before it, as it already ended the
body `_table_body` read, and contributes none. Until #480 `_toml_tables` read the `name` and
`path` of a `[[bin]]` as Cargo dev-dependencies, and `module = ["yaml", "toml"]` of a mypy
override as an optional group of `[project]`. In a manifest TOML refuses, an array that never
closes now runs to the end of the file, so a header after it is inside it and declares
nothing; at `9823dd97` that header was read.

The key readers needed no change: `_TOML_KEY_RE`, `_TOML_ARRAY_RE` and the version key read
a key after `^\s*`, which accepts the indentation. Every other line-anchored reader of a
manifest was measured the same day with a minimal manifest each. The `require` lines and
block of `go.mod`, the `gem` lines of a `Gemfile` (a `group … do` block indents them) and
the `path` and `requires-python` keys accepted indentation already. The Gradle dependency
reader, the POM `<dependency>` reader and the `package.json` parse are not line-anchored.
The `module` line `manifest_project_name` reads from `go.mod` did not accept indentation and
does now, since the `go.mod` lexer skips the spaces and tabs before a directive. A Ruby
`=begin` is read at column one only, because Ruby reads it there only: `ruby -c` refuses an
indented `=begin` as a syntax error.

In `go.mod` only a `require` directive declares a dependency. Until BDL-UX #484
(`beadloom-fn16`) the reader was one pattern matched against every line, a module path and a
version after optional indentation and an optional `require`, so the module lines of an
`exclude (` and a `replace (` block read as requirements. Measured on 2026-10-27 at
`e8afb6bf`, a `go.mod` that requires `example.com/real`, excludes `example.com/excluded` in
an `exclude (` block and replaces `example.com/old` in a `replace (` block declared
`('excluded', 'old', 'real')`. With the change applied on `e8afb6bf` it declares `('real',)`.

`_go_mod_names` now reads the file by its directives, through `_go_mod_directives`, as the
`go` command reads it. A line is a verb and its arguments after any spaces and tabs, with its
`//` comment dropped and its quotes removed. A `verb (` line opens a block whose lines take
that verb, to the line holding `)` alone. A `require` line and each line of a `require (`
block name a module path and a version starting with `v`, and declare the path's last
segment that is not a major-version suffix (`example.com/real/v2` declares `real`). Each
directive was measured on 2026-10-27 at `e8afb6bf` and with the change applied, with a
minimal manifest each:

- `exclude` names a module version the project refuses, and `replace` substitutes another
  module or a directory for one. Neither declares a name, in either form. A single-line
  `replace old => new` or `replace old => ../local` declared none before the change either,
  because the pattern required the module path to begin the line. A module that is required
  and also replaced is declared by its `require`.
- `retract` names versions of this module, `tool` names a package of a module a `require`
  declares, and `module`, `go`, `toolchain`, `godebug` and `ignore` name no dependency. None
  declared a name before the change, and none declares one now.
- A requirement marked `// indirect` is declared, before and after: the `go` command writes
  it into the manifest as a requirement of the module.
- Two requirements declare a name that the pattern did not read: a quoted module path
  (`require "example.com/real" v1.0.0`) and a path of one segment (`require real v1.0.0`),
  both of which the `go` command accepts.
- A block that never closes runs to the end of the file, so a `require` after an unclosed
  `exclude (` declares nothing. Until the change the lines of that block were read as
  requirements and the `require` after it was read too. The `go` command refuses such a file.

`detect_declared_dependencies` reads no `go.mod`, so the project-info line names no module
of it before or after the change. Measured on 2026-10-27 over the monorepo fixture with the
measured `go.mod` and `stack: [typescript]`, `setup-rules --refresh` wrote
`- **Stack:** TypeScript` at `e8afb6bf` and writes the same line with the change applied.

### `blank_auto_regions(text)`

Replaces every auto-region BODY with a fixed token. `config-check` compares the
composed part of `CLAUDE.md` against `compose("claude", ...)`; the regions are
generated per project and are supposed to move, so blanking them keeps the two
checks from reporting each other's drift.

### `render_auto_regions(text, project_root)`

The renderer `refresh_auto_regions` runs over a file, exposed over a string: returns the text
with every auto-region rendered for `project_root` and the names of the regions that changed.
The old scaffold used this renderer for both `.claude/CLAUDE.md` and the Cursor rule
`.cursor/rules/beadloom-flow.mdc` (BDL-UX #356).

### `setup_mcp_auto(project_root)`

Legacy Python helper for unbound fixtures. It selects a configuration path for
Claude Code, Cursor or Windsurf, writes only a missing configuration and returns the
editor name on success. An existing configuration or workflow declaration returns
`None`. Neither bootstrap nor configuration repair calls it.

The fixture uses `MCP_SERVER_COMMAND` (`beadloom` on PATH). Up to 9.0.0, using
`shutil.which("beadloom")` put a machine-specific path into `.mcp.json` (BDL-UX #356 e).

## Data Types

### `ScanResult` (TypedDict)

Result of `scan_project()` — discovered project structure.

```python
class ScanResult(TypedDict):
    manifests: list[str]      # Found manifest files (pyproject.toml, package.json, etc.)
    source_dirs: list[str]    # Discovered source directories
    file_count: int           # Total code file count
    languages: list[str]      # Detected file extensions
```

### `ClusterEntry` (TypedDict)

A two-level directory cluster produced by `_cluster_with_children()`,
`jvm_layout.cluster_packages()` and `swift_layout.cluster_targets()`.

```python
class _ClusterPlacement(TypedDict, total=False):
    directory: str                      # The cluster's folder, when not source_dir/name
    child_directories: dict[str, str]   # A child's folder, when not directory/child

class ClusterEntry(_ClusterPlacement):
    files: list[str]                    # All code files in the cluster
    children: dict[str, list[str]]      # Child dir name → code files
    source_dir: str                     # Owning top-level source directory
```

Read a cluster's folder with `cluster_directory(name, entry)` and a child's with
`child_directory(name, entry, child)`, never by joining the names: a JVM package or a Swift
target lies deeper than its name says.

### `IndexCounts` / `Reindexer` (`reindex_port.py`)

What `init` needs from the layer above it, stated as a type onboarding owns.

```python
class IndexCounts(Protocol):
    symbols_indexed: int    # code symbols the run indexed
    imports_indexed: int    # import statements the run indexed
    edges_loaded: int       # graph edges the run loaded
    docs_indexed: int       # documents the run indexed (the wizard reports this one)

Reindexer = Callable[[Path], IndexCounts]
```

`interactive_init(project_root, *, reindex, is_portal=None)` and
`non_interactive_init(project_root, *, reindex, mode=..., force=..., is_portal=None)` take the
re-index as a **required** keyword argument, and `services/commands/setup.py` supplies
`application.reindex.reindex`. The optional `is_portal` probe is handed in for the same reason
(`beadloom-ujzb.24`): `setup.py` supplies the scaffold's marker test (a file the scaffold ships,
at its place in the folder, carrying the generated marker), which lives in `application.site`.

Why it is handed in. The declared direction is
`services → application → domains → infrastructure`; onboarding is a domain and the re-index is
an application use case, so `init_flow.py` importing `beadloom.application.reindex` ran against
it. It did, twice and function-locally, and that was the only reverse-direction edge of the 357 that inheritance through `part_of` brings into the
layer check's scope on this repository once layer membership is inherited through `part_of`
(BDL-070 `beadloom-46am`). The inversion moves only where the callable comes from: the call
itself still runs after every block that writes a graph file, which is the ordering BDL-067
`.14` and `.18` established.

Why it is required rather than defaulted. A default meaning "do not re-index" would let a caller
take `init`'s verdict over an index the run never refreshed — rc 0 from `init`, rc 1 from the
adopter's next `lint --strict`, which is exactly what `.14` closed. A default that resolves the
import lazily would be the layering violation unchanged, and `importlib.import_module` would
remove the derived edge by hiding the import from the scanner, which is the BDL-059 S3 workaround
`tests/test_no_domain_package_imports_application.py` exists to prevent. A required argument
fails at the call site instead.

## CLI

- `beadloom prime [--json] [--update] [--project PATH]`
- `beadloom flow [--json] [--project PATH]`
- `beadloom flow templates [--document NAME]`
- `beadloom mcp-serve [--project PATH]` starts the stdio server.

## MCP

- `prime` tool (no parameters) — returns JSON context for agent sessions

## Source

- `src/beadloom/onboarding/scanner/` — cohesion-split package; `prime.py` (`prime_context()`), `agents_md.py` (`setup_rules_auto()`, `generate_agents_md()`, `setup_mcp_auto()`), `types.py` (`ScanResult`, `ClusterEntry`), plus `bootstrap.py` / `init_flow.py` / `project_scan.py` / `summary.py` / `entry_points.py` / `import_scan.py` / `readme.py` / `doc_classify.py` / `rules_gen.py` / `claude_md.py` / `constants.py` / `reindex_port.py`, and the stack layouts `jvm_layout.py` (`read_jvm_layout()`, `JvmLayout`, `SourceRoot`, `is_test_set()`, `cluster_packages()`, `jvm_package_directory()`; `JvmLayout.read_folders`) and `swift_layout.py` (`read_swift_layout()`, `SwiftLayout`, `TargetRoot`, `cluster_targets()`, `unread_swift()`, `UnreadSwift`; `SwiftLayout.read_folders`); `declared_tooling.py` (`read_declared_tooling()`, `DeclaredTooling`, `declares_uv()`) and `stack_commands.py` (`render_stack_commands_section()`, `STACK_COMMANDS_REGION`) since BDL-UX #490; `project_scan.py` also holds `unclaimed_code()`, `UnclaimedCode`, `CodeBesideModules`, `generated_portals()` and `unscanned_portals_sentence()`; since BDL-080 S3 the frontend readers `fsd_layout.py` (`read_fsd_layout()`, `FsdLayout`, `FsdUnit`, `fsd_nodes()`, `FsdGraph`, `fsd_tag()`, `FSD_LEGACY_TAG`, `ROUTES_UNIT`), `expo_layout.py` (`read_expo_layout()`, `ExpoLayout`, `ExpoModuleUnit`, `NativePart`, `expo_nodes()`, `NATIVE_FOLDERS`), `expo_router.py` (`expo_router_routes()`, `EXPO_ROUTER_PACKAGE`), `steiger_script.py` (`ensure_steiger_script()`, `SteigerScript`, `SCRIPT_NAME`) and `alias_scan.py` (`scan_bundler_aliases()`, `AliasScan`), and in `rules_gen.py` `generate_fsd_rules()`, `fsd_rules_text()` and `FSD_COHESION_LIMITS`; the package `__init__.py` re-exports the full public surface
- `src/beadloom/onboarding/presets.py` — `FSD`, `FSD_LAYERS`, `fsd_root()` and the `fsd` branch of `detect_preset()`
- `src/beadloom/services/commands/query.py` — `prime` CLI command
- `src/beadloom/services/commands/setup.py` — `init` and `config-check` CLI commands
- `src/beadloom/services/mcp_server.py` — `prime` MCP tool
