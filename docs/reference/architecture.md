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
├── config.toml              host name, internal command, ID prefixes, optional figure settings, update source
├── .agents/
│   └── skills/              template-owned method assets; not tools, no area
│       ├── text-workflow/          chapter form, quality bar, review briefs and editorial method
│       ├── figure-workflow/        figure design, style, engines and visual review
│       ├── search-workflow/        local-library search, verified-first reading and cited answers
│       ├── state-transition-matrix/  basic skill for a complete event-by-state matrix
│       └── subagent-workflow/        basic skill for lead/worker delegation and integration
├── docs/                    explanation, reference, how-to, decisions and roadmap
├── tools/                   programs, source only
│   ├── tools.py             kernel: discovery, validation, dispatch
│   ├── lib.py               shared time, ID and Markdown helpers
│   ├── host/                foundation tool
│   ├── check/               aggregate check
│   ├── figures/             generated figure packages: dual-engine helpers and static checks
│   │   ├── figure_style.py  shared matplotlib semantic style
│   │   ├── figure_drawio.py  draw.io export and layout helper
│   │   └── figure_template.py  generator scaffold copied by `figures new`
│   ├── library/             knowledge entries, journal, generated catalog and read-only search
│   │   ├── library_search.py  read-only candidate search, ranking and snippets
│   │   ├── protocol.toml    knowledge-entry protocol declaration
│   │   ├── stm.md           knowledge-entry state-transition matrix
│   │   └── chapter.toml     machine-readable chapter skeleton and figure floor
│   ├── tmp/                 scratch and caches
│   └── update/              release status and snapshot downloads
├── library/                 one knowledge area, owned by library
│   ├── entries/             authored knowledge entries: flat, one KNW ID per file
│   ├── catalog/             generated views: index, contents, topics, terms
│   └── journal/             append-only editorial events: events.tsv
├── figures/                 generated figure packages, owned by figures; instance-owned
│   └── <KNW…>/              flat package: figures.py, PNG/SVG pairs, optional .drawio
├── tests/                   behavior suite
├── pytest.ini               test configuration; caches under tmp/cache
└── tmp/                     runtime scratch and tool output, gitignored
```

`library/entries/`, `library/journal/` and `figures/` may be absent in a pristine clone; absence means
an empty set. No `.gitkeep` is used, and the owning commands create the directories and packages
when needed. `library/catalog/` is generated and never hand-edited; `figures new` creates
`figures/<KNW…>/` for a live entry and does not create a placeholder figure.

## Layers

```text
host            filesystem, clock and advisory-lock ports
lib / kernel    shared time, ID, Markdown helpers; discovery and dispatch
tools           discovered from tools/*/tool.toml (current map: the Tools table below)
areas           library, figures, tmp
methods         .agents/skills/ — template-owned assets loaded by the session, not tools
```

`host` imports the standard library only and knows no workspace record or tool. `lib` depends on
`host`; tools depend on both. No host code knows a tool; no tool imports another tool's
internals.

Every tool is discovered from `tools/<name>/tool.toml`. All tools in this workspace are required.
Every tool declares a protocol posture in its manifest. `library` is the only protocol owner:
its manifest declares `protocol = "protocol.toml"` for the single fixed `knowledge-entry`
protocol; every other tool, including `figures`, declares `protocol = "none"`. The kernel validates
the protocol declaration and requires the declared file to exist; the protocol itself is defined and
enforced by the owning library. This workspace has no generic state engine, state tool, task or
handoff queue, session registry or optional set.

`.agents/skills/` holds five method assets, not tools. Each skill directory is self-contained as a
method package and is discovered by the harness, not by the kernel; a skill owns no area, declares
no commands and never enables a tool. The two chapter skills intentionally cross-reference at the
chapter/verify seam. `text-workflow` owns the method for writing, reviewing and changing the
editorial state of a chapter; `figure-workflow` owns figure design, engine choice, visual style,
generation and visual review. They meet at the chapter and its `library verify --note`: the text
author owns chapter text, placement, caption and alt, and the figure review is part of the same
verifier and cold-reader passes, not a separate gate or queue. `search-workflow` is the fifth
method: it turns `library search` candidates into an answer from the local library — classify the
question, build terms, prefer verified material, treat drafts as an explicit gap, read full
sections, cite `KNW… §`, and state editorial labels, conflicts and gaps without writing state. It
is not external research (`research-workflow`) and not authoring (`text-workflow`), and it uses no
STM: search has no persistent state. `state-transition-matrix` is the generic basic skill for
writing and checking a complete event-by-state matrix. `subagent-workflow` is the generic basic
skill for delegating independent work to subagents, keeping write scopes disjoint, reviewing
evidence and integrating as lead. It creates no tool, area, task or state record; knowledge work
still takes its acceptance from the owning chapter skills.

The canonical tool order is derived from the manifests:

1. **Foundation tools** declare `base_order`; they come first, ascending (`host` = 10,
   `check` = 20).
2. **Other required tools** follow alphabetically by name: `figures`, `library`, `tmp`, `update`.

The same order is used by `spec`, `--help`, this table, [README.md](../../README.md) and
[roles.md](roles.md); `[ids.prefixes]` and `[tools.<name>]` in `config.toml` follow the same
order where a tool appears. `ARCH-1` checks documented tool tables and `ARCH-2` checks every
tool's owner README.

## Tools

| Tool | Responsibility | Owner document |
|---|---|---|
| host | Base ports: filesystem, clock and advisory lock | [tools/host/README.md](../../tools/host/README.md) |
| check | Aggregate check; docs, links, caches and tool-order contracts | [tools/check/README.md](../../tools/check/README.md) |
| figures | Generated figure packages under `figures/<KNW…>/`: dual-engine build, static checks and chapter references | [tools/figures/README.md](../../tools/figures/README.md) |
| library | Knowledge entries, append-only journal, generated catalog and read-only search; owns the knowledge-entry protocol | [tools/library/README.md](../../tools/library/README.md) |
| tmp | Managed disposable scratch and tool-owned caches | [tools/tmp/README.md](../../tools/tmp/README.md) |
| update | Template release status and snapshot downloads; owns no area | [tools/update/README.md](../../tools/update/README.md) |

Connections — prerequisites, next links and routes — and personal study are later stages; v0.4 adds
read-only search only.

## Knowledge area and file classes

`library` is the one knowledge owner. Its area has three class directories: authored entries,
generated catalog views and the append-only journal. They stay together because a view or an
event history has no authority apart from the entries it relates to, and one owner means one
freshness check and one writer. `figures` owns a second, separate asset area: generated material
that is not a knowledge record and has no editorial state of its own.

| Class | Examples | Tracked | Mutability |
|---|---|---|---|
| authored policy | README, AGENTS, docs, ADRs | yes | reviewed; template-owned |
| method asset | `.agents/skills/text-workflow/`, `.agents/skills/figure-workflow/`, `.agents/skills/search-workflow/`, `.agents/skills/state-transition-matrix/`, `.agents/skills/subagent-workflow/` | yes | template-owned; loaded by the session |
| authored entry | `library/entries/<KNW…>.md` | yes | instance-owned; changed through the library contract; git history and `updated_at`; no status field |
| editorial journal | `library/journal/events.tsv` | yes, once a first event exists | instance-owned; append-only through lifecycle commands; never hand-edited |
| generated view | `library/catalog/index.md`, `contents.md`, `topics/*.md`, `terms.md` | yes | regenerated by `library index` and lifecycle commands |
| figure package | `figures/<KNW…>/figures.py`, `<stem>.png`, `<stem>.svg`, optional `<stem>.drawio` | yes | instance-owned; rebuilt with `figures build`; statically checked by `figures check`; bound to the chapter's `library verify` |
| runtime scratch | `tmp/scratch/SCR…/NOTE.md`, `tmp/index.md` | no | disposable |
| tool output | `tmp/cache/<tool>/` | no | tool-owned; delete freely |

A template update takes template-owned paths from the new release, never overwrites the
instance-owned entries, journal or figure packages, and regenerates the catalog; see
[apply a template update](../how-to/apply-template-update.md).

## Knowledge-entry protocol and contracts

- [tools/library/protocol.toml](../../tools/library/protocol.toml) declares the single
  `knowledge-entry` protocol: three states (`drafted`, `verified`, `retired`), four events
  (`verify`, `revise`, `retire`, `restore`), initial `drafted`, no terminal state, and the
  command mapping. State is derived from the journal fold; there is no status field.
- [tools/library/stm.md](../../tools/library/stm.md) is the complete event-by-state matrix in the
  `state-transition-matrix` skill's format.
- [tools/library/chapter.toml](../../tools/library/chapter.toml) is the machine-readable chapter
  skeleton used by `library check` and `library verify`; it checks readiness, not quality. Its
  `[figures] minimum = 1` table is the chapter figure floor.
- `.agents/skills/text-workflow/references/` holds the human-facing
  [chapter form](../../.agents/skills/text-workflow/references/chapter.md),
  [quality bar](../../.agents/skills/text-workflow/references/quality.md) and
  [review briefs](../../.agents/skills/text-workflow/references/review.md). These are method
  resources, not docs pages.
- [tools/library/README.md](../../tools/library/README.md) is the owner contract for fields,
  commands, journal rows, catalog views, gates and check rules.

## Read-only search

`library search` is a read-only query capability of the `library` tool over `library/entries/`.
It is not a seventh tool, not an area and not a protocol: the tool table stays at six tools, the
areas stay `library/`, `figures/` and `tmp/`, and there is no search directory, config key, ID
prefix, catalog view or state. Search has no STM and does not touch the `knowledge-entry`
lifecycle or its protocol, which are unchanged; the only states it filters are the existing
editorial states. It folds the journal for those states only and does not compute the chapter
material digest; a `verified` hit may be `changed since verified`, which the catalog or
`library check` reports.

The `library` command surface is `new`, `touch`, `verify`, `revise`, `retire`, `restore`, `index`,
`list`, `search` and `check`. `search` scans entries on demand — no index, cache, embedding or RAG
— and returns candidate entries with up to three section-level matches each: `section` (deepest
H2/H3 heading), 1-based file `line`, `field`, bounded `snippet` and `why`. It never returns a full
body or an answer. It defaults to `--state live` (verified + drafted, verified first on ties), all
terms AND (`--any` for OR) and `--limit 5`; `--state verified|drafted|retired|all` and `--topic
TOPIC` narrow the result. Matching is lexical and deterministic: exact `KNW` ID, title, aliases,
topics, summary, H2/H3 headings and body, with HTML comments outside fenced code blanked and
fenced code examples still searchable. It folds the journal only for state, reads no figure
packages, catalog pages, docs or network, and writes no entry, journal row, `updated_at`, catalog
page or query log; it takes no
lock and requires no session; exit 0 includes no matches, 2 is a usage error and 1 is a library
read/parse failure. The owner contract is [tools/library/README.md](../../tools/library/README.md);
the method that turns hits into a cited answer is the
[search-workflow skill](../../.agents/skills/search-workflow/SKILL.md). The decision is
[ADR 0014](../decisions/0014-search-is-a-read-only-library-command.md).

## Figure packages and contracts

`figures` is a required tool and the sole owner of `figures/`. A package is
`figures/<KNW…>/`, one flat directory per live knowledge entry, and is instance-owned. It holds
one `figures.py` generator entrypoint, a PNG and SVG for every lowercase-hyphenated figure stem,
and an optional matching `.drawio` source. The chapter embeds only the PNG, through a relative
Markdown image that stays inside its own package, with non-empty alt text and an italic caption on
the next non-empty line; every PNG in the package must be referenced. `figures check` (`FIG-1`…
`FIG-5`) is static and read-only, runs inside the aggregate gate and needs no engine. `figures new`
scaffolds a package for a live entry; `figures build [<KNW…>]` runs generators from the repository
root and needs local matplotlib/numpy for plots and the draw.io desktop CLI for `.drawio` sources.

Two engines follow one semantic style. Matplotlib, through `figure_style.py`, is for data plots,
formula-driven geometry and simple annotated schematics, and implements the shared palette, type,
CJK and 7.4-inch/240-dpi output rules in code. draw.io, through `figure_drawio.py`, is for layered
structural figures with a declared ELK layout, and for geometry-critical figures with `layout=None`
(or matplotlib when formulas generate the geometry); its source must carry the same semantic
roles, ink, type hierarchy and CJK family by authorship — the helper exports but does not inject
style. The draw.io CLI is looked up in
`[tools.figures].drawio` in the instance `config.toml`, then `DRAWIO_EXE`, then `drawio`/`draw.io`
on `PATH`; no template file hard-codes a machine path. The full package, engine and style contract is
[tools/figures/README.md](../../tools/figures/README.md), and the method is the
[figure-workflow skill](../../.agents/skills/figure-workflow/SKILL.md) with its
[figure design](../../.agents/skills/figure-workflow/references/figure.md),
[style](../../.agents/skills/figure-workflow/references/style.md),
[engines](../../.agents/skills/figure-workflow/references/engines.md) and
[review](../../.agents/skills/figure-workflow/references/review.md) references.

Verification binds the figure package. `library verify` and `library retire` record a **chapter
material digest**: the canonical body digest plus every file in the entry's `figures/<ID>/` package,
sorted by relative path and read as bytes; a chapter with no figure package or an empty package keeps the body-only
digest. Any output, generator or source change therefore makes a verified chapter `changed since
verified` until a new `verify`, and a retired chapter whose material no longer matches its recorded
digest is a `JRN-3` problem. The floor, drift and migration rules are
[ADR 0012](../decisions/0012-verified-chapters-bind-their-figure-package.md); the package contract is
[ADR 0011](../decisions/0011-figures-are-generated-dual-engine-chapter-assets.md).

## Cross-cutting contracts

- [AGENTS.md](../../AGENTS.md) — the session-facing contract.
- [explanation/philosophy.md](../explanation/philosophy.md) — why the design is shaped this way.
- [explanation/tool-design.md](../explanation/tool-design.md) — entries, views, journal, figures, read-only search and the kernel.
- [explanation/quality-model.md](../explanation/quality-model.md) — check floor, figure contract, quality bar, review and `verified`.
- [reference/time.md](time.md) — the timestamp spellings and their roles.
- [reference/ids.md](ids.md) — ID shape, ordering and allocation.
- [reference/concepts.md](concepts.md) — vocabulary.
- [reference/roles.md](roles.md) — tools, areas and owners.
- [how-to/write-a-knowledge-file.md](../how-to/write-a-knowledge-file.md) — chapter text and editorial lifecycle.
- [how-to/make-a-figure.md](../how-to/make-a-figure.md) — figure package, build, embed and visual review.
- [search-workflow SKILL.md](../../.agents/skills/search-workflow/SKILL.md) — local-library search, full-section reading and citation method.
- [ADR 0014](../decisions/0014-search-is-a-read-only-library-command.md) — search is a read-only library command, not a tool, index or STM.
- [tools/library/README.md](../../tools/library/README.md) — knowledge entry, journal and catalog contract.
- [tools/figures/README.md](../../tools/figures/README.md) — figure package, engine and check contract.
- [tools/update/README.md](../../tools/update/README.md) — release contract.
