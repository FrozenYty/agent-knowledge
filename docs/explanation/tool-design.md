# Tool design

The workspace is a small set of tools over one checkout. It inherits the agent-workspace habit of
locating every durable fact in exactly one owned area, but it is not a workbench: there are no
tasks, handoffs, succession records or session registry. The durable fact is the knowledge
library itself, with one editorial lifecycle owned by the library that needs it; its generated
figures are a second, separate kind of durable material with their own owner.

## One engine, six tools

`tools/tools.py` is a thin process entry that resolves the checkout root. `tools/kernel.py`
owns `Kernel(root)` and the per-invocation `Context`, discovers `tools/*/tool.toml`, validates
the manifest, builds the command tree and dispatches. Every tool and check reads workspace
data, config and host services from `ctx`; no root, vault path, host, config or tool registry
is a module global. `tools/lib.py` holds only root-independent helpers: RFC 3339 time, the
time-ordered ID allocator, the small Markdown subset used by entries, relative vault names and
the content-keyed code loader. This is [ADR 0017](../decisions/0017-inject-the-knowledge-root-and-run-tests-in-process.md).

A tool owns:

- its area (if it has one), its commands and its checks;
- its owner README, which is the manual for its contract;
- the rules that hold only for its entries.

The kernel knows no tool by name. A new tool inserts by declaring a manifest and a name and
receiving `ctx` in its handlers; a new
knowledge view is a function on the library, not a new database. `figures` arrived in v0.3 exactly
that way: a new manifest, a new area and new checks, with no kernel special case. A manifest may
also declare a protocol file; the kernel validates that declaration and the file's presence without
becoming a generic state engine. The owning tool defines and checks the protocol. The canonical
order in v0.4 is `host`, `check`, `figures`, `library`, `tmp`, `update`. The v0.4 search release
adds no manifest: `library search` is a read-only subcommand of `library`, not a seventh tool.

## The vault is a content directory, not a projection

The owner reads the library in Obsidian; the agents build it in the checkout. v0.5 makes the
reader boundary a real directory: `vault/` contains `library/` and `figures/` and is the Obsidian
vault. The repository root remains the agent workbench (tools, tests, docs, skills, runtime
scratch) and is not opened as a vault. The tools write the canonical files directly under
`vault/`; Obsidian opens that directory and refreshes external edits, so there is no export,
projection, copy or rebuild step. The relative paths inside a chapter do not change: an entry at
`vault/library/entries/<ID>.md` still embeds `../../figures/<ID>/<stem>.png`.

This is a boundary, not a second store. The entries, journal, catalog and figure packages keep
their one owner, schema, digest and checks; moving them under `vault/` changes no record, state,
journal row or catalog link. The vault contains only reader-facing material, so the repository's
tests, tooling and `tmp/` never enter the reader's search, graph or file tree. `vault/.obsidian/`
and `vault/.trash/` are Obsidian's local reader state; they are ignored and never a
deliverable or a secret store. Reading needs no plugin, MCP server, sync service or network. The
decision and its alternatives are [ADR 0015](../decisions/0015-the-vault-is-a-dedicated-content-directory.md);
the reading procedure is [open and read the vault in Obsidian](../how-to/open-in-obsidian.md).

## One knowledge area, three classes

`library` owns one area and both sides of the authored/generated line:

- `vault/library/entries/<ID>.md` is the authored knowledge entry, the stored chapter;
- `vault/library/catalog/` is the generated view tree;
- `vault/library/journal/events.tsv` is the append-only editorial log.

There is one catalog owner and one catalog directory: `index.md`, `contents.md`, `topics/` and
`terms.md` are four kinds of page in one projection, not four views with four owners. The view
functions read entries directly and fold the journal to know state. A stale or orphan page is a
check failure, not something a reader should fix. The generated marker, freshness comparison and
view-owned ordering follow the family's view contract. Presentation follows the
[view format](../reference/view-format.md): `index.md` and `terms.md` are record inventory
tables, while `contents.md` and topic pages stay narrative summary lists; the journal TSV and
command output keep their own layouts ([ADR 0023](../decisions/0023-generated-record-views-are-tables.md)).

The journal is an event log, not a second record store: it holds IDs, event names, host-offset
times, chapter material digests and short notes, and it is appended only through lifecycle
commands. The catalog groups entries by the journal fold; `contents.md` and `index.md` show all
three states, while topic pages and `terms.md` list only `verified` entries. There is no
hand-maintained index and no separate catalog tool or database.

## Search is a read-only library command

v0.4 adds `library search`, a read-only query over the existing entry files. It is a command of the
`library` tool, not a new tool or area: no manifest, no Tools table row, no config key, no ID
prefix, no catalog view, no lifecycle event and no state. The `library` command surface now
includes:

```text
library search <terms...> [--state live|verified|drafted|retired|all] [--topic TOPIC] [--limit N] [--any] [--json]
```

Search scans `vault/library/entries/` on demand and returns candidate entries with section-level
locations: `section`, 1-based file `line`, `field`, bounded `snippet` and `why`. It never returns
the full body or synthesises an answer. It matches exact `KNW` ID, title, aliases, topics, summary,
H2/H3 headings and body; HTML comments outside fenced code are blanked while fenced code examples
remain searchable.
Matching is lexical and deterministic — NFKC/casefold normalisation, English term/substring and
Chinese substring — and aliases and topics are the synonym mechanism, with no tokenizer, stemming,
embedding or RAG. Defaults are `--state live` (verified + drafted, verified first on ties), all
terms AND (`--any` for OR) and `--limit 5`. `--state verified` is the starting filter for
authoritative answers; `drafted` is checked separately as an unverified gap; `retired` is
history. Search reports journal state only and does not compute the chapter material digest: a
`verified` hit may be `changed since verified`, so an authoritative answer checks the catalog or
`library check` for drift. No matches is a successful exit 0; usage errors exit 2; library
read/parse errors exit 1 with findings and a summary on stdout and point at `library check`.
The command writes nothing: no entry, journal row, `updated_at`,
lock, catalog page, query log or answer store.

Why not a separate search tool or an index? `library` already parses entries and owns their
schema, state and catalog; a second tool would duplicate that contract for no new area or state,
and an index would be a second store that can go stale before the library is large enough to need
one. A lexical on-demand scan is sufficient and inspectable at the current scale. Search has no
stateful behaviour — no object is created, migrated or archived and no query is recorded — so it
has no `protocol.toml`, no `stm.md` and does not use `state-transition-matrix`; the existing
`knowledge-entry` protocol is untouched. The full command contract is
[tools/library/README.md](../../tools/library/README.md); the decision is
[ADR 0014](../decisions/0014-search-is-a-read-only-library-command.md); the method is the
[search-workflow skill](../../.agents/skills/search-workflow/SKILL.md).

## A second area for generated figures

`figures` owns a separate asset area, `vault/figures/`. It is not a fourth class directory inside
`vault/library/`; that area remains entries, catalog and journal. A figure package is
`vault/figures/<KNW…>/`, one flat directory per live entry and keyed by the entry's immutable ID. It
contains one `figures.py` generator, a PNG and an SVG for every lowercase-hyphenated figure stem,
and an optional matching `.drawio` source. The packages are instance-owned; `tools/figures/` and
its helpers are template-owned. The chapter embeds only the PNG through a relative Markdown image
inside its own package; the generator, SVG and source stay with it as reproducibility and editing
artifacts. The full package and check contract is
[tools/figures/README.md](../../tools/figures/README.md).

Two engines share one semantic style, chosen by the figure's job rather than by taste:

| Figure's job | Engine | Source and outputs |
|---|---|---|
| Data plot, formula-driven geometry, simple annotated schematic | matplotlib | `figures.py` calls `tools/figures/figure_style.py`; PNG and editable SVG |
| Layered structure — block diagram, pipeline, state machine, architecture | draw.io + ELK | semantic `<stem>.drawio` plus a small `figures.py` wrapper; `figure_drawio.py` exports PNG/SVG and writes the laid-out XML back to the source |
| Geometry-critical — mechanism, construction, force/velocity layout | draw.io with `layout=None`, or formula-driven matplotlib | authored coordinates exported as written; no layout engine moves the construction |

Matplotlib is the default for numerical figures and gives exact control of data coordinates.
draw.io gives a real graph model and ELK layout for layered structures that hand-positioned
schematics do not generalise; the hand-positioned class exists because a layout engine must never
silently move geometry that carries the message. The helpers are two small shared modules, not a
plugin framework; a third engine would need its own design. `figure_style.py` supplies the
Okabe-Ito semantic roles, neutral ink, tints, type/line hierarchy, CJK font selection, a 7.4-inch
normal width and 240 dpi PNG plus editable SVG for matplotlib. draw.io sources must author the
same role palette, ink, type and CJK family explicitly; `figure_drawio.py` only runs layout and
exports. The `figure-workflow` skill owns the choice guide, visual system and review; the modules
reduce the cost of applying the matplotlib half and of exporting the draw.io half.

The build seam is explicit. `figures new <KNW…>` scaffolds the generator for a live entry and does
not create a placeholder figure. `figures build [<KNW…>]` runs the generator from the repository
root and needs local matplotlib/numpy for plots and the draw.io desktop CLI only for `.drawio`
sources. `figures check` is static and read-only: package shape, allowed files, PNG/SVG pairs,
vector integrity, references and chapter ownership (`FIG-1`…`FIG-5`), with no engine and no build.
It runs inside the aggregate gate; `build` does not. The draw.io CLI is located through
`[tools.figures].drawio` in the instance `config.toml`, then `DRAWIO_EXE`, then `drawio` or
`draw.io` on `PATH`; a missing CLI fails only the affected build, and no template code carries a
machine path.

A figure is chapter material, not an independently verified record. There is no figure lifecycle,
figure catalog, approval queue or attachment store. What makes the package part of the chapter is
the floor and the material digest described below: `tools/library/chapter.toml` requires at least
one figure (`[figures] minimum = 1`), and `library verify` binds every package file to the chapter.
`figures check` proves the artifact contract; whether the figure carries its claim, matches the
worked example and is readable is judged by the author's open-PNG review and the independent
figure review in the `figure-workflow` skill.

## One protocol, owned by the library

The knowledge loop has an editorial lifecycle, so the kernel supports a single protocol file —
but the protocol belongs to the library, not to a generic layer. `tools/library/tool.toml`
declares `protocol = "protocol.toml"`; every other tool, including `figures`, declares
`protocol = "none"`.

- `tools/library/protocol.toml` names the protocol `knowledge-entry`, its three states
  (`drafted`, `verified`, `retired`), four events (`verify`, `revise`, `retire`, `restore`),
  initial state `drafted`, no terminal state and the command mapping.
- `tools/library/stm.md` is the complete event-by-state matrix. The
  `state-transition-matrix` skill is the method used to write and inspect it; the library's
  check parses it. The skill is not a runtime.
- `tools/library/chapter.toml` is the machine-readable chapter skeleton, now including the
  `[figures] minimum = 1` floor. `library check` and `library verify` use it for readiness; a
  pytest fixture compares it with the human-facing chapter form in the skill, so the runtime check
  never reads `.agents/`.

State is the fold of journal rows, not a field. The **chapter material digest** binds `verify` and
`retire` to exact material: for an entry without a figure package it is the canonical body digest;
with a package it is SHA-256 over a versioned material prefix, the body digest, and every file in
`vault/figures/<ID>/` sorted by relative path and read as bytes. PNG, SVG, generator and `.drawio` source
are all covered. Frontmatter edits and `library touch` do not change the body digest; any body or
figure change does. A verified chapter whose material no longer matches is `changed since
verified` once the catalog is refreshed, and `library index` is what refreshes it; a retired
chapter whose material no longer matches its recorded digest is a problem. `verify` may be repeated
on a verified entry as a self-transition, so re-verifying changed material needs no ceremonial
reopen. `revise` returns a verified entry to drafting with a reason; `retire` keeps the entry for
history; `restore` returns it to drafting without restoring verification. The digest scope and
figure floor are [ADR 0012](../decisions/0012-verified-chapters-bind-their-figure-package.md).

Why not a generic engine or an acceptance queue? One fixed lifecycle does not pay for a state
platform, task states or a session registry. A quality gate is evidence about material, so
`library verify` records a passed review; owner acceptance would be a second truth beside that
evidence and a bottleneck. The owner still reads verified entries and can ask for revision or
retire them — through `revise` and `retire`, not through an `accept` command. For the same reason
figures have no state of their own: the chapter gate covers them.

## Skills are methods, not tools

`.agents/skills/` holds six template-owned method assets, none of them a tool:

- `research-workflow` turns the owner's question and the chapter brief into an evidence base before
  drafting: a research brief, source ledger and evidence map in scratch, with source hierarchy,
  locators, conflicts, limits and gaps handed to the author. It owns no record, area, command,
  verification or editorial state; its evidence map is not a substitute for the verifier opening
  the sources.
- `text-workflow` holds the chapter form, the quality bar, the verifier and cold-reader briefs,
  and the editorial workflow that ends in `library verify --note`. It is the renamed v0.2
  `knowledge-lifecycle` and also owns the figure's placement, caption and alt text as chapter text.
- `figure-workflow` holds figure design, role and engine choice, generation and build mechanics,
  the shared visual style, the author's open-PNG check, and the figure-specific review briefs and
  evidence. It works in `vault/figures/<ID>/` and returns mismatches in caption, alt or placement to the
  `text-workflow` author.
- `search-workflow` is the method for answering from the local library. It classifies the
  question, builds short terms, searches verified first, treats drafts as an explicit gap, reads
  full sections, cites `KNW… §`, and states editorial labels, conflicts and gaps without writing
  state. It is not external research (`research-workflow`) and not chapter authoring or editorial
  state (`text-workflow`); no STM is involved. The tool returns candidates; the skill owns the
  answer.
- `state-transition-matrix` is a generic basic skill for writing a complete event-by-state matrix,
  used for `stm.md`; it is not a chapter-workflow resource.
- `subagent-workflow` is a generic basic skill for delegating independent work to subagents,
  keeping write scopes disjoint, reviewing evidence and integrating as lead. It creates no tool,
  area, task, handoff or state record; when a chapter review is delegated, the acceptance remains
  `quality.md` and `review.md`.

The chapter methods meet at the chapter and its one gate: research supplies the evidence base, the
figure review uses the same verifier and cold-reader passes, and its evidence goes into the same
`library verify --note`. There is no umbrella skill and no separate figure review pass, state or
queue. A skill is discovered by the harness, owns no area, declares no commands and never enables
a tool. Judgment lives in the skill; mechanical facts live in the owning tool's check. The
template and rubric live with the skill so they travel with the method that uses them; docs
describe the design and do not duplicate them. `tools/library/chapter.toml` and the `figures` check
rules are the machine floors; the style modules are shared code, not a method.

`search-workflow` is not a chapter skill: it reads chapters as evidence and never writes, verifies
or revises them. Search returns candidates and the skill owns the answer; it is not a chapter
workflow. Likewise `research-workflow` supplies evidence to the chapter methods; it does not write
chapter prose, verify or change editorial state.

## What is deliberately absent

- **No generic state tool, task/handoff/succession protocols or session registry.** `library`
  owns one fixed protocol; the library, git and the journal are the history.
- **No owner acceptance, submitted state or review queue.** `verified` is a recorded quality
  gate for chapter material, not approval. `accept` and `submit` commands do not exist.
- **No revision packets, revision tokens or mutable ledger.** An append-only journal and chapter
  material digest carry the editorial history; an evidence directory is deferred until it is
  designed.
- **No delete or purge command.** Withdrawing knowledge is `retire`, which keeps the entry and
  its history; `restore` opens a new draft. An entry with journal history is never physically
  deleted.
- **No figure lifecycle, figure catalog, figure approval queue, screenshot import or attachment
  store.** Figures are generated chapter material bound to the chapter's verification.
  Non-generated evidence and attachments remain a later design. `figures check` verifies
  artifacts, not beauty; visual quality is judged by opening the PNG and by the figure review.
- **No search index, embedding store, RAG service, query history, saved search or answer store.**
  `library search` is a read-only, lexical, on-demand query over existing entries; a hit is a
  candidate, not coverage, and the answer is the `search-workflow` method. Search adds no tool,
  area or STM, and the `knowledge-entry` lifecycle is unchanged.
- **No Obsidian plugin, MCP server, projection vault, export copy or sync service is required to
  read.** `vault/` is the canonical content directory; `vault/.obsidian/` is ignored local reader state.
  A future external-client or MCP decision is separate and must not turn the vault into a second
  write path.
- **No research record store.** The research brief, source ledger and evidence map are disposable
  scratch; citations remain inline in the chapter. Research adds no record schema, area, command,
  journal event or verification state.
- **No score, levels or finding quotas.** The quality bar is pass/fail with findings.
- **No optional tools and no second index.** Every tool serves the knowledge loop; topics and
  terms are views of entries, not maintained lists; `library search` scans entries on demand and
  keeps no index of its own; the root is authored-only and the generated home lives under
  `vault/library/catalog/`.
- **No template or rubric in docs.** They are method assets in the chapter method skills; the
  machine floors are in `tools/library/chapter.toml` and `tools/figures/`.

`update` is the exception that proves the ownership rule: it owns no records and no area. It
reads local `VERSION`, the configured release source and release tags, then writes only the
disposable cache under `tmp/cache/update/`. Merging is Agent-owned and keeps knowledge content
out of scope.

## Checks have owners

Each tool returns problems for its own area. `python tools/tools.py check` aggregates them and
owns repository-wide contracts (docs layout, links, caches, tool order). The aggregate gate
shows problems only. `python tools/tools.py library check` shows problems and notes: a drafted
chapter's missing readiness — including a missing figure — is a note that does not turn the
aggregate gate red, while the same gap in a `verified` entry is a problem. `library verify` runs
strict readiness (the figure floor included) and writes no event when it fails. A verified chapter
whose body or figure package changed is a `changed since verified` note once the catalog is fresh;
a stale catalog is still a problem, repaired with `library index`. A retired chapter whose material
no longer matches its recorded digest is a problem.

`figures check` adds its static rules to the aggregate gate: package shape, allowed files, PNG/SVG
pairs, `.drawio` exports, SVG vector integrity, path ownership and references. It never runs a
generator or engine. `figures build` is a local step and its failures do not make `check` red; it
writes artifacts but never edits chapter text or library state.

`library search` adds no check domain: it persists nothing, so there is no search state for
`library check` or the aggregate gate to validate. `library check`, `figures check` and `check`
keep their v0.3 meaning.

A check is read-only; its findings are reported, never repaired silently. A green result is
evidence only for the rules that ran and is a floor, not a certificate that a chapter teaches
well; the quality gate is the recorded review behind `verify`, and the figure review is part of
that gate.
