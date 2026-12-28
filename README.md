# agent-knowledge

A checkout-run knowledge library for you and your AI assistant: knowledge entries written as
complete textbook chapters with stable `KNW` IDs, generated figure packages, an append-only
editorial journal and generated catalog views, all kept in a readable Obsidian vault. It is a
template and a working checkout, not a Python package or a service.

**In the family:** [agent-baseline](https://github.com/FrozenYty/agent-baseline) is the instruction
baseline every agent session reads; [agent-workspace](https://github.com/FrozenYty/agent-workspace)
is the workbench a session runs in; **agent-knowledge** is the knowledge library a session builds
for its owner. It keeps the family's disciplines — immutable IDs, generated views, an authored-only
root, explicit template updates — with one fixed knowledge-entry protocol owned by the library
rather than a generic workbench state stack.

> **Using an AI assistant?** Copy the [prompt below](#start-with-your-ai-assistant) into it; the
> assistant reads `AGENTS.md` and the [docs router](docs/README.md), which routes by question.
> For the system map, use [architecture](docs/reference/architecture.md).

## What this is

This repository is a git checkout whose **`vault/` directory is the Obsidian vault**. The root is
the agent workbench — tools, tests, docs and runtime scratch — and is not opened in Obsidian.
`vault/library/` holds the authored entries in `vault/library/entries/`, the append-only editorial
journal in `vault/library/journal/` and generated catalog views in `vault/library/catalog/`;
`vault/figures/` holds one generated package per live entry. There is no server, database, package
install, plugin or MCP requirement, and no export or projection copy: the owning tools write these
files directly and Obsidian refreshes them. The layout and owners are mapped in
[architecture](docs/reference/architecture.md) and [roles](docs/reference/roles.md); to open the
vault, follow [open and read the vault in Obsidian](docs/how-to/open-in-obsidian.md). Generated
catalog views follow the [view format](docs/reference/view-format.md): the home `index.md` and
`terms.md` are tables, while `contents.md` and topic pages stay narrative summary lists.

Knowledge is organised by **concept**, not by the wording of a question. Each knowledge entry is
`vault/library/entries/<KNW…>.md`; its reading form is one complete textbook chapter. It has exactly
six frontmatter fields, a stable ID as its filename and a concept title as its heading; queries
and colloquial phrasings belong in `aliases`. The AI researches public authoritative sources,
writes the chapter in Chinese and cites sources inline at the claim. [research-workflow](.agents/skills/research-workflow/SKILL.md)
owns the evidence brief, source ledger and evidence map; [text-workflow](.agents/skills/text-workflow/SKILL.md)
owns the chapter form, review and editorial state; [figure-workflow](.agents/skills/figure-workflow/SKILL.md)
owns the figures. The method lives in those skills and their references, not in this page.

Editorial state lives in the journal, not in a field: an entry is `drafted`, `verified` or
`retired`, moved by `verify`, `revise`, `retire` and `restore`. `verified` means the chapter
material at the recorded digest — the body plus every file in its figure package — passed the
quality gate, not that it is true or owner-accepted. There is no owner acceptance step or review
queue; retirement replaces deletion and history is kept. The [quality model](docs/explanation/quality-model.md)
explains the gate; [tools/library/README.md](tools/library/README.md) owns its commands and
records.

Every verified chapter carries at least one **generated figure** from its own
`vault/figures/<KNW…>/` package: a `figures.py` generator, PNG/SVG pairs, and an optional `.drawio`
source; a draft missing one is a readiness note. Chapter text and
review are the [text-workflow skill](.agents/skills/text-workflow/SKILL.md); figure design,
engines, style and visual review are the
[figure-workflow skill](.agents/skills/figure-workflow/SKILL.md); the package and command
contract is [tools/figures/README.md](tools/figures/README.md).

The library is also **its own template line**: `VERSION` names an annotated release tag of this
repository, and `update` compares the checkout with the latest release. The template-owned and
instance-owned paths are the merge policy; see [apply a template update](docs/how-to/apply-template-update.md).

## Tools

The tools follow one canonical order derived from their manifests: foundation tools first, then
other required tools alphabetically. The same order is used by `spec`, `--help`, this table, and
the other `## Tools` maps. The table is the map; each owner README is the manual.

Start and finish are two symmetric, distinct phases. Startup is the unconditional pre-work
context and baseline; Finish is the unconditional pre-report closure and is strictly read-only.
Each has explicit per-phase command metadata (`startup_order` / `finish_order` in `tool.toml`)
and a generated, read-only root view: `python tools/tools.py startup` and
`python tools/tools.py finish` print the ascending checklists and each step's owner README.
Canonical tool order does not imply or change them. Knowledge startup is 30 `check`, 40 `spec`,
50 `update notice`; knowledge finish is 10 `check`. See the
[start and finish lifecycle](docs/reference/lifecycle.md) and
[ADR 0022](docs/decisions/0022-two-phase-lifecycle.md), which amends
[ADR 0021](docs/decisions/0021-explicit-startup-order.md).

| Tool | Required? | Area | What it is for |
|---|---|---|---|
| host | required (foundation) | — | filesystem, clock and advisory-lock ports |
| check | required (foundation) | — | aggregate gate over tools, docs, links, caches and skills |
| figures | required | `vault/figures/` | generated figure packages: build, static checks and chapter references |
| library | required | `vault/library/` | knowledge entries, append-only journal, generated catalog and read-only search |
| tmp | required | `tmp/` | disposable scratch entries and tool-owned caches |
| update | required | — | template release status, success-only cached notice with bounded retries, and snapshot downloads; never merges |

The `Area` column identifies tools that own an area; tools without one are infrastructure.
`library` is the only protocol-owning tool: it owns the fixed `knowledge-entry` protocol and the
catalog; `figures` owns the separate figure asset area; `tmp` owns the disposable `tmp/` area;
`host`, `check` and `update` are infrastructure. There are no optional tools. The method packages
in `.agents/skills/` are not tools: they own no area and declare no commands. The
[docs router](docs/README.md) routes to the owner contract for each tool and method. Every CLI
line follows the [tool output contract](docs/reference/output-contract.md): stdout is the
result, stderr is the reason there is no result, and exit codes 0/1/2/3 distinguish a result, a
negative verdict, inability to run and a refusal.

## Choose your path

| If you are… | Start here |
|---|---|
| A new owner with an AI assistant | Copy the [prompt below](#start-with-your-ai-assistant) into your assistant. It reads `AGENTS.md`, checks the checkout and explains the library. |
| Reading the library in Obsidian | Follow [open and read the vault in Obsidian](docs/how-to/open-in-obsidian.md); the generated home is [`vault/library/catalog/index.md`](vault/library/catalog/index.md). |
| Researching a new or revised chapter | Follow the [research-workflow skill](.agents/skills/research-workflow/SKILL.md) before drafting; it hands the evidence map to [text-workflow](.agents/skills/text-workflow/SKILL.md). |
| Asking a question the library should answer | Follow the [search-workflow skill](.agents/skills/search-workflow/SKILL.md); its contract is [tools/library/README.md](tools/library/README.md). |
| Adding, revising or retiring an entry | Follow [write or revise a knowledge entry](docs/how-to/write-a-knowledge-file.md) and the [text-workflow skill](.agents/skills/text-workflow/SKILL.md); finish with the generated `finish` view (`python tools/tools.py finish`; its order-10 step is `check`). |
| Making or revising a chapter figure | Follow [make or revise a chapter figure](docs/how-to/make-a-figure.md) and the [figure-workflow skill](.agents/skills/figure-workflow/SKILL.md); finish with the generated `finish` view (`python tools/tools.py finish`; its order-10 step is `check`). |
| Understanding the gate and what `verified` means | Read the [quality model](docs/explanation/quality-model.md) and [architecture](docs/reference/architecture.md). |
| Looking for a newer version of the knowledge workspace | A session opens with the generated `startup` checklist, whose `update notice` step is the cached reminder, and closes with the generated `finish` view; a known update prints, a failed check is reported on stderr and exits 2 (not "up to date"); run `python tools/tools.py update status` for the live answer, then follow [apply a template update](docs/how-to/apply-template-update.md) if an update exists. |
| Maintaining the template itself | Use the [docs router](docs/README.md), [architecture](docs/reference/architecture.md), [update release contract](tools/update/README.md) and [decisions](docs/decisions/). |

## Start with your AI assistant

Copy this to your assistant:

```text
Read AGENTS.md and the docs router, then tell me what this knowledge library currently holds and how its tools work.
Follow the library contract: knowledge entries are chapters with stable KNW IDs and Chinese explanations; cite sources inline. The reader-facing Obsidian vault is the vault/ directory; the repository root is the agent workbench. Use research-workflow for the evidence base before a new or substantively changed chapter, text-workflow for chapter writing, review and editorial state, figure-workflow for figures, and search-workflow to answer questions from the library. library search is read-only and never changes editorial state; read full sections before citing them. Every verified chapter needs at least one generated figure, and a draft may be incomplete; library verify binds the body and the whole figure package together.
Use only the documented library and figures commands; never hand-edit the catalog, journal or generated figures, and never delete an entry — retire it. Run the checks and tell me what is true.
```

The assistant reads the contract, explains what the library holds, and uses the owning commands.
It does not add a remote, write secrets, hand-edit generated views or the journal, or commit and
push without your request. `verified` is a recorded quality gate, not a truth certificate and not
your acceptance; you can ask for a revision or retire an entry at any time.

## Run it manually

Requires Python 3.11 or newer (`tomllib` is used directly), a shell in the checkout root, and
`git` on `PATH` for the `update` commands. There is no installed command or launcher; use the
entry directly:

```text
python tools/tools.py host check
python tools/tools.py startup
python tools/tools.py finish
python tools/tools.py spec
python tools/tools.py check
python tools/tools.py library list
python tools/tools.py figures list
python tools/tools.py update status
python tools/tools.py update notice
```

`startup` prints the ordered pre-work checklist — each step's numeric order, command, summary
and owner pointer — and `finish` prints the ordered read-only closure checklist in the same
format; neither runs a tool command or handler. Read each step's owner README `## Start` /
`## Finish`, carry out the steps in ascending order, and use the
[start and finish lifecycle](docs/reference/lifecycle.md) as the phase map. `spec` lists the
tools and commands enabled in this checkout; it remains the capability inventory and carries no
`startup`/`finish` array or order fields. `check` is the structural gate and is included in both
views;
`library check` additionally reports readiness notes for drafts and verified drift notes, and
`figures check` is static and runs inside `check`. `figures build` is a local step that needs
matplotlib/numpy and, only for `.drawio`, the draw.io CLI; it is not part of `check`. The library
and figure contracts are in [tools/library/README.md](tools/library/README.md) and
[tools/figures/README.md](tools/figures/README.md). `python tools/tools.py --version` prints
the release tag, for example `knowledge v0.12.0`, and `spec.version` uses the same `v`-prefixed
spelling.

`update status` is an explicit, read-only network query about template releases; it is not part
of `check`. `update notice` is the cached reminder run as startup step 50: it writes only
`tmp/cache/update/notice.toml` and caches successful observations. A known update prints on
stdout (`update: local version ... -> ...`); an up-to-date or disabled notice is silent exit 0.
A check that cannot complete prints one `update: check failed (...)` line on stderr and exits 2
without writing or overwriting the cache; tell the owner and do not treat the checkout as up to
date. The notice never changes `VERSION` or applies anything. The
[update owner README](tools/update/README.md#start) owns the response rules. `update download`
writes only `tmp/cache/update/`; the template source is `[tools.update].source` in `config.toml`
(the public
template by default, change it for a fork). Notice TTL, per-attempt timeouts, retry count and the
total network deadline are explicit `[tools.update]` settings: each network operation gets
`max_retries` extra attempts (default 1; 0 disables them) after a silent 1 s pause, and one
`total_timeout_seconds` ceiling (default 360) covers all network work in a single `notice`,
`status` or `download` invocation. Failed network git attempts, including timeouts, are retried
silently within `max_retries` and the shared `total_timeout_seconds` deadline; configuration,
local-version, missing-`git`, missing annotated release tag and clone-validation errors are
immediate on the first invocation. A failed network check reports its failure line only after
those retryable attempts or the shared deadline are exhausted. See
[ADR 0020](docs/decisions/0020-bound-update-retries-with-an-invocation-deadline.md). An Agent
merges updates; see [apply a template update](docs/how-to/apply-template-update.md).
Runtime scratch lives in `tmp/`, and tool-owned caches and probes live under `tmp/cache/<tool>/`.
The reader-facing content lives under `vault/`; the repository root holds only authored controls
and directories, with no stray cache, probe or generated file at the top level. Obsidian's local
`vault/.obsidian/` state and `vault/.trash/` are ignored.

## What this is not

- Not a Python package, console script, service, database or plugin loader; there is nothing to
  install.
- Not a generic workbench: there is no state tool, task or handoff protocol, session registry,
  memory store or identity lease. `library` owns one fixed `knowledge-entry` protocol.
- Not an owner-acceptance or review-queue system; `verified` is a recorded quality gate and
  retirement replaces deletion.
- Not a search index, embedding store, RAG service, query log or answer store; search is a
  read-only scan over existing entries.
- Not an Obsidian plugin, MCP server, export copy or projection vault. The content under `vault/`
  is the authored truth itself; reading needs only Obsidian. The external-client and MCP question
  remains separate.
- Not an auto-sync or auto-update system. Template updates are only reminded about
  (`update notice`); checking, downloading and merging remain explicit (`update status` /
  `update download`) and Agent-owned.

## Read next

- [Docs router](docs/README.md) — find the page for the question you have.
- [Knowledge concepts](docs/reference/concepts.md) — one-line map of the library vocabulary.
- [Start and finish lifecycle](docs/reference/lifecycle.md) — admission rules, current phase
  tables and the generated `startup`/`finish` views.
- [Two-phase lifecycle](docs/decisions/0022-two-phase-lifecycle.md) — why Start and Finish are
  symmetric, read-only closure and generated views; amends
  [ADR 0021](docs/decisions/0021-explicit-startup-order.md), which introduced explicit startup
  order.
- [Tool output contract](docs/reference/output-contract.md) — streams, exit codes, event grammar,
  structured formats and version display.
- [Generated view formats](docs/reference/view-format.md) — which generated views are tables,
  their exact columns, cell and empty rules, and why `contents.md` and topic pages stay
  narrative lists; rationale in [ADR 0023](docs/decisions/0023-generated-record-views-are-tables.md).
- [System map](docs/reference/architecture.md) — layers, areas, tools and cross-cutting contracts.
- [Tools, areas and roles](docs/reference/roles.md) — the ownership map and update-ownership rules.
- [Quality model](docs/explanation/quality-model.md) — the check floor, quality bar and `verified`.
- [Skills](docs/reference/skills.md) — the skill package contract and the shipped methods.
- [Knowledge workspace contract](AGENTS.md) — the session-facing rules.
- [Roadmap](docs/roadmap.md) — what is current, next and deliberately not planned.
- [Write a knowledge file](docs/how-to/write-a-knowledge-file.md) — create, verify, revise and retire an entry.
- [Make a figure](docs/how-to/make-a-figure.md) — package, build, embed and review a chapter figure.
- [Open and read the vault in Obsidian](docs/how-to/open-in-obsidian.md) — the direct reader, its boundaries and the reading convention.
- [Research workflow](.agents/skills/research-workflow/SKILL.md) — frame the evidence brief, read sources, map claims and hand off gaps.
- [Apply a template update](docs/how-to/apply-template-update.md) — Agent-owned merge from downloaded release snapshots.

## For maintainers

The behavior suite belongs to the reference template, not to a configured vault:

```text
python -m pip install -r tests/requirements.txt
python -B -m pytest -q -n 8
python -B tools/tools.py check
```

`check` is the structural gate over the current tree; pytest is the reference implementation's
behavior gate and assumes a pristine copy. A configured vault only needs `check`. Design reasons
are in [docs/explanation/philosophy.md](docs/explanation/philosophy.md),
[tool-design.md](docs/explanation/tool-design.md) and
[quality-model.md](docs/explanation/quality-model.md); the tool interface is the [output
contract](docs/reference/output-contract.md); decisions are in
[docs/decisions/](docs/decisions/).

## Licence

MIT. See [LICENSE](LICENSE). The design borrows conventions and some implementation shape from
the agent-workspace project by the same author; this repository is an independent template with
its own history and release line.
