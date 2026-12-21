# 0008 — library holds entries, catalog and journal

- **Status:** Accepted
- **Date:** 2026-12-20
- **Supersedes:** —
- **Superseded by:** —

## Context

The library began as a flat directory of `library/<KNW…>.md` knowledge entries beside a
generated `library/catalog/` ([ADR 0003](0003-library-owns-its-generated-catalog.md),
[ADR 0005](0005-record-ids-use-prefix-utc-and-crockford-suffix.md)). v0.2 adds an append-only
editorial journal, and the area needs to show three different classes of file at a glance:
authored entries, generated views and event history. The area must keep one owner and the name
`library`.

Two questions have to stay separate: where each class of file lives, and whether a knowledge
entry has an editorial lifecycle. This ADR settles only the first.

## Decision

`library` remains the single knowledge area and the single tool that owns it. Its files are
grouped into three class directories:

```text
library/
├── entries/       authored knowledge entries; flat, one <KNW…>.md per entry, no topic folders
├── catalog/       generated views: index.md, contents.md, topics/<topic>.md, terms.md
└── journal/       append-only editorial events: events.tsv
```

- `library/entries/` is instance-owned authored content. An entry's filename stem is its ID.
- `library/catalog/` is generated and written only by `library index` and the lifecycle commands.
- `library/journal/` is instance-owned, append-only editorial state written only by lifecycle
  commands.
- `library` is the only owner of all three classes. There is no second index, no separate
  catalog tool and no second knowledge area.
- `entries/` and `journal/` may be absent in a pristine clone; absence means an empty set. Do not
  add `.gitkeep`; `library new` and the first lifecycle event create the directories they need.
- `figures/`, when its tool arrives, stays a separate asset area owned by the future `figures`
  tool; it is not a library class directory.

This ADR makes no state claim. It does not say that an entry has states, does not define
transitions and does not supersede [ADR 0002](0002-knowledge-records-are-not-state-protocols.md);
the lifecycle question is settled separately in [ADR 0009](0009-knowledge-entries-have-a-verified-lifecycle.md).

[ADR 0003](0003-library-owns-its-generated-catalog.md) remains Accepted: `library` still owns its
catalog. This ADR records the current consequences of that decision: the catalog is one class
directory inside the library and, under ADR 0009, it folds the journal state when grouping
entries. The path `library/<KNW…>.md` in ADR 0003 and ADR 0005 is historical; current entries
live at `library/entries/<KNW…>.md`, while the ID contract of ADR 0005 is unchanged.

## Rationale

One owner keeps the catalog's authority with the entries behind it and avoids a second place to
record knowledge. Making authored, generated and append-only files visible as separate
directories lets each carry its own ownership and mutability rule without inventing a second
tool. Keeping the name `library` preserves the vocabulary, commands and identity the workspace
already uses; the change is inside the area, not a rename of it.

A flat `entries/` directory keeps the ID as the stable path component and keeps topics as
catalog views rather than folders that would move when a categorization changes. A separate
`journal/` directory leaves room for editorial history without turning the entries into event
logs. v0.2 needs only `events.tsv`; a future evidence directory is not created before it is
designed.

## Consequences

- `LIB-1` permits only `entries/`, `catalog/` and `journal/` under `library/`, with flat
  `<ID>.md` files in `entries/`.
- `library new` writes `library/entries/<ID>.md`; catalog links are relative to that location.
- `library/entries/` and `library/journal/` are instance-owned and never overwritten by a
  template update; `library/catalog/` is generated and regenerated; `.agents/skills/` is
  template-owned method material.
- The journal and its state fold are defined by ADR 0009; this ADR alone does not make the
  library stateful.
- A template update from v0.1 must move `library/<KNW…>.md` entries to `library/entries/`,
  update relative link depths and regenerate the catalog; entries without a journal row are
  drafted. `figures/` is unaffected.
- The root stays authored-only; there is no root catalog.

## Revisit when

- a second knowledge entry family or asset class needs its own directory or owner;
- figure packages or another asset class need to live inside the library rather than in their
  own tool's area;
- concurrent writers or per-entry evidence files make the three class directories insufficient.
