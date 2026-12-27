# Tools, areas and roles

This page maps the workspace's tools to the areas they own and their owner documents. The system
layers and file tree live in [architecture.md](architecture.md); record fields, states, commands
and checks live in each owner README or protocol reference. Every tool's stdout, stderr, exit
codes and line shapes follow the [tool output contract](output-contract.md); the owner README
owns its command-specific output and examples, and the contract owns the shared rules.

## Tools

The table is the current map, in canonical order: foundation tools first, then other required
tools by name. All tools are required; a tool without an Area owns no area. The map lists every
tool; `spec` lists the enabled surface.

| Tool | Required? | Area | Role | Owner document |
|---|---|---|---|---|
| host | required (foundation) | — | Filesystem, clock and advisory-lock ports. | [tools/host/README.md](../../tools/host/README.md) |
| check | required (foundation) | — | Aggregate gate; docs, links, caches, skill, tool-order, startup-contract and AGENTS-boot rules. | [tools/check/README.md](../../tools/check/README.md) |
| figures | required | `vault/figures/` | Generated figure packages: build, static checks and chapter references; owns the figure artifact contract. | [tools/figures/README.md](../../tools/figures/README.md) |
| library | required | `vault/library/` | Knowledge entries, append-only journal, generated catalog and read-only search; owns the knowledge-entry protocol. | [tools/library/README.md](../../tools/library/README.md) |
| tmp | required | `tmp/` | Disposable scratch entries and tool-owned caches. | [tools/tmp/README.md](../../tools/tmp/README.md) |
| update | required | — | Reports template release status, prints a success-only cached notice as startup step 50 with silent retries bounded by one shared network deadline and downloads `from`/`to` snapshots under `tmp/cache/update/`; no protocol and no merge. | [tools/update/README.md](../../tools/update/README.md) |

The Role column is a map, not a manual: each owner README and protocol reference owns the exact
shape, commands and refusals.

## Startup

Startup is explicit command metadata, separate from canonical tool order. A static `[[commands]]`
entry in `tool.toml` declares `startup_order`; presence is the startup obligation. The kernel
validates the values (positive integers, globally unique across tool manifests and kernel steps;
a collision with kernel `spec` at 40 fails) before dispatch and owns the generated read-only
`startup` view, the sole ordered checklist. `spec` remains the capability inventory and has no
`startup` array or `startup_order`.

- **Owner READMEs** own each step's procedure and failure response through a `## Start` section
  (`STARTUP-2`). Tool commands point to `tools/<name>/README.md#start`; the kernel-owned `spec`
  step (order 40) points to `tools/README.md#start`; its owner document also has `## Start`.
- **The kernel** owns the `startup` view and the kernel-owned `spec` step. `check` declares its
  own root command as startup step 30 in `tools/check/tool.toml`.
- **`check`** owns `STARTUP-1` (static declaration structure, uniqueness including kernel steps,
  and no `startup_order` in protocol manifests), `STARTUP-2` (tool and kernel-step owner
  `## Start` sections) and `ROUTE-4` (the AGENTS Start step requires
  `python tools/tools.py startup` and its ascending order). Invalid declarations fail kernel
  discovery with exit 2 for ordinary dispatched commands (`--version` and `version` run before
  discovery).
- **`AGENTS.md`** keeps the fixed three-step boot: read the page and router; run `startup`, read
  each tool step's owner README `## Start` and the kernel `spec` step in `tools/README.md`, then
  carry out the steps in ascending order; use skills when matched. Conditional procedures belong
  in Work or the owner READMEs, not Start.

Current knowledge order: 30 `check`, 40 `spec`, 50 `update notice`. `library` and `figures` have
no startup command. See [architecture](architecture.md#root-views-and-startup-order) and
[ADR 0021](../decisions/0021-explicit-startup-order.md).

## Areas and classes

`vault/` is the reader-facing Obsidian vault: a real authored-content directory opened directly by
the owner, not a projection or copy. It contains the two content areas below; the repository root
is the agent workbench and is not opened as a vault. Obsidian's local `vault/.obsidian/` state and
`vault/.trash/` are ignored and are not repository records. Reading needs no plugin, MCP
server or sync service.

| Path | Class | Owner | Rule |
|---|---|---|---|
| `vault/library/entries/` | authored knowledge entries, instance-owned | library | Flat: one `<KNW…>.md` per entry, no topic folders. Written through `library new`. No status field. |
| `vault/library/journal/` | append-only editorial events, instance-owned | library | One `events.tsv`; rows appended only by lifecycle commands, never hand-edited. State is its fold. |
| `vault/library/catalog/` | generated views | library | `index.md`, `contents.md`, `topics/*.md`, `terms.md`; regenerated by `library index` and lifecycle commands. Read, never hand-edit. |
| `vault/figures/` | generated figure packages, instance-owned | figures | One flat `<KNW…>/` per live entry: `figures.py`, PNG/SVG pairs, optional `.drawio`. Rebuilt with `figures build`, checked statically by `figures check`, bound to the chapter's `library verify`. |
| `.agents/skills/` | method assets, template-owned | not an area | Self-contained skill packages discovered by the harness; no commands, no area, not tools. The package contract is [skills.md](skills.md). |
| `tmp/` | disposable scratch and caches | tmp | `tmp/scratch/SCR…/` and `tmp/cache/<tool>/`; gitignored. |
| `vault/.obsidian/`, `vault/.trash/` | local Obsidian app state | Obsidian (reader) | Ignored; never tracked, merged, a deliverable or a secret store. Reading works without them. |

Search has no row because it owns no area or class: `library search` reads `vault/library/entries/`
through `library` and produces no stored artifact. The command contract is
[tools/library/README.md](../../tools/library/README.md); the answer method is
[search-workflow](../../.agents/skills/search-workflow/SKILL.md). Research likewise owns no area or
record: its brief, source ledger and evidence map live in disposable scratch, and the method is
[research-workflow](../../.agents/skills/research-workflow/SKILL.md).

## Ownership

- Each tool owns its area, commands and checks; it does not import another tool's internals.
- The command line is part of the interface: stdout is the answer, stderr is why there is no
  answer, and exits 0/1/2/3 mean result, negative verdict, unable to produce a result and
  refusal. Event lines follow the [output contract](output-contract.md); the kernel writes the
  root prefix once and a tool never includes it. Version surfaces print the `v`-prefixed
  release tag.
- Every write has one owner and one deterministic location: entries, figure packages and views in
  the owning area under `vault/`, regenerable tool output under `tmp/cache/<tool>/`; the repository
  root is authored-only apart from the content directory `vault/` and runtime `tmp/`. Tool output
  is not a place to store durable work.
- `library` is the sole knowledge owner: entries, journal and catalog views stay together because
  neither a view nor an event history has authority apart from the entries it relates to. There is
  no independent catalog owner, second index or second knowledge area.
- `figures` owns `vault/figures/` as a separate generated asset area; it has no editorial lifecycle,
  no figure catalog and no separate evidence store. The chapter's `library verify` binds its
  package through the chapter material digest ([ADR 0012](../decisions/0012-verified-chapters-bind-their-figure-package.md)).
- `library` is the only protocol-owning tool. Its fixed `knowledge-entry` protocol is declared in
  [tools/library/protocol.toml](../../tools/library/protocol.toml) and
  [tools/library/stm.md](../../tools/library/stm.md); state is the journal fold, not a field.
  There is no generic state tool or state engine and no task, handoff, succession, session or
  optional-tool area. Every tool shipped here is required.
- `library search` is a read-only command over existing entries, not a tool, area or catalog
  class. It writes no entry, journal row, `updated_at`, lock, catalog page, query log or state.
- Skills are method assets, not tools: `research-workflow`, `text-workflow`, `figure-workflow`,
  `search-workflow`, `state-transition-matrix` and `subagent-workflow`. They own no area, state or
  commands; a harness discovers them and [skills.md](skills.md) owns the package contract.
- `tmp` is disposable and gitignored; `update` owns no area and writes only under
  `tmp/cache/update/`. Its network work is bounded by `max_retries` extra attempts per network
  operation and one shared `total_timeout_seconds` deadline
  ([ADR 0020](../decisions/0020-bound-update-retries-with-an-invocation-deadline.md)). A
  generated view is a convenience over its owner; when it disagrees with its owner command, run
  the command rather than editing the view.
- The reader boundary is part of the layout: `vault/` is the only directory registered as an
  Obsidian vault, the tools write it directly, and no export or projection step exists. See
  [ADR 0015](../decisions/0015-the-vault-is-a-dedicated-content-directory.md).

## Ownership and update

- **Template-owned:** `tools/`, `tests/`, `docs/`, `.agents/skills/`, `.github/`, the vault boundary
  and root policy (`README.md`, `AGENTS.md`, `LICENSE`, `.gitattributes`, `.gitignore`,
  `pytest.ini`, `VERSION`). An update takes the new release's version; local template edits are
  re-applied deliberately.
- **Instance-owned:** `config.toml` (including `[tools.figures]`),
  `vault/library/entries/`, `vault/library/journal/` and `vault/figures/`. An update never
  overwrites them; merge `config.toml` by hand.
- **Generated:** `vault/library/catalog/`; never merge or hand-edit it, regenerate with
  `library index`.
- **Local reader state:** `vault/.obsidian/`, `vault/.trash/`; ignored, never merged, never
  authoritative.
- **Runtime:** `tmp/` is never copied or merged.

The merge steps, migrations and failure procedure are owned by
[apply a template update](../how-to/apply-template-update.md).
