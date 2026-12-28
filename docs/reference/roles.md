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
| check | required (foundation) | — | Aggregate gate; docs, links, caches, skill, tool-order, start/finish-contract and AGENTS-boot rules. | [tools/check/README.md](../../tools/check/README.md) |
| figures | required | `vault/figures/` | Generated figure packages: build, static checks and chapter references; owns the figure artifact contract. | [tools/figures/README.md](../../tools/figures/README.md) |
| library | required | `vault/library/` | Knowledge entries, append-only journal, generated catalog and read-only search; owns the knowledge-entry protocol. | [tools/library/README.md](../../tools/library/README.md) |
| tmp | required | `tmp/` | Disposable scratch entries and tool-owned caches. | [tools/tmp/README.md](../../tools/tmp/README.md) |
| update | required | — | Reports template release status, prints a success-only cached notice as startup step 50 with silent retries bounded by one shared network deadline and downloads `from`/`to` snapshots under `tmp/cache/update/`; declares no finish step; no protocol and no merge. | [tools/update/README.md](../../tools/update/README.md) |

The Role column is a map, not a manual: each owner README and protocol reference owns the exact
shape, commands and refusals.

## Start and finish phases

Startup is the unconditional pre-work phase (context and baseline); Finish is the unconditional
pre-report closure phase and is strictly read-only over authored files and records. They are
distinct generated read-only root views. Orders are explicit per-phase command metadata, separate
from canonical tool order: a static `[[commands]]` entry may declare `startup_order` and/or
`finish_order`. Each phase has its own positive-integer namespace, unique across tool manifests
and kernel steps; a command may serve both (only `check` does). The kernel validates before
dispatch and owns the generated views. `spec` remains the capability inventory with no
`startup`/`finish` array or order fields.

- **Owner READMEs** own each step's procedure and failure response through `## Start` and
  `## Finish` (`STARTUP-2`, `FINISH-2`). Tool commands point to
  `tools/<name>/README.md#start` / `#finish`; the kernel-owned `spec` step (startup order 40)
  points to `tools/README.md#start`. There is no kernel finish step.
- **The kernel** owns the `startup` and `finish` views and the `spec` startup step;
  `KERNEL_FINISH_STEPS` is empty. `check` declares its own root command at startup order 30 and
  finish order 10 in `tools/check/tool.toml`.
- **`check`** owns `STARTUP-1`/`FINISH-1` (static declarations, per-phase uniqueness including
  kernel steps, no required params/session, finish read-only and optional-startup read-only
  rules, no protocol-manifest orders), `STARTUP-2`/`FINISH-2` (owner README sections) and
  `ROUTE-4`/`ROUTE-5` (the AGENTS Start and Finish steps require
  `python tools/tools.py startup` / `finish` and ascending order). Invalid declarations fail
  kernel discovery with exit 2 for ordinary dispatched commands (`--version` and `version` run
  before discovery).
- **`AGENTS.md`** keeps the fixed three-step Start. Its Finish begins with the finish view, reads
  each step's owner README `## Finish`, carries out the steps in ascending order and reports a
  failed finish step, then keeps the conditional pytest, skill `Done when`, status and report
  rules. Conditional procedures belong in Work or the owner READMEs, not Start.

Current knowledge order: startup 30 `check`, 40 `spec`, 50 `update notice`; finish 10 `check`.
`library`, `figures`, `host` and `tmp` have no phase command, and this template has no optional
tools, state or handbook. The shared workspace template adds optional read-only identity rows
(`identity read` startup 15, `identity check` finish 30) and memory rows (`memory list` startup
25, `memory check` finish 20); its default startup is 10/20/30/40/50 and default finish 10
`check`. See [architecture](architecture.md#start-and-finish-lifecycle-and-root-views),
[lifecycle](lifecycle.md), [ADR 0021](../decisions/0021-explicit-startup-order.md) and
[ADR 0022](../decisions/0022-two-phase-lifecycle.md).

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
| `vault/library/catalog/` | generated views | library | `index.md`, `contents.md`, `topics/*.md`, `terms.md`; regenerated by `library index` and lifecycle commands. Read, never hand-edit. `index.md` and `terms.md` are tables; `contents.md` and topic pages stay narrative lists ([view format](view-format.md)). |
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
  the command rather than editing the view. Generated view presentation follows the
  [view format](view-format.md): record inventory views are tables, `contents.md` and topic pages
  stay narrative lists, and the journal TSV and command output keep their own layouts.
- Start and finish are trigger/obligation phases, not record states: no phase STM, footer or
  config phase switch exists. Finish is strictly read-only, optional-tool startup is read-only,
  and only required `update notice` writes its disposable cache.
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
