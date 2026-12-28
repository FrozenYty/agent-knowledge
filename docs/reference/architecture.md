# System map

This page is the stable map of the workspace: what the layers are, which tools exist and where
each owner's contract lives. It does not repeat command tables, schemas or owner rules; those
belong to the owner README beside each tool. `python tools/tools.py spec` is the machine-readable
capability inventory; `python tools/tools.py startup` and `python tools/tools.py finish` are the
ordered Startup and Finish phase views; `python tools/tools.py check` is the green gate. The
[Start and finish lifecycle](lifecycle.md) owns phase admission and the complete current tables.

## Root

```text
agent-knowledge/
├── AGENTS.md                the checkout-run knowledge workspace contract
├── README.md                what the library is and how to enter it
├── VERSION                  release tag this template checkout is based on
├── config.toml              host name, internal command, ID prefixes, optional figure settings, update source
├── vault/                   the reader-facing Obsidian vault; open THIS directory
│   ├── library/             one knowledge area, owned by library
│   │   ├── entries/         authored knowledge entries: flat, one KNW ID per file
│   │   ├── catalog/         generated views: index, contents, topics, terms
│   │   └── journal/         append-only editorial events: events.tsv
│   └── figures/             generated figure packages, owned by figures; instance-owned
│       └── <KNW…>/          flat package: figures.py, PNG/SVG pairs, optional .drawio
├── .agents/
│   └── skills/              template-owned method assets; not tools, no area
│       ├── research-workflow/      evidence brief, source ledger and evidence map before authoring
│       ├── text-workflow/          chapter form, quality bar, review briefs and editorial method
│       ├── figure-workflow/        figure design, style, engines and visual review
│       ├── search-workflow/        local-library search, verified-first reading and cited answers
│       ├── state-transition-matrix/  basic skill for a complete event-by-state matrix
│       └── subagent-workflow/        basic skill for lead/worker delegation and integration
├── docs/                    explanation, reference, how-to, decisions and roadmap
├── tools/                   programs, source only
│   ├── tools.py             thin CLI entry; resolves the checkout root
│   ├── kernel.py            root-bound Kernel/Context: discovery, validation, dispatch, root views
│   ├── lib.py               pure time, ID, Markdown and code-loader helpers; relative vault names
│   ├── host/                foundation tool
│   ├── check/               aggregate check and repository contracts
│   ├── figures/             generated figure packages: helpers, build and static checks
│   ├── library/             knowledge entries, journal, catalog, search and protocols
│   ├── tmp/                 scratch and caches
│   └── update/              release status, cached notice with bounded retries and snapshot downloads
├── tests/                   behavior suite; in-process CLI + small real-process contract
├── pytest.ini               test configuration; caches under tmp/cache
└── tmp/                     runtime scratch and tool output, gitignored
```

`vault/` is the **real content directory** the owner opens in Obsidian. It is not a projection,
export or copy: `library` and `figures` write these files directly, and Obsidian refreshes external
edits. The repository root is the agent workbench (tools, tests, docs, runtime scratch) and is not
registered as an Obsidian vault. No server, plugin, MCP connection or sync service is needed to
read. Obsidian's local `vault/.obsidian/` state and `vault/.trash/` are ignored and are never
part of the repository ([ADR 0015](../decisions/0015-the-vault-is-a-dedicated-content-directory.md)).

`vault/library/entries/`, `vault/library/journal/` and `vault/figures/` may be absent in a pristine
clone; absence means an empty set. No `.gitkeep` is used, and the owning commands create the
directories and packages when needed. `vault/library/catalog/` is generated and never hand-edited;
`figures new` creates `vault/figures/<KNW…>/` for a live entry and does not create a placeholder
figure. Catalog presentation follows the [view format](view-format.md) (ADR 0023): `index.md` and
`terms.md` are record inventory tables built with the shared `lib.table_cell`, `lib.table_markup`
and `lib.table_row` helpers (link and bold cells use `table_markup`), while `contents.md` and
`topics/<topic>.md` stay narrative summary lists; `journal/events.tsv` and `library` command
output keep their own layouts.

## Layers

```text
host            root-bound filesystem, clock and advisory-lock ports
lib             pure time, ID, Markdown and code-loader helpers; relative vault names
kernel          root-bound Kernel/Context: config, discovery, validation, dispatch, root views
tools           discovered from tools/*/tool.toml; receive ctx (current map: the Tools table below)
areas           vault/library, vault/figures, tmp
methods         .agents/skills/ — template-owned assets loaded by the session, not tools
reader          Obsidian opens vault/ directly; no export, projection or rebuild step
```

`host` imports the standard library only and knows no workspace record or tool. `lib` has no
root, config or host singleton: it keeps pure helpers, relative names and code loading; its
`HostUnavailable` alias is an explicit exception type. `kernel` owns one `Kernel(root)` and a
per-invocation `Context`; tools and checks read `ctx.root`, `ctx.config` and `ctx.host` at call
time. No host code knows a tool; no tool imports another tool's internals. A tool receives the
working root through `ctx`; `vault/` is `ctx.root / "vault"`, and tools/checks report paths
relative to `ctx.root`. This is [ADR 0017](../decisions/0017-inject-the-knowledge-root-and-run-tests-in-process.md).

The command line is another cross-cutting interface, not an area. Every stdout and stderr line,
exit code, check finding and summary, label block and version surface follows the
[tool output contract](output-contract.md) (ADR 0019): stdout is the answer, stderr is why
there is no answer, exits 0/1/2/3 mean result, negative verdict, unable to produce a result and
refusal. The kernel writes the root prefix once; tools own their event lines; checks own
findings and summaries; views keep their own layout. User-facing version surfaces print the
`v`-prefixed release tag (`knowledge v0.13.0`, `spec.version` `"v0.13.0"`), read through
`lib.root_version(path)`.

Every tool is discovered from `tools/<name>/tool.toml`. All tools in this workspace are required.
Every tool declares a protocol posture in its manifest. `library` is the only protocol owner:
its manifest declares `protocol = "protocol.toml"` for the single fixed `knowledge-entry`
protocol; every other tool, including `figures`, declares `protocol = "none"`. The kernel validates
the protocol declaration and requires the declared file to exist; the protocol itself is defined
and enforced by the owning library. This workspace has no generic state engine, state tool, task or
handoff queue, session registry or optional tool.

`tests/` runs the kernel in-process by default against a normalized temporary copy and keeps a
small real-process contract suite; see [tests/README.md](../../tests/README.md). `python
tools/tools.py check` remains the fast structural gate; `python -B -m pytest -q -n 8` is the
full behavior gate.

`.agents/skills/` holds six method assets, not tools. Each skill directory is a self-contained
method package discovered by the harness, not by the kernel; a skill owns no area, declares no
commands and never enables a tool. `research-workflow` builds the evidence base for a new or
substantively changed chapter: a brief, a source ledger and an evidence map in scratch, with gaps,
conflicts and limits handed to the author. `text-workflow` owns the method for writing, reviewing
and changing the editorial state of a chapter; `figure-workflow` owns figure design, engine choice,
visual style, generation and visual review. The chapter methods meet at the chapter and its
`library verify --note`. `search-workflow` turns `library search` candidates into a cited answer
from the local library; it is not external research and uses no STM. `state-transition-matrix` and
`subagent-workflow` are the two generic basic skills. The package contract is
[skills.md](skills.md), not a second skill catalogue.

The canonical tool order is derived from the manifests:

1. **Foundation tools** declare `base_order`; they come first, ascending (`host` = 10,
   `check` = 20).
2. **Other required tools** follow alphabetically by name: `figures`, `library`, `tmp`, `update`.

The same order is used by `spec`, `--help`, this table, [README.md](../../README.md) and
[roles.md](roles.md); `[ids.prefixes]` and `[tools.<name>]` in `config.toml` follow the same
order where a tool appears. `ARCH-1` checks documented tool tables and `ARCH-2` checks every
tool's owner README; `STARTUP-1`/`FINISH-1` check static phase declarations (including protocol-
manifest rejection, kernel-step collisions and finish read-only rules), `STARTUP-2`/`FINISH-2`
check tool and kernel-step owner `## Start`/`## Finish` sections, and `ROUTE-4`/`ROUTE-5` check
the AGENTS Start and Finish boots. The ownership map, area classes and update-ownership rules
are in [roles.md](roles.md).

## Start and finish lifecycle and root views

The kernel exposes three read-only root views in addition to tool commands:

- `python tools/tools.py spec` is the **capability inventory**: enabled tools and commands,
  params, version and root, as JSON. It carries no `startup` or `finish` array and no
  `startup_order` or `finish_order` field; its shape is unchanged by either phase.
- `python tools/tools.py startup` is the **Startup** phase view: the unconditional pre-work
  context and baseline checklist. It takes no arguments, runs no tool command or handler
  (discovery still imports tool modules and calls their `extra_commands(ctx)` where defined),
  and prints startup steps in ascending numeric order with order, copyable command, step
  summary and owner pointer (`tools/<name>/README.md#start`; kernel `spec` points to
  `tools/README.md#start`).
- `python tools/tools.py finish` is the **Finish** phase view: the unconditional pre-report
  closure checklist. It takes no arguments, runs no tool command or handler, is strictly
  read-only over authored files and records, and prints finish steps in ascending order with
  the same format and owner pointers (`tools/<name>/README.md#finish`). `startup` and `finish`
  are distinct views; neither includes the other's steps. Root `--help` still lists tools only;
  `startup` and `finish` are views, not tools. The [lifecycle reference](lifecycle.md) owns the
  admission tests and exact current tables, and the [output contract](output-contract.md) shows
  the exact default outputs.

A static `[[commands]]` entry in `tool.toml` may declare `startup_order`;
`finish_order` is separate metadata in its own namespace. Presence is the phase obligation;
there is no separate phase flag. A command may carry both (only `check` does today). Each value
is a positive integer, not a boolean, unique within its phase across all tool manifests, disabled
optional tools (none ship in this template) and kernel steps; gaps of 10 are recommended. Orders
are allowed only on static `tool.toml` commands: a dynamic command from `extra_commands` or a
`protocol.toml` command cannot declare either. Every phase command has no required params and
requires no session (`requires_session` is absent or false on this surface). Every finish command
has `mutates = false`; optional-tool
startup commands also have `mutates = false`; a required-tool startup command may write only
disposable cache (`update notice` is the only such step, writing
`tmp/cache/update/notice.toml`). A boolean, zero/negative value, required params, session
requirement or forbidden mutation is rejected. Kernel discovery validates declarations before
dispatch and exits 2 on an invalid or colliding value; `STARTUP-1`/`FINISH-1` check the static
rules, including protocol manifests and kernel-step collisions. `STARTUP-2`/`FINISH-2` require
owner `## Start`/`## Finish` sections.

`spec` has no manifest, so the kernel owns its startup entry in `KERNEL_STARTUP_STEPS` at order
40, with summary "Show enabled commands for this instance." and owner
`tools/README.md#start`. `KERNEL_FINISH_STEPS` is empty: there are no kernel-owned finish steps.
`check` is a normal root command in `tools/check/tool.toml` at startup order 30 and finish order
10. The current knowledge orders are:

| Startup order | Step | Owner |
|---:|---|---|
| 30 | `check` | `tools/check/README.md#start` |
| 40 | `spec` | `tools/README.md#start` |
| 50 | `update notice` | `tools/update/README.md#start` |

| Finish order | Step | Owner |
|---:|---|---|
| 10 | `check` | `tools/check/README.md#finish` |

`library`, `figures`, `host` and `tmp` declare no phase command, and this template has no
optional tools, state or handbook. The shared workspace template prints startup 10 `state read`,
20 `handbook routes`, 30 `check`, 40 `spec`, 50 `update notice` by default, with optional
identity rows (`identity read` 15, `identity check` finish 30) and optional memory rows
(`memory list` 25, `memory check` finish 20); its default finish is 10 `check`.

The explicit orders are not canonical tool order and not TOML key order. Every tool declaring a
startup or finish command has the matching owner README section, and every kernel-owned step's
owner document has one (`STARTUP-2`/`FINISH-2`); currently only `tools/README.md` owns a kernel
step (`spec`). Owner documents own procedures and failure responses. `AGENTS.md` keeps a fixed
three-step Start: read the page and router; run `startup`, read each tool step's owner README
`## Start` and the kernel `spec` step in `tools/README.md`, carry out the steps in ascending
order; use skills when matched. Its Finish begins with the generated `finish` view, reads each
step's owner README `## Finish`, carries out the steps in ascending order and reports failed
steps, then keeps the conditional pytest, skill `Done when`, status and report rules. `ROUTE-4`
and `ROUTE-5` check the numbered AGENTS Start and Finish steps contain `python tools/tools.py
startup` / `finish` and "ascending order". This template has no handbook route, so there is no
workspace `ROUTE-3` clause. [ADR 0021](../decisions/0021-explicit-startup-order.md) introduced
explicit startup order; [ADR 0022](../decisions/0022-two-phase-lifecycle.md) adds the symmetric
finish view and two-phase contract. TOML key order inside a table is not normative; only
semantic arrays/tables/config order is, and no field-order rule or check exists.

## Tools

| Tool | Responsibility | Owner document |
|---|---|---|
| host | Base ports: filesystem, clock and advisory lock | [tools/host/README.md](../../tools/host/README.md) |
| check | Aggregate check; docs, links, caches, skill, tool-order and start/finish-contract rules | [tools/check/README.md](../../tools/check/README.md) |
| figures | Generated figure packages under `vault/figures/<KNW…>/`: build, static checks and chapter references | [tools/figures/README.md](../../tools/figures/README.md) |
| library | Knowledge entries, append-only journal, generated catalog and read-only search; owns the knowledge-entry protocol | [tools/library/README.md](../../tools/library/README.md) |
| tmp | Managed disposable scratch and tool-owned caches | [tools/tmp/README.md](../../tools/tmp/README.md) |
| update | Template release status, success-only cached notice (startup step 50) with bounded retries and snapshot downloads; owns no area | [tools/update/README.md](../../tools/update/README.md) |

The command reference, record fields, chapter floor, search grammar, figure package rules and
check codes are owned by those READMEs and the method skills; the
[quality model](../explanation/quality-model.md) explains how they fit together. Connections —
prerequisites, next links and routes — and personal study are later stages; v0.4 added read-only
search and v0.5 adds the vault boundary and research method without changing search or the entry
protocol.

## File classes

| Class | Examples | Tracked | Mutability |
|---|---|---|---|
| authored policy | `README.md`, `AGENTS.md`, docs, ADRs | yes | reviewed; template-owned |
| method asset | `.agents/skills/*/` | yes | template-owned; loaded by the session |
| authored entry | `vault/library/entries/<KNW…>.md` | yes | instance-owned; changed through the library contract; no status field |
| editorial journal | `vault/library/journal/events.tsv` | yes, once an event exists | instance-owned; append-only through lifecycle commands |
| generated view | `vault/library/catalog/` | yes | regenerated by `library index` and lifecycle commands |
| figure package | `vault/figures/<KNW…>/` | yes | instance-owned; rebuilt with `figures build`; bound to `library verify` |
| runtime scratch | `tmp/scratch/SCR…/NOTE.md`, `tmp/index.md` | no | disposable |
| tool output | `tmp/cache/<tool>/` | no | tool-owned; delete freely |
| local reader state | `vault/.obsidian/`, `vault/.trash/` | no | Obsidian-owned; ignore; never a deliverable or secret store |

A template update takes template-owned paths from the new release, never overwrites the
instance-owned entries, journal or figure packages, and regenerates the catalog. Moving from the
pre-v0.5 root layout is a one-time migration; the [roles](roles.md) ownership table is the merge
policy and the procedure is [apply a template update](../how-to/apply-template-update.md).

## Cross-cutting contracts

- [Start and finish lifecycle](lifecycle.md) — normative phase semantics, admission tests,
  current phase tables and the generated `startup`/`finish` views.
- [ADR 0021](../decisions/0021-explicit-startup-order.md) — explicit startup order and its
  generated view (the startup phase remains; extended by ADR 0022).
- [ADR 0022](../decisions/0022-two-phase-lifecycle.md) — symmetric Start/Finish lifecycle,
  `finish_order`, the finish view and the AGENTS Finish step.
- [AGENTS.md](../../AGENTS.md) — the session-facing contract.
- [explanation/philosophy.md](../explanation/philosophy.md) — why the design is shaped this way.
- [explanation/tool-design.md](../explanation/tool-design.md) — entries, views, journal, figures, read-only search, research and the kernel.
- [explanation/quality-model.md](../explanation/quality-model.md) — check floor, figure contract, quality bar, review and `verified`.
- [reference/time.md](time.md) — the timestamp spellings and their roles.
- [reference/ids.md](ids.md) — ID shape, ordering and allocation.
- [reference/concepts.md](concepts.md) — vocabulary.
- [reference/output-contract.md](output-contract.md) — the CLI interface: streams, exit codes,
  event grammar, structured formats and version display (ADR 0019).
- [reference/view-format.md](view-format.md) — generated view families, the catalog tables, the
  narrative-list exception and the shared cell grammar (ADR 0023).
- [reference/roles.md](roles.md) — tools, areas and owners.
- [reference/skills.md](skills.md) — the skill package contract.
- [how-to/open-in-obsidian.md](../how-to/open-in-obsidian.md) — open `vault/` directly and read without a projection or plugin.
- [how-to/write-a-knowledge-file.md](../how-to/write-a-knowledge-file.md) — chapter research, text and editorial lifecycle.
- [how-to/make-a-figure.md](../how-to/make-a-figure.md) — figure package, build, embed and visual review.
- [research-workflow SKILL.md](../../.agents/skills/research-workflow/SKILL.md) — evidence brief, sources, conflicts and limits before authoring.
- [search-workflow SKILL.md](../../.agents/skills/search-workflow/SKILL.md) — local-library search and citation method.
- [tools/library/README.md](../../tools/library/README.md) — knowledge entry, journal, catalog and search contract.
- [tools/figures/README.md](../../tools/figures/README.md) — figure package, engine and check contract.
- [tools/update/README.md](../../tools/update/README.md) — release, notice, bounded
  retry/deadline and snapshot contract ([ADR 0020](../decisions/0020-bound-update-retries-with-an-invocation-deadline.md)).
