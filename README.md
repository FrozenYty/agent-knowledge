# agent-knowledge

A checkout-run knowledge library for you and your AI assistant: knowledge entries written as
complete textbook chapters with stable `KNW` IDs, an append-only editorial journal, generated
catalog views, and figure packages to come, kept as a readable Obsidian vault. It is a template
and a working vault, not a Python package or a service.

**In the family:** [agent-baseline](https://github.com/FrozenYty/agent-baseline) is the instruction
baseline every agent session reads; [agent-workspace](https://github.com/FrozenYty/agent-workspace)
is the workbench a session runs in; **agent-knowledge** is the knowledge library a session builds
for its owner. It keeps the family's disciplines — immutable IDs, generated views, an
authored-only root, explicit template updates — with one fixed knowledge-entry protocol owned by
the library rather than a generic workbench state stack.

> **Current checkout:** `v0.2.1` adds the adapted `subagent-workflow` basic skill for lead/worker
> delegation. It builds on `v0.2.0`, which added the `library/entries`, `catalog` and `journal`
> layout, the `knowledge-entry` lifecycle with verified quality gate, chapters reviewed by a
> verifier and a cold reader, and the `knowledge-lifecycle` skill. `figures` and connections are
> next; see the [roadmap](docs/roadmap.md).

## What this is

This repository is a git checkout and an Obsidian vault at the same time. The root is authored
only. The `library/` area holds three classes of file: authored knowledge entries in
`library/entries/`, an append-only editorial journal in `library/journal/`, and generated catalog
views in `library/catalog/`. There is no server, database, package install or plugin requirement.

Knowledge is organised by **concept**, not by the wording of a question. Each knowledge entry is
`library/entries/<KNW…>.md`; its reading form is one complete textbook chapter. It has exactly
six frontmatter fields, a stable ID as its filename and a concept title as its heading; queries
and colloquial phrasings belong in `aliases`. The AI researches public authoritative sources,
writes the chapter in Chinese and cites sources inline at the claim — there is no bibliography
block in an entry.

Editorial state lives in the journal, not in a field: an entry is `drafted`, `verified` or
`retired`, moved by `verify`, `revise`, `retire` and `restore`. `verified` means the body at the
recorded digest passed the quality gate — mechanical chapter readiness plus independent verifier
and cold-reader review — not that it is true and not that the owner accepted it. There is no
owner acceptance step or review queue; retirement replaces deletion and history is kept.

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
| library | required | `library/` | knowledge entries, append-only journal and generated catalog; owns the `knowledge-entry` protocol |
| tmp | required | `tmp/` | disposable scratch entries and tool-owned caches |
| update | required | — | agent-knowledge release status and snapshot downloads; never merges |

`figures` is the next required tool; it is described in the [roadmap](docs/roadmap.md) and is
not part of this checkout yet.

The `Area` column identifies tools that own an area; tools without one are infrastructure. Every
area has one owner, and every generated view belongs to the tool that owns the entries behind
it. `library` is the only protocol-owning tool: its manifest declares `protocol = "protocol.toml"`
for the single `knowledge-entry` lifecycle; every other tool declares `protocol = "none"`. The
kernel has no generic state engine. The method assets in `.agents/skills/` are **not tools**: they
own no area, declare no commands and are discovered by the harness. This workspace has no
optional tools.

## Choose your path

| If you are… | Start here |
|---|---|
| A new owner with an AI assistant | Read [AGENTS.md](AGENTS.md) and the [docs router](docs/README.md), then run `python tools/tools.py check`. |
| Looking for verified knowledge | Open the generated home at [`library/catalog/index.md`](library/catalog/index.md) or [`contents.md`](library/catalog/contents.md); topic pages and terms list verified entries only. |
| Adding, revising or retiring an entry | Follow [write or revise a knowledge entry](docs/how-to/write-a-knowledge-file.md) and the [knowledge-lifecycle skill](.agents/skills/knowledge-lifecycle/SKILL.md); finish with `python tools/tools.py check`. |
| Understanding verification and the quality gate | Read [the quality model](docs/explanation/quality-model.md) and [architecture](docs/reference/architecture.md). |
| Looking for a newer version of the knowledge workspace | Run `python tools/tools.py update status`; if one exists, follow [apply a template update](docs/how-to/apply-template-update.md). |
| Maintaining the template itself | Use the [docs router](docs/README.md), [architecture](docs/reference/architecture.md), [update release contract](tools/update/README.md) and [decisions](docs/decisions/). |

## Start with your AI assistant

Copy this to your assistant:

```text
Read AGENTS.md and the docs router, then tell me what this knowledge library currently holds and how its tools work.
Follow the library contract: knowledge entries are chapters with stable KNW IDs and Chinese explanations; cite sources inline; use the knowledge-lifecycle skill for writing and review; state lives in the append-only journal, not in a field.
Use only the documented library commands; never hand-edit the catalog or journal, and never delete an entry — retire it. Run the checks and tell me what is true.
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
├── config.toml                  host name, internal command, ID prefixes, update source
├── .agents/skills/              template-owned method assets, not tools or areas
│   ├── knowledge-lifecycle/     chapter form, quality bar, review briefs and lifecycle method
│   ├── state-transition-matrix/ basic skill for a complete event-by-state matrix
│   └── subagent-workflow/       basic skill for lead/worker delegation, scopes and acceptance
├── docs/                        explanation, reference, how-to, decisions and roadmap
├── tools/                       kernel, shared helpers and the five tools
│   └── library/                 entry, journal, catalog, protocol, STM and chapter contracts
├── library/                     one knowledge area, owned by library
│   ├── entries/                 authored knowledge entries: flat, one KNW ID per file
│   ├── catalog/                 generated views: index, contents, topics, terms
│   └── journal/                 append-only editorial events: events.tsv
├── tests/                       behavior tests for the template
└── tmp/                         runtime scratch and caches, never tracked
```

A pristine clone may have no `library/entries/` or `library/journal/`; absence means empty, and
the first owning command creates what it needs. The system map and ownership rules live in
[architecture](docs/reference/architecture.md) and [roles](docs/reference/roles.md). The entry,
journal and catalog contract and the commands are owned by
[tools/library/README.md](tools/library/README.md). The ID and time contracts are
[ids.md](docs/reference/ids.md) and [time.md](docs/reference/time.md).

## Licence

MIT. See [LICENSE](LICENSE). The design borrows conventions and some implementation shape from
the agent-workspace project by the same author; this repository is an independent template with
its own history and release line.
