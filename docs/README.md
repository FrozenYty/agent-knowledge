# Docs — router

This directory holds what is true about the design, not the library's data. It routes by the
question a reader has; it is not an index of every page.

An AI assistant starting a session follows [AGENTS.md](../AGENTS.md) first. This page answers
where a topic lives; every owner document or reference owns its exact rule.

| I want to… | Read |
|---|---|
| understand why this design is what it is | [explanation/philosophy.md](explanation/philosophy.md) |
| understand why the tools are shaped this way | [explanation/tool-design.md](explanation/tool-design.md) |
| understand checks, the figure contract, the quality bar, review and what `verified` means | [explanation/quality-model.md](explanation/quality-model.md) |
| understand why search is a read-only library command | [ADR 0014](decisions/0014-search-is-a-read-only-library-command.md) |
| learn the knowledge vocabulary in one page | [reference/concepts.md](reference/concepts.md) |
| see what is still open | [roadmap.md](roadmap.md) |
| understand why a past choice changed | [decisions/](decisions/) |
| look up the current system | [reference/architecture.md](reference/architecture.md) |
| look up the Start/Finish lifecycle, admission rules, phase tables or root views | [reference/lifecycle.md](reference/lifecycle.md), [../tools/README.md](../tools/README.md), [reference/architecture.md](reference/architecture.md), [ADR 0022](decisions/0022-two-phase-lifecycle.md) |
| look up the tool output contract: streams, exit codes, event grammar, structured formats and version display | [reference/output-contract.md](reference/output-contract.md) |
| look up which generated views are tables, their exact columns, cell and empty rules, or why contents/topics stay lists | [reference/view-format.md](reference/view-format.md), [ADR 0023](decisions/0023-generated-record-views-are-tables.md), [tools/library/README.md](../tools/library/README.md) |
| understand the root/context runtime and the test layers | [ADR 0017](decisions/0017-inject-the-knowledge-root-and-run-tests-in-process.md), [tests/README.md](../tests/README.md) |
| look up the tools, areas and owner documents | [reference/roles.md](reference/roles.md) |
| look up the timestamp formats and their roles | [reference/time.md](reference/time.md) |
| look up the ID format and ordering | [reference/ids.md](reference/ids.md) |
| open and read the direct Obsidian vault | [how-to/open-in-obsidian.md](how-to/open-in-obsidian.md) |
| write, verify, revise or retire a knowledge entry | [how-to/write-a-knowledge-file.md](how-to/write-a-knowledge-file.md) |
| make, rebuild or visually review a chapter figure | [how-to/make-a-figure.md](how-to/make-a-figure.md) |
| check for or apply a template update | [how-to/apply-template-update.md](how-to/apply-template-update.md) |
| search the library and answer from it | [search-workflow SKILL.md](../.agents/skills/search-workflow/SKILL.md), [library search contract](../tools/library/README.md) |
| research the evidence for a new or revised chapter | [research-workflow SKILL.md](../.agents/skills/research-workflow/SKILL.md), [evidence reference](../.agents/skills/research-workflow/references/evidence.md) |
| follow the chapter text and editorial method | [text-workflow SKILL.md](../.agents/skills/text-workflow/SKILL.md) |
| follow the figure design and review method | [figure-workflow SKILL.md](../.agents/skills/figure-workflow/SKILL.md) |
| follow the library-question search and citation method | [search-workflow SKILL.md](../.agents/skills/search-workflow/SKILL.md) |
| use the state-transition-matrix method | [state-transition-matrix SKILL.md](../.agents/skills/state-transition-matrix/SKILL.md) |
| use the subagent-workflow method | [subagent-workflow SKILL.md](../.agents/skills/subagent-workflow/SKILL.md) |
| author or inspect a skill package | [reference/skills.md](reference/skills.md) |
| read the chapter form, quality bar or review briefs | [chapter.md](../.agents/skills/text-workflow/references/chapter.md), [quality.md](../.agents/skills/text-workflow/references/quality.md), [review.md](../.agents/skills/text-workflow/references/review.md) |
| read the figure design, style, engine or review references | [figure.md](../.agents/skills/figure-workflow/references/figure.md), [style.md](../.agents/skills/figure-workflow/references/style.md), [engines.md](../.agents/skills/figure-workflow/references/engines.md), [review.md](../.agents/skills/figure-workflow/references/review.md) |
| look up the knowledge-entry protocol and state matrix | [tools/library/README.md](../tools/library/README.md), [protocol.toml](../tools/library/protocol.toml), [stm.md](../tools/library/stm.md) |
| look up the chapter readiness contract and figure floor | [tools/library/chapter.toml](../tools/library/chapter.toml) |
| look up the entry, journal and catalog contract | [tools/library/README.md](../tools/library/README.md) |
| look up the figure package, engine and check contract | [tools/figures/README.md](../tools/figures/README.md) |
| look up the update tool, cache layout, retry/deadline or release contract | [tools/update/README.md](../tools/update/README.md), [ADR 0020](decisions/0020-bound-update-retries-with-an-invocation-deadline.md) |

The research method and evidence reference are method assets in the `research-workflow` skill; the
chapter template, quality bar and review briefs are method assets in the `text-workflow` skill;
figure design, style, engines and visual review are method assets in the `figure-workflow` skill;
the local-library question method and citation discipline are in the `search-workflow` skill. They
are not docs pages. The docs explain the system; the skill is what a researcher, author, reviewer
or searcher loads when acting; the tools own the machine-checkable floors.

## Foundational decisions

The decisions directory is chronological, not a reading path. If you are new and need the main
shape without reading all of it, start with:

- [0001 — agent-knowledge is its own template line](decisions/0001-agent-knowledge-is-its-own-template-line.md)
- [0002 — knowledge records are not state protocols](decisions/0002-knowledge-records-are-not-state-protocols.md) — superseded by 0009
- [0003 — library owns its generated catalog](decisions/0003-library-owns-its-generated-catalog.md)
- [0004 — time fields use host-offset RFC 3339](decisions/0004-time-fields-use-host-offset-rfc3339.md)
- [0005 — record IDs use prefix, UTC and a Crockford suffix](decisions/0005-record-ids-use-prefix-utc-and-crockford-suffix.md)
- [0006 — citations are inline, not bibliography fields](decisions/0006-citations-are-inline-not-bibliography-fields.md)
- [0007 — template releases use annotated tags and update snapshots](decisions/0007-template-releases-use-annotated-tags-and-update-snapshots.md)
- [0008 — library holds entries, catalog and journal](decisions/0008-library-holds-entries-catalog-and-journal.md)
- [0009 — knowledge entries have a verified lifecycle](decisions/0009-knowledge-entries-have-a-verified-lifecycle.md) — digest scope extended by 0012
- [0010 — chapters follow a textbook form and a quality gate](decisions/0010-chapters-follow-a-textbook-form-and-a-quality-gate.md) — workflow names updated by 0013
- [0011 — figures are generated dual-engine chapter assets](decisions/0011-figures-are-generated-dual-engine-chapter-assets.md)
- [0012 — verified chapters bind their figure package](decisions/0012-verified-chapters-bind-their-figure-package.md)
- [0013 — text and figure workflows are separate skills](decisions/0013-text-and-figure-workflows-are-separate-skills.md)
- [0014 — search is a read-only library command](decisions/0014-search-is-a-read-only-library-command.md)
- [0015 — the vault is a dedicated content directory](decisions/0015-the-vault-is-a-dedicated-content-directory.md) — content and reader boundary under `vault/`
- [0016 — research is a first-class method skill](decisions/0016-research-is-a-first-class-method-skill.md) — evidence brief before chapter authoring
- [0017 — inject the knowledge root and run tests in process](decisions/0017-inject-the-knowledge-root-and-run-tests-in-process.md)
- [0018 — add a cached update notice](decisions/0018-add-a-cached-update-notice.md) — notice cache and failure reporting revised by 0019; update retry/deadline timing added by 0020
- [0019 — adopt a tool output contract](decisions/0019-adopt-a-tool-output-contract.md)
- [0020 — bound update retries with an invocation deadline](decisions/0020-bound-update-retries-with-an-invocation-deadline.md)
- [0021 — explicit startup order drives the generated startup view](decisions/0021-explicit-startup-order.md)
- [0022 — Start and Finish are a symmetric two-phase lifecycle](decisions/0022-two-phase-lifecycle.md)
- [0023 — Generated record views are tables](decisions/0023-generated-record-views-are-tables.md)

## Type directories

- `explanation/` — why the current design is reasonable. Narrative, not procedure.
- `reference/` — stable facts and contracts: the system now, the formats, the vocabulary.
- `how-to/` — procedures: prerequisites, steps, verification. One page answers one goal; step
  headings are verb-led and unnumbered, and a numbered list carries a sequence inside a step.
- `decisions/` — architecture decision records: one decision per file, four-digit numbering.

## Subject layers

A type directory may contain at most one subject layer:

```text
docs/<type>/<subject>/<page>.md
```

A subject directory is allowed only when:

- it holds at least two Markdown pages;
- every page belongs to that type;
- the pages share one stable subject, not a status, tool, version or temporary arrangement;
- its name is lowercase and hyphenated and names the subject, not the type;
- it has no `README.md` or index page;
- it has no further directories;
- it is reachable from this router or an existing owner page.

A single page stays at the type root. If a subject falls back to one page, the page moves to the
type root and the subject directory disappears. `decisions/` stays flat because an ADR's identity
is its number.

## Rules

- One page answers one question; its type is the first directory under `docs/`.
- `docs/` root holds only `README.md` and `roadmap.md`; every other page lives in a type
  directory.
- Adding a page means adding a file in the right directory, or in an allowed subject layer.
  Adding a new type directory is additive; existing pages never move.
- No hand-maintained corpus index. A list over documents is generated or absent; this router
  routes by question instead.
- The root [README](../README.md) links this router, and every page under `how-to/` is named
  here; `check` enforces both.
- Write an ADR when a choice changes a dependency direction, ownership, a long-lived format or
  interface, optionality, or a rule a future session must follow. A page move, wording change or
  tool implementation detail does not earn one.
- Every page is English.

Research, chapter templates, quality bars and review briefs are method assets in `.agents/skills/`,
not docs pages; figure design, style, engines and visual review live there too. The docs explain
the system; the skills carry the method; owner READMEs own the machine contracts.
