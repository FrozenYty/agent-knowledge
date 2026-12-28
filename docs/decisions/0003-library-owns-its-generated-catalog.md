# 0003 — library owns its generated catalog

- **Status:** Accepted
- **Date:** 2026-12-18
- **Supersedes:** —
- **Superseded by:** —

> Format note added by [ADR 0023](0023-generated-record-views-are-tables.md): `index.md` and
> `terms.md` are Markdown tables, while `contents.md` and `topics/<topic>.md` stay narrative
> lists (linked title, summary, date). Catalog ownership, freshness, link and no-schema rules
> here are unchanged; the grammar is [view-format.md](../reference/view-format.md).

## Context

Knowledge records need browsable views: all entries, topic pages, a term index and a home page.
Those views could live in a separate `catalog` tool or be maintained by hand.

## Decision

`library` owns both `library/<KNW…>.md` records and `library/catalog/` generated views. The
views are `index.md`, `contents.md`, `topics/<topic>.md` and `terms.md`. The root is authored
only; the home page is reached through `library/catalog/index.md` from the root README.

## Rationale

A view has no authority apart from the records it projects. Keeping it with the record owner
gives one writer, one freshness check and one place to add a view. The family rule that generated
views stay in the owning area also prevents the root from becoming a generated landing page. A
separate catalog tool would be a second owner for the same knowledge without adding a distinct
fact.

## Consequences

- `library index` regenerates the whole catalog and removes orphan generated pages.
- `library check` compares every view with a fresh fold; stale or missing views fail.
- No root `index.md` and no top-level `catalog/` area exist.
- A view module can grow new projections without new storage or schema fields.

## Revisit when

- a second record family needs views over the same data under a different owner;
- rendering cost makes a cached projection necessary.
