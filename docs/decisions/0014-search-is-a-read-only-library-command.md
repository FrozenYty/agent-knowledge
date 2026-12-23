# 0014 — search is a read-only library command

- **Status:** Accepted
- **Date:** 2026-12-23
- **Supersedes:** —
- **Superseded by:** —

## Context

By v0.3 the library holds authored chapters, their generated figure packages and the unchanged
`text-workflow` and `figure-workflow` chapter methods. Owners and agents can read the catalogs or
list entries by state, but there is no way to ask which entry or section mentions a concept, an
alias, a topic or a phrase. A growing library needs retrieval: reading every entry to find one
section does not scale, and an answer that cites `KNW… §` needs a reliable way to locate the
section first.

Several shapes could provide that. A separate search tool would need its own manifest, area and
owner document while repeating the library's entry parsing and state fold. A persistent index or
embedding store would introduce a second copy of the corpus, a freshness question and ranking
state before a real corpus has shown the need. Saving queries, answers or feedback would create a
new stateful object with its own lifecycle and protocol. Search also has to stay distinct from the
two chapter methods and from external research: finding a local candidate is not writing a
chapter, verifying one, or mixing in outside evidence.

The template already has a public method-skill contract
([ADR 0013](0013-text-and-figure-workflows-are-separate-skills.md)) and a single fixed
`knowledge-entry` protocol. The question is where retrieval belongs, what state it may touch, and
what the agent still has to do before an answer can be called evidence.

## Decision

**Search is a read-only command of the existing `library` tool.** Its contract is:

```text
library search <terms...> [--state live|verified|drafted|retired|all] [--topic TOPIC] [--limit N] [--any] [--json]
```

- **No new tool, area or schema.** `search` is a `library` subcommand with `mutates = false`. The
  tool table, areas, `config.toml`, ID prefixes, catalog views and protocol declaration are
  unchanged. There is no `search` tool, area, directory, prefix, config key or catalog page.
- **On demand and lexical.** Each query scans `library/entries/` directly. It searches exact `KNW`
  ID, title, aliases, topics, summary, H2/H3 headings and body; HTML comments outside fenced code
  are blanked while fenced code examples remain searchable. Matching is normalised lexical matching (NFKC/casefold;
  English term/substring, Chinese substring), with no tokenizer, stemming, synonym engine,
  embedding, vector store or RAG. Aliases and topics are the synonym mechanism. Ordering is
  deterministic and exposes `why` field labels, not a numeric score.
- **Candidates and locations, not answers.** A result reports `id`, `title`, `state`, relative
  `path` and up to three `matches`; each match reports `section` (deepest H2/H3 heading), 1-based
  file `line`, `field` (`id`/`title`/`alias`/`topic`/`summary`/`heading`/`body`), a bounded
  `snippet`, and `why`. The tool never returns a full body and never synthesises an answer.
- **Defaults and exits.** `--state` defaults to `live` (`verified` + `drafted`); `verified`,
  `drafted`, `retired` and `all` filter the existing editorial states. Within equal relevance,
  verified ranks before drafted on ties; state is always reported. This state comes from the
  journal fold; search does not compute the chapter material digest, so a verified hit may be
  `changed since verified` and must be checked against the catalog/`library check` before it is
  presented as current verification. Terms are AND by default;
  `--any` switches to OR. `--limit` defaults to 5 and must be positive; `--topic` narrows by exact
  topic. No matches is a successful exit 0 (`count: 0` in JSON); usage errors exit 2; library
  read/parse errors exit 1 and point at `library check`. `--json` is the stable machine contract.
- **Read-only means no writes and no state.** A query writes no entry, journal row, `updated_at`,
  catalog page, query log, saved search, answer or feedback; it takes no lock and does not
  regenerate views. `library check` is unchanged and search has no stateful check. Search is not a
  lifecycle event and adds no state to the `knowledge-entry` protocol.
- **No STM.** Search has no persistent object, no state, no event and no transition; it is not a
  protocol and does not use the `state-transition-matrix` skill. The existing `knowledge-entry`
  protocol and its three states and four events are unchanged; `verified`/`drafted`/`retired` are
  editorial states that search filters and reports, not search states.
- **A fifth template-owned method skill, `search-workflow`.** It owns the method that turns
  candidates into an answer from the local library: classify the question, build short terms,
  prefer verified material, treat drafts as an explicit gap, read the full matched sections, cite
  `KNW… §`, state editorial labels and conflicts, report gaps, and leave the library unchanged.
  It is not the external-research method (`research-workflow`) and not the authoring or editorial
  method (`text-workflow`); it owns no area, command, state or protocol. With it,
  `.agents/skills/` holds five skills: `text-workflow`, `figure-workflow`, `search-workflow`,
  `state-transition-matrix` and `subagent-workflow`. ADR 0013's "four skills" is the v0.3 count
  and stays historical.

**Scope boundaries.** This release does not add connections, prerequisite or next links, routes,
personal study/practice/progress, attachments, coverage, source health or export. Search does not
read docs, catalog text, figure packages, tmp or the network; it searches entry text and folds the
journal for editorial state only. A search hit is not coverage, and `verified` is not truth. The command contract is
[tools/library/README.md](../../tools/library/README.md); the method is the
[search-workflow skill](../../.agents/skills/search-workflow/SKILL.md).

## Rationale

The library already owns entry parsing, the journal fold and the catalog; retrieval is another
read-only projection of the same records. Putting it inside `library` keeps one entry contract and
one state truth, and avoids a seventh tool whose only job would be to re-read files the library
already understands. Like the catalog, search is a function on the library, not a new database.

On-demand lexical scanning is the smallest mechanism that meets the current need. It has no
freshness gap, no second copy to rebuild, no ranking history and no dependency: the result for a
given set of entries and terms is deterministic and inspectable. An index, heading-aware ranking
or embedding service would add operational state and a stale-data failure mode before a real
corpus and real questions show that the lexical scan is insufficient. Should that evidence arrive,
it is a later decision with its own ADR, not a hidden assumption of this release.

Search does not need a state machine. Nothing is created, migrated, archived or recorded; there
is no search object, event stream, guard or replayable history. Drawing a matrix would invent
states such as "found" or "answered" that have no persistence and no record. The command contract,
the `search-workflow` method and tests are the right forms. The existing `knowledge-entry`
protocol already covers editorial state and is deliberately left alone.

Keeping the answer out of the tool is the same separation the quality model makes between a
mechanical floor and a judgement. A snippet can point to the right chapter and still be taken out
of context; the skill has to read the full section, weigh the state, cite the section and say what
was not covered. Saving queries, answers or feedback would repeat the stateful-object mistake
rejected for owner acceptance and revision packets: it would create a second record with no owner
or need. If a real need for saved searches or a feedback queue appears, that is a new stateful
feature and needs its own area, protocol and lifecycle design.

Verified-first and a live default serve different questions. An authoritative answer starts from
`--state verified`; a gap check looks at `--state drafted`; the default `live` view puts verified
first on ties but never hides drafts, because a draft may be the only coverage. Search reports the
state and never upgrades it. Lexical search is still discovery, not proof: the `verified` label
belongs to a chapter material digest and the quality gate, not to a query result.

Rejected alternatives: a standalone search tool or area (duplicate schema and state handling, no
new state to own); a persistent index, embedding store or RAG service (second store, freshness and
ranking state before evidence of need); saved queries, query log or answer store (new stateful
object, no owner or need); adding search to `text-workflow` (confuses reading with authoring);
folding external research into it (breaks the local-evidence boundary); giving search its own STM
or protocol (invents state that does not exist); using `library list` as retrieval (it lists
entries, it does not search sections).

## Consequences

- `.agents/skills/` has five skills: `text-workflow`, `figure-workflow`, `search-workflow`,
  `state-transition-matrix` and `subagent-workflow`. `search-workflow` is template-owned and has
  one self-contained `SKILL.md`; it owns no area, command or state.
- README, AGENTS, the docs router, architecture, roles, concepts, tool-design and the quality
  model describe search as a read-only library capability, not a tool, area, protocol or state.
  ADR 0013's four-skill statement is historical and is not rewritten.
- [tools/library/README.md](../../tools/library/README.md) is the command contract: fields,
  ranking, state filters, JSON shape, limits, exit codes and read-only guarantees. Implementation
  helpers live under `tools/library/`; no new tool or area directory appears and the tool table and
  canonical order are unchanged.
- `library search` adds no check domain and no catalog page. `library check`, `figures check` and
  aggregate `check` continue to mean what they meant in v0.3.
- Existing entries, journal rows, figure packages, catalog freshness, verification state and
  `config.toml` need no migration. The template update from v0.3 takes the new command and skill;
  nothing is re-verified and no state is rewritten.
- Answers from the library now have a method that favours verified material, reads full sections
  and cites `KNW… §`, so a search hit cannot silently become an unsupported claim. Lack of
  coverage is reported as a gap rather than hidden.
- A future request for an index, semantic search, saved queries, query history, feedback queues
  or search-aware routing is a new decision with its own state and ownership; none is promised by
  this record. Connections, routes and personal study remain later work.

## Revisit when

- a real corpus or retrieval evaluation shows lexical on-demand search misses relevant sections,
  ranks them poorly or is too slow, and an index, cache or heading-aware ranking is justified;
- saved searches, query history, answer storage, feedback or another stateful search feature is
  genuinely needed (design its area, protocol and lifecycle first);
- aliases and topics stop being an adequate synonym mechanism, or multilingual matching needs a
  tokenizer or a different normalisation;
- search must span catalog views, figure packages, docs or external sources rather than entries;
- routes, connections or study need search to participate in a stateful workflow;
- the entry schema, H2/H3 convention, state set or `research-workflow`/`text-workflow` boundaries
  change enough that the search contract or `search-workflow` no longer fits.
