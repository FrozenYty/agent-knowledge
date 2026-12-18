# agent-knowledge

A checkout-run knowledge library for you and your AI assistant: one flat set of permanently
identified concept notes, sourced explanations, generated catalog views, and figure packages,
kept as a readable Obsidian vault. It is a template and a working vault, not a Python package or
a service.

**In the family:** [agent-baseline](https://github.com/FrozenYty/agent-baseline) is the instruction
baseline every agent session reads; [agent-workspace](https://github.com/FrozenYty/agent-workspace)
is the workbench a session runs in; **agent-knowledge** is the knowledge library a session builds
for its owner. It keeps the family's disciplines — immutable IDs, generated views, an
authored-only root, explicit template updates — without copying the workbench's state protocols.

> **Current checkout:** `v0.1.0` establishes the kernel, host, check, tmp, update and library
> tools. The figures tool is the next layer; see [roadmap](docs/roadmap.md).

## What this is

This repository is a git checkout and an Obsidian vault at the same time. The root is authored
only; a `library/` folder holds the knowledge records, and `library/catalog/` holds the generated
views that let a reader browse them. There is no server, database, package install or plugin
requirement.

Knowledge is organised by **concept**, not by the wording of a question. A record has a stable ID
as its filename and a concept title as its heading; queries and colloquial phrasings belong in
`aliases`. The AI researches public authoritative sources, writes the explanation in Chinese,
and cites sources inline at the claim — there is no bibliography block in a record.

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
| library | required | `library/` | concept records and their generated catalog views |
| tmp | required | `tmp/` | disposable scratch entries and tool-owned caches |
| update | required | — | agent-knowledge release status and snapshot downloads; never merges |

`figures` is the next required tool; it is described in the [roadmap](docs/roadmap.md) and is
not part of this checkout yet.

The `Area` column identifies tools that own an area; tools without one are infrastructure. Every
area has one owner, and every generated view belongs to the tool that owns the records behind
it. This workspace has no protocol-owning tool and no optional tools.

## Choose your path

| If you are… | Start here |
|---|---|
| A new owner with an AI assistant | Read [AGENTS.md](AGENTS.md) and the [docs router](docs/README.md), then run `python tools/tools.py check`. |
| Looking for a concept | Open the generated home at [`library/catalog/index.md`](library/catalog/index.md), or start at [`library/catalog/contents.md`](library/catalog/contents.md). |
| Adding or revising an explanation | Follow [write a knowledge file](docs/how-to/write-a-knowledge-file.md); finish with `python tools/tools.py check`. |
| Looking for a newer version of the knowledge workspace | Run `python tools/tools.py update status`; if one exists, follow [apply a template update](docs/how-to/apply-template-update.md). |
| Maintaining the template itself | Use the [docs router](docs/README.md), [architecture](docs/reference/architecture.md), [update release contract](tools/update/README.md) and [decisions](docs/decisions/). |

## Start with your AI assistant

Copy this to your assistant:

```text
Read AGENTS.md and the docs router, then tell me what this knowledge library currently holds and how its tools work.
Follow the library contract: concept titles, stable KNW IDs, Chinese explanations, inline citations, generated catalog views, no review status.
Do not edit generated views or create records outside the documented commands. Run the checks and tell me what is true.
```

The assistant reads the contract, explains the current state, and uses the owning commands. It
does not add a remote, write secrets, hand-edit generated views, or commit and push without your
request.

## What lives where

```text
agent-knowledge/                 root = Obsidian vault; authored only
├── README.md                    this page
├── AGENTS.md                    the session-facing contract
├── VERSION                      the release tag this template checkout is based on
├── config.toml                  host name, internal command, ID prefixes, update source
├── docs/                        explanation, reference, how-to, decisions and roadmap
├── tools/                       kernel, shared helpers and the five tools
├── library/                     knowledge records; flat, one ID per file
│   └── catalog/                 generated views: index, contents, topics, terms
├── tests/                       behavior tests for the template
└── tmp/                         runtime scratch and caches, never tracked
```

The system map and ownership rules live in [architecture](docs/reference/architecture.md) and
[roles](docs/reference/roles.md). The record contract and commands are owned by
[tools/library/README.md](tools/library/README.md). The ID and time contracts are
[ids.md](docs/reference/ids.md) and [time.md](docs/reference/time.md).

## Licence

MIT. See [LICENSE](LICENSE). The design borrows conventions and some implementation shape from
the agent-workspace project by the same author; this repository is an independent template with
its own history and release line.
