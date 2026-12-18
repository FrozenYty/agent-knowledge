# 0006 — citations are inline, not bibliography fields

- **Status:** Accepted
- **Date:** 2026-12-18
- **Supersedes:** —
- **Superseded by:** —

## Context

The first field draft put a `sources` list of title/url records in every note's frontmatter. A
concept may cite many sources; a full bibliography in metadata grows unbounded, duplicates full
links in every note and is not the reader's first need.

## Decision

Public authoritative sources are cited inline, at the claim, with ordinary Markdown links and
enough attribution to judge them. A record has no `sources`, `references` or bibliography field,
and there is no source registry or generated bibliography. A short `Further reading` prose
section is optional; it is not a full reference list and carries no schema.

## Rationale

The reader checks a claim where it is made. Inline attribution keeps the evidence beside the
claim and avoids a second structured store to maintain. It also keeps the record schema small:
every metadata field still has a distinct catalog consumer.

## Consequences

- `library check` does not validate source metadata; the author is responsible for public,
  authoritative, verifiable links.
- Changing one source link is a body edit plus `library touch`; no registry migration.
- A future formal citation flow would be an explicit new design, not a hidden frontmatter field.

## Revisit when

- the library needs automated source auditing or an institutional citation format;
- a record's citations become too dense for inline links to serve the reader.
