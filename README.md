# agent-knowledge

A checkout-run knowledge library for you and your AI assistant: knowledge entries written as
complete textbook chapters with stable `KNW` IDs, generated figure packages, an append-only
editorial journal and generated catalog views, all kept as a readable Obsidian vault. It is a
template and a working vault, not a Python package or a service.

**In the family:** [agent-baseline](https://github.com/FrozenYty/agent-baseline) is the instruction
baseline every agent session reads; [agent-workspace](https://github.com/FrozenYty/agent-workspace)
is the workbench a session runs in; **agent-knowledge** is the knowledge library a session builds
for its owner. It keeps the family's disciplines — immutable IDs, generated views, an
authored-only root, explicit template updates — with one fixed knowledge-entry protocol owned by
the library rather than a generic workbench state stack.

> **Current checkout:** `v0.4.0` adds the read-only `library search` command and the
> `search-workflow` skill. Search finds candidate entries and sections on demand — by exact `KNW`
> ID, title, aliases, topics, summary, H2/H3 headings and body — and returns section, line, field,
> snippet and `why`, never a full body or an answer. It defaults to live entries (`verified` and
> `drafted`, verified first on ties), matches all terms unless `--any` is given, and keeps no
> index, query log, state or STM. It builds on the v0.3.0 figures release: the `figures` tool and
> generated packages under `figures/<KNW…>/`, the dual-engine figure pipeline, the split
> `text-workflow` and `figure-workflow` skills, the chapter figure floor, and verification bound
> to a chapter material digest. Connections and routes are next; see the
> [roadmap](docs/roadmap.md).

## What this is

This repository is a git checkout and an Obsidian vault at the same time. The root is authored
only. The `library/` area holds three classes of file: authored knowledge entries in
`library/entries/`, an append-only editorial journal in `library/journal/`, and generated catalog
views in `library/catalog/`. Beside it, the `figures/` area holds one generated package per live
entry. There is no server, database, package install or plugin requirement.

Knowledge is organised by **concept**, not by the wording of a question. Each knowledge entry is
`library/entries/<KNW…>.md`; its reading form is one complete textbook chapter. It has exactly
six frontmatter fields, a stable ID as its filename and a concept title as its heading; queries
and colloquial phrasings belong in `aliases`. The AI researches public authoritative sources,
writes the chapter in Chinese and cites sources inline at the claim — there is no bibliography
block in an entry.

Every entry is findable through the read-only
[search workflow](.agents/skills/search-workflow/SKILL.md). Run
`python tools/tools.py library search <terms...>` to scan entries on demand and get candidate
sections with their location and a bounded snippet. Matching is lexical and deterministic — no
index, embedding store or answer store — and the agent reads the full matched section, prefers
`verified` material, cites `KNW… §` and states what the library does not cover. Search is a
capability of `library`, not a separate tool or area, and it never changes editorial state.

Each chapter carries at least one **generated figure** from its own `figures/<KNW…>/` package: a
`figures.py` generator, PNG/SVG pairs, and an optional `.drawio` source. The PNG is what the
reader sees; the vector export, generator and source make it reproducible and reviewable. The
figure floor is one, not a quota; figure design and visual review belong to the
[figure-workflow skill](.agents/skills/figure-workflow/SKILL.md), chapter text and review to the
[text-workflow skill](.agents/skills/text-workflow/SKILL.md).

Editorial state lives in the journal, not in a field: an entry is `drafted`, `verified` or
`retired`, moved by `verify`, `revise`, `retire` and `restore`. `verified` means the chapter
material at the recorded digest — the body plus every file in its figure package — passed the
quality gate: mechanical chapter readiness with at least one generated figure, static figure
checks, independent verifier and cold-reader review, and figure visual review. It is not truth
and not owner acceptance. There is no owner acceptance step or review queue; retirement
replaces deletion and history is kept.

The library is also **its own template line**: `VERSION` names an annotated release tag of this
repository, and `update` compares the checkout with the latest release. See
[check for or apply a template update](docs/how-to/apply-template-update.md).

## Tools

The tools follow one canonical order derived from their manifests: foundation tools first, then
other required tools alphabetically. The same order is used by `spec`, `--help`, this table, and
the other `## Tools` maps.

| Tool | Required? | Area | What it is for |
|---|---|---|---|
| host | required (foundation) | — | filesystem, clock and advisory-lock ports |
| check | required (foundation) | — | aggregate gate over tools, docs, links and caches |
| figures | required | `figures/` | generated figure packages: dual-engine build, static checks and chapter references; owns the figure artifact contract |
| library | required | `library/` | knowledge entries, read-only search, append-only journal and generated catalog; owns the `knowledge-entry` protocol |
| tmp | required | `tmp/` | disposable scratch entries and tool-owned caches |
| update | required | — | agent-knowledge release status and snapshot downloads; never merges |

The `Area` column identifies tools that own an area; tools without one are infrastructure. Every
area has one owner, and every generated view belongs to the tool that owns the entries behind
it. `library` is the only protocol-owning tool: its manifest declares `protocol = "protocol.toml"`
for the single `knowledge-entry` lifecycle; every other tool, `figures` included, declares
`protocol = "none"`. The kernel has no generic state engine. The method assets in
`.agents/skills/` — `text-workflow`, `figure-workflow`, `search-workflow`,
`state-transition-matrix` and `subagent-workflow` — are **not tools**: they own no area, declare
no commands and are discovered by the harness. This workspace has no optional tools.

`library search` is a read-only command inside `library`, not a seventh tool or a protocol: it
adds no area, manifest, config key, ID prefix or catalog view, and no new state; the existing
`knowledge-entry` lifecycle is unchanged. It scans `library/entries/` on demand and returns
candidate sections, not an answer; the
[search workflow](.agents/skills/search-workflow/SKILL.md) turns those candidates into a cited
answer. The command contract is [tools/library/README.md](tools/library/README.md).

`figures check` is static and runs inside the aggregate `check`. `figures build` runs the package
generators locally: matplotlib/numpy for plots, and the draw.io desktop CLI only for `.drawio`
sources, located through `[tools.figures].drawio`, then `DRAWIO_EXE`, then `PATH`. The contract is
[tools/figures/README.md](tools/figures/README.md).

## Choose your path

| If you are… | Start here |
|---|---|
| A new owner with an AI assistant | Read [AGENTS.md](AGENTS.md) and the [docs router](docs/README.md), then run `python tools/tools.py check`. |
| Looking for verified knowledge | Open the generated home at [`library/catalog/index.md`](library/catalog/index.md) or [`contents.md`](library/catalog/contents.md); topic pages and terms list verified entries only. To find candidates by term, run `python tools/tools.py library search <terms...> --state verified`. |
| Asking a question the library should answer | Follow the [search-workflow skill](.agents/skills/search-workflow/SKILL.md): run `python tools/tools.py library search <terms...>` (default `live`; `--state verified` for authoritative answers), read the full matched sections, prefer verified material and cite `KNW… §`. |
| Adding, revising or retiring an entry | Follow [write or revise a knowledge entry](docs/how-to/write-a-knowledge-file.md) and the [text-workflow skill](.agents/skills/text-workflow/SKILL.md); finish with `python tools/tools.py check`. |
| Making or revising a chapter figure | Follow [make or revise a chapter figure](docs/how-to/make-a-figure.md) and the [figure-workflow skill](.agents/skills/figure-workflow/SKILL.md); finish with `python tools/tools.py figures check` and `python tools/tools.py check`. |
| Understanding verification, figures and the quality gate | Read [the quality model](docs/explanation/quality-model.md) and [architecture](docs/reference/architecture.md). |
| Looking for a newer version of the knowledge workspace | Run `python tools/tools.py update status`; if one exists, follow [apply a template update](docs/how-to/apply-template-update.md). |
| Maintaining the template itself | Use the [docs router](docs/README.md), [architecture](docs/reference/architecture.md), [update release contract](tools/update/README.md) and [decisions](docs/decisions/). |

## Start with your AI assistant

Copy this to your assistant:

```text
Read AGENTS.md and the docs router, then tell me what this knowledge library currently holds and how its tools work.
Follow the library contract: knowledge entries are chapters with stable KNW IDs and Chinese explanations; cite sources inline; use the text-workflow skill for writing, review and editorial state, the figure-workflow skill for figures, and the search-workflow skill to answer questions from the library. library search is read-only and never changes editorial state; read full sections before citing them. Every chapter needs at least one generated figure; library verify binds the body and the whole figure package together.
Use only the documented library and figures commands; never hand-edit the catalog, journal or generated figures, and never delete an entry — retire it. Run the checks and tell me what is true.
```

The assistant reads the contract, explains the current state, and uses the owning commands. It
does not add a remote, write secrets, hand-edit generated views or the journal, or commit and push
without your request. `verified` is a recorded quality gate, not a truth certificate and not your
acceptance; you can ask for a revision or retire an entry at any time.

## What lives where

```text
agent-knowledge/                 root = Obsidian vault; authored only
├── README.md                    this page
├── AGENTS.md                    the session-facing contract
├── VERSION                      the release tag this template checkout is based on
├── config.toml                  host name, internal command, ID prefixes, optional figure settings, update source
├── .agents/skills/              template-owned method assets, not tools or areas
│   ├── text-workflow/           chapter form, quality bar, review briefs and editorial lifecycle method
│   ├── figure-workflow/         figure design, style, engines and visual review method
│   ├── search-workflow/         library-question search, verified-first reading and citation method
│   ├── state-transition-matrix/ basic skill for a complete event-by-state matrix
│   └── subagent-workflow/       basic skill for lead/worker delegation, scopes and acceptance
├── docs/                        explanation, reference, how-to, decisions and roadmap
├── tools/                       kernel, shared helpers and the six tools
│   ├── figures/                 figure packages, dual-engine helpers, style and static checks
│   └── library/                 entry, journal, catalog, protocol, STM, chapter contracts and read-only search
├── library/                     one knowledge area, owned by library
│   ├── entries/                 authored knowledge entries: flat, one KNW ID per file
│   ├── catalog/                 generated views: index, contents, topics, terms
│   └── journal/                 append-only editorial events: events.tsv
├── figures/                     generated figure packages, owned by figures; instance-owned
│   └── <KNW…>/                  one flat package: figures.py, PNG/SVG pairs, optional .drawio
├── tests/                       behavior tests for the template
└── tmp/                         runtime scratch and caches, never tracked
```

A pristine clone may have no `library/entries/`, `library/journal/` or `figures/`; absence means
empty, and the first owning command creates what it needs (`library new`, the first lifecycle
event, `figures new`). The system map and ownership rules live in
[architecture](docs/reference/architecture.md) and [roles](docs/reference/roles.md). The entry,
journal, catalog, search and figure-floor contract, and the commands, are owned by
[tools/library/README.md](tools/library/README.md). The figure package, engine, style and check
contract is [tools/figures/README.md](tools/figures/README.md). The ID and time contracts are
[ids.md](docs/reference/ids.md) and [time.md](docs/reference/time.md).

## Licence

MIT. See [LICENSE](LICENSE). The design borrows conventions and some implementation shape from
the agent-workspace project by the same author; this repository is an independent template with
its own history and release line.
