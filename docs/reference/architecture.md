# System map

This page is the stable map of the workspace: what the layers are, which tools exist, and where
each tool's own documentation lives. It does not repeat command tables or schemas; those belong
to the owner document beside the tool. `python tools/tools.py spec` is the machine-readable
source for commands.

## Root

```text
agent-knowledge/
├── AGENTS.md                the checkout-run knowledge workspace contract
├── README.md                what the library is and how to enter it
├── VERSION                  release tag this template checkout is based on
├── config.toml              host name, internal command, ID prefixes, update source
├── .agents/
│   └── skills/              template-owned method assets; not tools, no area
│       ├── knowledge-lifecycle/   chapter form, quality bar, review briefs and lifecycle method
│       ├── state-transition-matrix/  basic skill for a complete event-by-state matrix
│       └── subagent-workflow/        basic skill for lead/worker delegation and integration
├── docs/                    explanation, reference, how-to, decisions and roadmap
├── tools/                   programs, source only
│   ├── tools.py             kernel: discovery, validation, dispatch
│   ├── lib.py               shared time, ID and Markdown helpers
│   ├── host/                foundation tool
│   ├── check/               aggregate check
│   ├── library/             knowledge entries, journal and generated catalog
│   │   ├── protocol.toml    knowledge-entry protocol declaration
│   │   ├── stm.md           knowledge-entry state-transition matrix
│   │   └── chapter.toml     machine-readable chapter skeleton contract
│   ├── tmp/                 scratch and caches
│   └── update/              release status and snapshot downloads
├── library/                 one knowledge area, owned by library
│   ├── entries/             authored knowledge entries: flat, one KNW ID per file
│   ├── catalog/             generated views: index, contents, topics, terms
│   └── journal/             append-only editorial events: events.tsv
├── tests/                   behavior suite
├── pytest.ini               test configuration; caches under tmp/cache
└── tmp/                     runtime scratch and tool output, gitignored
```

`library/entries/` and `library/journal/` may be absent in a pristine clone; absence means an
empty set. No `.gitkeep` is used, and the owning commands create the directories when needed.
`library/catalog/` is generated and never hand-edited.

## Layers

```text
host            filesystem, clock and advisory-lock ports
lib / kernel    shared time, ID, Markdown helpers; discovery and dispatch
tools           discovered from tools/*/tool.toml (current map: the Tools table below)
areas           library, tmp
methods         .agents/skills/ — template-owned assets loaded by the session, not tools
```

`host` imports the standard library only and knows no workspace record or tool. `lib` depends on
`host`; tools depend on both. No host code knows a tool; no tool imports another tool's
internals.

Every tool is discovered from `tools/<name>/tool.toml`. All tools in this workspace are required.
Every tool declares a protocol posture in its manifest. `library` is the only protocol owner:
its manifest declares `protocol = "protocol.toml"` for the single fixed `knowledge-entry`
protocol; every other tool declares `protocol = "none"`. The kernel validates the protocol
declaration and requires the declared file to exist; the protocol itself is defined and enforced
by the owning library. This workspace has no generic state engine, state tool, task or handoff
queue, session registry or optional set.

`.agents/skills/` holds method assets, not tools. Each skill directory is self-contained and is
discovered by the harness, not by the kernel; a skill owns no area, declares no commands and
never enables a tool. `knowledge-lifecycle` owns the method for writing, reviewing and changing
the editorial state of a chapter; `state-transition-matrix` is the generic basic skill for
writing and checking a complete event-by-state matrix.
`subagent-workflow` is the generic basic skill for delegating independent work to subagents,
keeping write scopes disjoint, reviewing evidence and integrating as lead. It creates no tool,
area, task or state record; knowledge work still takes its acceptance from the owning skill.

The canonical tool order is derived from the manifests:

1. **Foundation tools** declare `base_order`; they come first, ascending (`host` = 10,
   `check` = 20).
2. **Other required tools** follow alphabetically by name.

The same order is used by `spec`, `--help`, this table, [README.md](../../README.md) and
[roles.md](roles.md); `[ids.prefixes]` and `[tools.<name>]` in `config.toml` follow the same
order where a tool appears. `ARCH-1` checks documented tool tables and `ARCH-2` checks every
tool's owner README.

## Tools

| Tool | Responsibility | Owner document |
|---|---|---|
| host | Base ports: filesystem, clock and advisory lock | [tools/host/README.md](../../tools/host/README.md) |
| check | Aggregate check; docs, links, caches and tool-order contracts | [tools/check/README.md](../../tools/check/README.md) |
| library | Knowledge entries, append-only journal and generated catalog; owns the knowledge-entry protocol | [tools/library/README.md](../../tools/library/README.md) |
| tmp | Managed disposable scratch and tool-owned caches | [tools/tmp/README.md](../../tools/tmp/README.md) |
| update | Template release status and snapshot downloads; owns no area | [tools/update/README.md](../../tools/update/README.md) |

`figures` is planned as the next required tool and will own `figures/`; see [roadmap](../roadmap.md).
Connections — prerequisites, next links and routes — are a later stage.

## Knowledge area and file classes

`library` is the one knowledge owner. Its area has three class directories: authored entries,
generated catalog views and the append-only journal. They stay together because a view or an
event history has no authority apart from the entries it relates to, and one owner means one
freshness check and one writer.

| Class | Examples | Tracked | Mutability |
|---|---|---|---|
| authored policy | README, AGENTS, docs, ADRs | yes | reviewed; template-owned |
| method asset | `.agents/skills/knowledge-lifecycle/`, `.agents/skills/state-transition-matrix/`, `.agents/skills/subagent-workflow/` | yes | template-owned; loaded by the session |
| authored entry | `library/entries/<KNW…>.md` | yes | instance-owned; changed through the library contract; git history and `updated_at`; no status field |
| editorial journal | `library/journal/events.tsv` | yes, once a first event exists | instance-owned; append-only through lifecycle commands; never hand-edited |
| generated view | `library/catalog/index.md`, `contents.md`, `topics/*.md`, `terms.md` | yes | regenerated by `library index` and lifecycle commands |
| runtime scratch | `tmp/scratch/SCR…/NOTE.md`, `tmp/index.md` | no | disposable |
| tool output | `tmp/cache/<tool>/` | no | tool-owned; delete freely |

A template update takes template-owned paths from the new release, never overwrites the
instance-owned entries or journal, and regenerates the catalog; see
[apply a template update](../how-to/apply-template-update.md).

## Knowledge-entry protocol and contracts

- [tools/library/protocol.toml](../../tools/library/protocol.toml) declares the single
  `knowledge-entry` protocol: three states (`drafted`, `verified`, `retired`), four events
  (`verify`, `revise`, `retire`, `restore`), initial `drafted`, no terminal state, and the
  command mapping. State is derived from the journal fold; there is no status field.
- [tools/library/stm.md](../../tools/library/stm.md) is the complete event-by-state matrix in the
  `state-transition-matrix` skill's format.
- [tools/library/chapter.toml](../../tools/library/chapter.toml) is the machine-readable chapter
  skeleton used by `library check` and `library verify`; it checks readiness, not quality.
- `.agents/skills/knowledge-lifecycle/references/` holds the human-facing
  [chapter form](../../.agents/skills/knowledge-lifecycle/references/chapter.md),
  [quality bar](../../.agents/skills/knowledge-lifecycle/references/quality.md) and
  [review briefs](../../.agents/skills/knowledge-lifecycle/references/review.md). These are
  method resources, not docs pages.
- [tools/library/README.md](../../tools/library/README.md) is the owner contract for fields,
  commands, journal rows, catalog views, gates and check rules.

## Cross-cutting contracts

- [AGENTS.md](../../AGENTS.md) — the session-facing contract.
- [explanation/philosophy.md](../explanation/philosophy.md) — why the design is shaped this way.
- [explanation/tool-design.md](../explanation/tool-design.md) — entries, views, journal and the kernel.
- [explanation/quality-model.md](../explanation/quality-model.md) — check floor, quality bar, review and `verified`.
- [reference/time.md](time.md) — the timestamp spellings and their roles.
- [reference/ids.md](ids.md) — ID shape, ordering and allocation.
- [reference/concepts.md](concepts.md) — vocabulary.
- [reference/roles.md](roles.md) — tools, areas and owners.
- [tools/library/README.md](../../tools/library/README.md) — knowledge entry, journal and catalog contract.
- [tools/update/README.md](../../tools/update/README.md) — release contract.
