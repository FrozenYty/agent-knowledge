# 0005 — record IDs use prefix, UTC and a Crockford suffix

- **Status:** Accepted
- **Date:** 2026-12-18
- **Supersedes:** —
- **Superseded by:** —

## Context

A title-as-filename makes identity depend on wording: retitling breaks links and figure packages,
two concepts may collide on a slug, and a vague question would become the permanent file name.
The older workspace allocated `K` + timestamp + a per-second ledger sequence.

## Decision

A knowledge file ID is `KNW` + UTC `YYYYMMDDTHHMMSSZ` + a four-character Crockford Base32 suffix,
for example `KNW20261218T213000Z0ABC`. `lib.new_id` chooses the suffix above the highest existing
suffix for the current (or newest existing) second in a bounded random window. There is no
ledger; the directory of existing entries is the allocation state. `library new` is the only
allocator for knowledge IDs. IDs are immutable and never derived from title, topic or question.

## Rationale

The ID is identity and the link target; title is display. A retitle, topic change or summary edit
must not move any record or figure package. The shared family shape gives order within a second,
human-plausible chronology and a path that survives a change of understanding. Removing the
ledger drops a second allocation record that would have to agree with the files; the bounded
window makes ordering deterministic from the directory alone.

## Consequences

- `library/<ID>.md` and `figures/<ID>/` share one stable key.
- `title` is now a required field, repeated as the H1.
- Deletion and migration, not rename, are the only ways an ID changes; an ID is not reused.
- The template does not inherit the old `K` + ledger generator.

## Revisit when

- concurrent writers or offline branches make directory scanning insufficient for allocation;
- an external system requires a different identifier form.
