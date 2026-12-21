# Tool design

The workspace is a small set of tools over one checkout. It inherits the agent-workspace habit of
locating every durable fact in exactly one owned area, but it is not a workbench: there are no
tasks, handoffs, succession records or session registry. The durable fact is the knowledge
library itself, with one editorial lifecycle owned by the library that needs it.

## One engine, five tools

`tools/tools.py` discovers `tools/*/tool.toml`, validates the manifest, builds the command tree
and dispatches. `tools/lib.py` holds the shared host-independent vocabulary: RFC 3339 time, the
time-ordered ID allocator and the small Markdown subset used by entries.

A tool owns:

- its area (if it has one), its commands and its checks;
- its owner README, which is the manual for its contract;
- the rules that hold only for its entries.

The kernel knows no tool by name. A new tool inserts by declaring a manifest and a name; a new
knowledge view is a function on the library, not a new database. A manifest may also declare a
protocol file; the kernel validates that declaration and the file's presence without becoming a
generic state engine. The owning tool defines and checks the protocol.

## One area, three classes

`library` owns one area and both sides of the authored/generated line:

- `library/entries/<ID>.md` is the authored knowledge entry, the stored chapter;
- `library/catalog/` is the generated view tree;
- `library/journal/events.tsv` is the append-only editorial log.

There is one catalog owner and one catalog directory: `index.md`, `contents.md`, `topics/` and
`terms.md` are four kinds of page in one projection, not four views with four owners. The view
functions read entries directly and fold the journal to know state. A stale or orphan page is a
check failure, not something a reader should fix. The generated marker, freshness comparison and
view-owned ordering follow the family's view contract.

The journal is an event log, not a second record store: it holds IDs, event names, host-offset
times, body digests and short notes, and it is appended only through lifecycle commands. The
catalog groups entries by the journal fold; `contents.md` and `index.md` show all three states,
while topic pages and `terms.md` list only `verified` entries. There is no hand-maintained index
and no separate catalog tool or database.

## One protocol, owned by the library

The knowledge loop has an editorial lifecycle, so the kernel supports a single protocol file —
but the protocol belongs to the library, not to a generic layer. `tools/library/tool.toml`
declares `protocol = "protocol.toml"`; every other tool declares `protocol = "none"`.

- `tools/library/protocol.toml` names the protocol `knowledge-entry`, its three states
  (`drafted`, `verified`, `retired`), four events (`verify`, `revise`, `retire`, `restore`),
  initial state `drafted`, no terminal state and the command mapping.
- `tools/library/stm.md` is the complete event-by-state matrix. The
  `state-transition-matrix` skill is the method used to write and inspect it; the library's
  check parses it. The skill is not a runtime.
- `tools/library/chapter.toml` is the machine-readable chapter skeleton. `library check` and
  `library verify` use it for readiness; a pytest fixture compares it with the human-facing
  chapter form in the skill, so the runtime check never reads `.agents/`.

State is the fold of journal rows, not a field. The canonical body digest binds `verify` and
`retire` to an exact text; frontmatter edits and `library touch` do not change it. `verify` may
be repeated on a verified entry as a self-transition, so re-verifying a changed body needs no
ceremonial reopen. `revise` returns a verified entry to drafting with a reason; `retire` keeps
the entry for history; `restore` returns it to drafting without restoring verification.

Why not a generic engine or an acceptance queue? One fixed lifecycle does not pay for a state
platform, task states or a session registry. A quality gate is evidence about a body, so
`library verify` records a passed review; owner acceptance would be a second truth beside that
evidence and a bottleneck. The owner still reads verified entries and can ask for revision or
retire them — through `revise` and `retire`, not through an `accept` command.

## Skills are methods, not tools

`.agents/skills/` holds template-owned method assets. `knowledge-lifecycle` contains the chapter
form, the quality bar, the verifier and cold-reader briefs, and the workflow that ends in
`library verify --note`. `state-transition-matrix` is a generic basic skill for writing a
complete event-by-state matrix, used for `stm.md`; it is not a knowledge-lifecycle resource.
`subagent-workflow` is a generic basic skill for delegating independent work to subagents,
keeping write scopes disjoint, reviewing evidence and integrating as lead. It is not a
knowledge-lifecycle resource and creates no tool, area, task, handoff or state record; when a
chapter review is delegated, the acceptance remains `quality.md` and `review.md`.

A skill is discovered by the harness, owns no area, declares no commands and never enables a
tool. Judgment lives in the skill; mechanical facts live in the owning tool's check. The template
and rubric live with the skill so they travel with the method that uses them; docs describe the
design and do not duplicate them.

## What is deliberately absent

- **No generic state tool, task/handoff/succession protocols or session registry.** `library`
  owns one fixed protocol; the library, git and the journal are the history.
- **No owner acceptance, submitted state or review queue.** `verified` is a recorded quality
  gate for a body digest, not approval. `accept` and `submit` commands do not exist.
- **No revision packets, revision tokens or mutable ledger.** An append-only journal and body
  digest carry the editorial history; an evidence directory is deferred until it is designed.
- **No delete or purge command.** Withdrawing knowledge is `retire`, which keeps the entry and
  its history; `restore` opens a new draft. An entry with journal history is never physically
  deleted.
- **No score, levels or finding quotas.** The quality bar is pass/fail with findings.
- **No optional tools and no second index.** Every tool serves the knowledge loop; topics and
  terms are views of entries, not maintained lists; the root is authored-only and the generated
  home lives under `library/catalog/`.
- **No template or rubric in docs.** They are method assets in the skill; the machine floor is
  in `tools/library/chapter.toml`.

`update` is the exception that proves the ownership rule: it owns no records and no area. It
reads local `VERSION`, the configured release source and release tags, then writes only the
disposable cache under `tmp/cache/update/`. Merging is Agent-owned and keeps knowledge content
out of scope.

## Checks have owners

Each tool returns problems for its own area. `python tools/tools.py check` aggregates them and
owns repository-wide contracts (docs layout, links, caches, tool order). The aggregate gate
shows problems only. `python tools/tools.py library check` shows problems and notes: a drafted
chapter's missing readiness is a note that does not turn the aggregate gate red, while the same
gap in a `verified` entry is a problem. `library verify` runs strict readiness and writes no
event when it fails. A verified body that changed is a `changed since verified` note once the
catalog is fresh; a stale catalog is still a problem, repaired with `library index`.

A check is read-only; its findings are reported, never repaired silently. A green result is
evidence only for the rules that ran and is a floor, not a certificate that a chapter teaches
well; the quality gate is the recorded review behind `verify`.
