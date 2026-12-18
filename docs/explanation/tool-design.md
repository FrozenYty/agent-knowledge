# Tool design

The workspace is a small set of tools over one checkout. It inherits the agent-workspace habit of
locating every durable fact in exactly one owned area, but it is not a workbench: there is no
state protocol and no lifecycle queue here. The durable fact is the knowledge library itself.

## One engine, five tools

`tools/tools.py` discovers `tools/*/tool.toml`, validates the manifest, builds the command tree
and dispatches. `tools/lib.py` holds the shared host-independent vocabulary: RFC 3339 time, the
time-ordered ID allocator and the small Markdown subset used by records.

A tool owns:

- its area (if it has one), its commands and its checks;
- its owner README, which is the manual for its contract;
- the rules that hold only for its records.

The kernel knows no tool by name. A new tool inserts by declaring a manifest and a name; a new
knowledge view is a function on the library, not a new database.

## Records and views

A **record** is the authored fact. A **view** is a deterministic projection of records: it is
generated, carries a marker, and is checked against a fresh fold. Views never carry authority
beyond their records; when they disagree, regenerate or fail the check.

`library` owns both sides of that line:

- `library/<ID>.md` is the record;
- `library/catalog/` is the generated view tree.

This is why there is no separate `catalog` tool, no catalog store and no hand-maintained index.
The view functions read records directly and regenerate every page. A stale or orphan page is a
check failure, not something a reader should fix.

The view contract is borrowed from the family's state views without borrowing their lifecycle:
single source, deterministic output, marked generated text, freshness check, view-owned order
and counts derived from the same list. There is no `status` field to order by; recency comes from
`updated_at`.

## What is deliberately absent

- **No protocol layer or STM.** Knowledge records have no states and no transitions. A protocol
  would require a status field and a lifecycle the owner explicitly rejected.
- **No session registry or handoff.** The single problem is the library; git is the audit trail
  and `updated_at` is the freshness fact.
- **No optional tools.** Every tool that exists serves the knowledge loop; an unused capability
  is not carried in the name of reuse.
- **No second index.** Topics and terms are views of records, not maintained lists. The root is
  authored-only; the generated home lives under `library/catalog/`.

`update` is the exception that proves the ownership rule: it owns no records and no area. It
reads the local `VERSION`, the configured release source and the release tags, then writes only
the disposable cache under `tmp/cache/update/`. Merging is Agent-owned and keeps knowledge
content out of scope.

## Checks have owners

Each tool returns problems for its own area. `check` aggregates them and owns repository-wide
contracts (docs layout, links, caches, tool order). A check is read-only; its findings are
reported, never repaired silently. A green result is evidence only for the rules that ran.
