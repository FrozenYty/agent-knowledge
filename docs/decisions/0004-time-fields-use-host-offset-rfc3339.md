# 0004 — time fields use host-offset RFC 3339

- **Status:** Accepted
- **Date:** 2026-12-18
- **Supersedes:** —
- **Superseded by:** —

## Context

The earlier knowledge workspace stored `created` in UTC and a date-only `checked` field. The
sibling workspace has one timestamp spelling: RFC 3339 with seconds and an explicit host offset.
Knowledge needs a content freshness field without reintroducing review or duplicate creation
time.

## Decision

`updated_at` is an instant written as RFC 3339 with the host offset, for example
`2026-12-18T22:30:00+08:00`, produced only by `lib.now_stamp()`. There is no `created` field: the
ID embeds the UTC creation instant and `lib.view_id_stamp` can render it. Dates stay
`YYYY-MM-DD`; no instant is stored as a bare date. Generated views render times through
`lib.view_stamp`.

## Rationale

The workspace is a single-machine, single-timezone reading and audit surface. An explicit offset
keeps the instant exact while the stored spelling is readable to its owner; IDs keep UTC because
they are ordering keys, not display timestamps. Storing a separate UTC `created` next to an ID
that already encodes the same instant would create two truths. A date-only `updated_at` would
lose ordering inside a day and is not an instant.

## Consequences

- `lib.now_stamp`, `parse_stamp`, `view_stamp` and `date_of` are the only time entry points.
- `updated_at` is set by `library new`, `library touch` or a deliberate metadata edit, never by
  hand-formatting.
- A second timezone or external exchange is a boundary that converts to UTC `Z` there.

## Revisit when

- a second timezone, an external API, future events or DST scheduling appears;
- sub-second precision or string-sorted timestamps become requirements.
