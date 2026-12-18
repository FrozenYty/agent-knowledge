# Docs — router

This directory holds what is true about the design, not the library's data. It routes by the
question a reader has; it is not an index of every page.

An AI assistant starting a session follows [AGENTS.md](../AGENTS.md) first. This page answers
where a topic lives; every owner document or reference owns its exact rule.

| I want to… | Read |
|---|---|
| understand why this design is what it is | [explanation/philosophy.md](explanation/philosophy.md) |
| understand why the tools are shaped this way | [explanation/tool-design.md](explanation/tool-design.md) |
| learn the knowledge vocabulary in one page | [reference/concepts.md](reference/concepts.md) |
| see what is still open | [roadmap.md](roadmap.md) |
| understand why a past choice changed | [decisions/](decisions/) |
| look up the current system | [reference/architecture.md](reference/architecture.md) |
| look up the tools, areas and owner documents | [reference/roles.md](reference/roles.md) |
| look up the timestamp format | [reference/time.md](reference/time.md) |
| look up the ID format and ordering | [reference/ids.md](reference/ids.md) |
| write or revise a knowledge record | [how-to/write-a-knowledge-file.md](how-to/write-a-knowledge-file.md) |
| check for or apply a template update | [how-to/apply-template-update.md](how-to/apply-template-update.md) |
| look up the update tool, cache layout or release contract | [../tools/update/README.md](../tools/update/README.md) |
| look up the knowledge record and view contract | [../tools/library/README.md](../tools/library/README.md) |

## Foundational decisions

The decisions directory is chronological, not a reading path. If you are new and need the main
shape without reading all of it, start with:

- [0001 — agent-knowledge is its own template line](decisions/0001-agent-knowledge-is-its-own-template-line.md)
- [0002 — knowledge records are not state protocols](decisions/0002-knowledge-records-are-not-state-protocols.md)
- [0003 — library owns its generated catalog](decisions/0003-library-owns-its-generated-catalog.md)
- [0004 — time fields use host-offset RFC 3339](decisions/0004-time-fields-use-host-offset-rfc3339.md)
- [0005 — record IDs use prefix, UTC and a Crockford suffix](decisions/0005-record-ids-use-prefix-utc-and-crockford-suffix.md)
- [0006 — citations are inline, not bibliography fields](decisions/0006-citations-are-inline-not-bibliography-fields.md)
- [0007 — template releases use annotated tags and update snapshots](decisions/0007-template-releases-use-annotated-tags-and-update-snapshots.md)

## Type directories

- `explanation/` — why the current design is reasonable. Narrative, not procedure.
- `reference/` — stable facts and contracts: the system now, the formats, the vocabulary.
- `how-to/` — procedures: prerequisites, steps, verification. One page answers one goal; step
  headings are verb-led and unnumbered.
- `decisions/` — architecture decision records: one decision per file, four-digit numbering.

A page stays flat in its type directory until a second page shares the same stable subject; an
ADR's identity is its number.
