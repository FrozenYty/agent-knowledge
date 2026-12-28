# library — knowledge entries, chapter readiness, lifecycle and generated catalog

`library` owns `vault/library/`: authored knowledge entries, their append-only editorial journal, and
the catalog generated from both. It is one area with three classes, one tool, and one generated
catalog. The methods for researching a chapter, writing/reviewing it, making its figures and
searching the library live in [`research-workflow`](../../.agents/skills/research-workflow/SKILL.md),
[`text-workflow`](../../.agents/skills/text-workflow/SKILL.md),
[`figure-workflow`](../../.agents/skills/figure-workflow/SKILL.md) and
[`search-workflow`](../../.agents/skills/search-workflow/SKILL.md); this page is the machine
contract and command reference. `library search` is a read-only query over entries; it adds no
area, state, protocol, index or catalog view.

## Shape

```text
tools/library/
├── tool.toml            protocol posture, commands and summaries
├── protocol.toml        knowledge-entry manifest: states, events, STM reference
├── stm.md               full state-transition matrix
├── chapter.toml         machine-checkable chapter readiness contract
├── library.py           commands and orchestration
├── library_chapter.py   chapter.toml parser and readiness checks
├── library_lifecycle.py journal, replay and body digest
├── library_protocol.py  protocol.toml/stm.md structural check
├── library_search.py     read-only candidate search, ranking and snippets
├── library_views.py     catalog rendering
└── README.md

vault/library/
├── entries/
│   └── KNW….md          knowledge entries; flat, one ID per file
├── catalog/             generated; never hand-edit
│   ├── index.md         generated home: state counts, verified/draft/topic tables
│   ├── contents.md      every entry grouped Verified / Drafted / Retired (narrative list)
│   ├── topics/<topic>.md verified entries only (narrative list)
│   └── terms.md         alias → verified entry links table
└── journal/
    └── events.tsv       append-only editorial events; state is its fold
```

`entries/` and `journal/` may be absent in a pristine clone; absence means no entries / no events.
Do not add `.gitkeep`; `library new` creates `entries/` and the first lifecycle event creates the
journal file. `vault/figures/` is a separate asset area owned by the required `figures` tool, not a
fourth library class; `library` reads the package of a chapter when it computes the material
digest.

## Record contract

Every knowledge entry is `vault/library/entries/<KNW…>.md` and has exactly the six fields below. Extra
fields are rejected. There is no `status`, `kind`, `shape`, `level`, `sources`, `reviewed` or
`accepted` field: state lives only in the journal.

| Field | Required | Type | Meaning |
|---|---|---|---|
| `id` | yes | string | `KNW` + UTC stamp + Crockford suffix; equals the filename stem |
| `title` | yes | string | the chapter title; must equal the body H1 |
| `summary` | yes | string | one or two sentences: the gist a catalog reader scans |
| `topics` | yes | list of strings | at least one lowercase-hyphenated topic key |
| `aliases` | no | list of strings | alternative names, translations or phrasings; not empty strings |
| `updated_at` | yes | RFC 3339 timestamp | when the content last changed; written with host offset |

Frontmatter is the small YAML subset parsed by `lib.parse_markdown`: scalar strings, quoted
strings and inline JSON-style string lists. The body begins with an H1 equal to `title` and uses
standard Markdown/GFM in the reader's language (Chinese, with English technical terms as needed).
Do not rely on Obsidian-only wikilinks, embeds, callouts, highlights or block IDs.

`updated_at` is content freshness and is set only by `library new` and `library touch`. Lifecycle
commands change state and journal event time, not `updated_at`. Source citations are inline links
in the body in §9 and at the claims; there is no bibliography field or registry.

## Chapter form and readiness

The prose template is `.agents/skills/text-workflow/references/chapter.md`; the quality bar and
review method are `quality.md` and `review.md` beside it, with figure design and visual review in
`.agents/skills/figure-workflow/`. A knowledge entry is one complete
teaching chapter, not a summary or a question/answer card. The opener has three bold labels
(`为什么学`, `学习目标`, `读前自测`); the body has `§0–§9` all required and `§10` optional:

```text
0. 读前说明   1. 问题与直观   2. 核心内容   3. 示例与解析   4. 常见误区
5. 本章小结   6. 练习        7. 参考答案   8. 术语与符号   9. 来源与依据   10. 附件 (optional)
```

`tools/library/chapter.toml` is the machine-readable skeleton. It declares the opener labels, the
0–9 required headings and optional §10, marker regexes, and forbidden placeholders. Readiness
checks, per record and per section:

- opener labels appear exactly once before the first H2;
- required H2 headings are exact and in order; §10 is allowed only as the optional final section;
  unexpected, duplicate or empty sections are findings;
- at least one checkpoint and one exercise exist; checkpoint answers (`**C#.**`) in §7 close the
  checkpoints (`**检查点 C#**`) in §1–§6; exercise answers (`**#.**`) in §7 close the numbered
  exercises in §6; no repeated numbers and no orphan answers;
- forbidden placeholder tokens (`TODO`, `TBD`) are absent;
- local links (inline links, CommonMark reference definitions and raw HTML anchors) and local image
  targets resolve inside the vault; every chapter image is a generated figure under the entry's
  own `../../figures/<ID>/` package (external/arbitrary local images are findings); a local link
  that escapes the vault is a finding; an image has non-empty alt text and an italic caption on
  the next non-empty line after it;
- the chapter contains at least one generated figure (`[figures] minimum = 1`); tables do not
  replace the figure floor.

It deliberately does **not** check H3 count or naming, figure aesthetic quality, word count,
writing quality, correctness of answers, source quality, or whether closure really holds. Those
belong to `quality.md` and independent review. `chapter.md` and `chapter.toml` are the prose and machine
halves of the same form; a pytest fixture parses `chapter.md`'s H2/opener shape and compares it with
`chapter.toml`. `library check` does not read `.agents/`: the parity test owns that agreement.

### Readiness reporting

- `drafted`: chapter-contract gaps are **notes** in the `library check` command. They do not fail
  the aggregate `python tools/tools.py check`, because a draft is allowed to be incomplete.
- `verified`: the same gaps are **problems**, failing both `library check` and aggregate `check`.
- `retired`: only record/journal/digest/view integrity is checked; the body form is not required.
- `library verify` runs the readiness check strictly and asks the owning `figures` tool for its
  static record check before writing any event. It refuses with state unchanged if either the
  chapter readiness or the target figure package check fails.
- `library check` (the library command) prints problems, then `note:` lines, then the summary.
  The summary includes the note count whenever notes exist, on success and failure alike.
  Aggregate `python tools/tools.py check` consumes only the library check's problems; it never
  hides a structural failure in a verified entry.

## Lifecycle: knowledge-entry

The single protocol is `knowledge-entry`: three states, four events.

| State \ event | `verify` | `revise` | `retire` | `restore` |
|---|---|---|---|---|
| `drafted` (initial) | readiness + note + digest → `verified` | refused | reason + digest → `retired` | refused |
| `verified` | re-verify current digest → `verified` | reason → `drafted` | reason + digest → `retired` | refused |
| `retired` | refused | refused | no-op (no event appended) | → `drafted` |

- No journal event means `drafted`; `library new` initializes a draft without a journal row.
- `verified` means the chapter material at the recorded digest passed the quality gate, not that it is true and
  not that the owner accepted it. There is no `submitted`, `accepted`, `reviewed` or stale state, no
  review queue and no owner accept command.
- `verify` on a verified entry is a guarded self-transition for re-verification after edits; the
  event records a fresh digest and note.
- `revise` and `restore` return to `drafted`; old events remain in history. `restore` does not
  restore verification.
- `retire` is available from `drafted` and `verified`, records the current chapter material digest and keeps the
  entry for history. `retired` is not terminal: `restore` exists. There is no delete or purge
  command; use `retire` instead of deleting a record. A record with journal history must not be
  physically removed: `JRN-1` reports orphan events.
- `library touch` is content freshness only; it leaves state unchanged. If verified chapter material
  (body or figure package) changes, the entry remains `verified` until re-verified, but is marked
  `changed since verified` (after the catalog is regenerated) and `library check` reports a note.
  Run `library verify` again or `library revise` first. Direct edits are allowed; run
  `library index` to refresh the catalog, especially after `figures build` changes figures.

### Journal contract

Path: `vault/library/journal/events.tsv`; append-only, tool-owned, never hand-edited. The first line is
exactly:

```text
id	event	at	digest	by	note
```

One tab-separated event per line; `by` and `note` are one line without tabs. `note` is non-empty;
`by` is non-empty (default `agent`, or `--by TEXT` on lifecycle commands). `at` is RFC 3339 with
host offset and must not move backwards for the same ID; the writer clamps a clock step backwards
to the previous timestamp for that ID. Event order is file order. A missing file or header-only
file means no events.

- `event` ∈ `verify`, `revise`, `retire`, `restore`.
- `digest`: `sha256:<64 lowercase hex>` for `verify` and `retire`; `-` for `revise` and `restore`.
- **Chapter material digest**: for an entry without a figure package it is the v0.2 canonical body
  digest: parsed body after frontmatter, CRLF/CR normalized to LF, trailing whitespace removed,
  H1 and all body text preserved, UTF-8, SHA-256. If `vault/figures/<ID>/` exists and has files, the
  digest is SHA-256 over `knowledge-chapter-material-v1\0`, that body digest, then every file in
  the package sorted by relative path (relative path + NUL + bytes + NUL). PNG/SVG/generator/
  `.drawio` are all bound. `library touch` changes only `updated_at`, so body-only digests stay
  stable; a no-op touch never creates drift. Frontmatter and `touch` do not invalidate
  verification; body or figure package changes do. Figure changes need `library index` before
  `library check` can report the drift note and fresh catalog. `.gitattributes` marks
  `vault/figures/** -text` so checkout preserves those exact bytes; do not remove that rule.
- `verify` note fields: the tool requires `scope`, `verification`, `cold`, `findings` and
  `not_checked` to be present; `evidence` is optional but expected when the review relied on
  external computation, sources or rendered figures. The tool does not judge the honesty of values.
  `library check` also validates that each journal `verify` row still carries those fields, that a
  `retire` row carries a valid reason code, and that a `revise` row carries a reason. Format and
  scope policy: `.agents/skills/text-workflow/references/review.md`; visual figure review is in
  `.agents/skills/figure-workflow/references/review.md`.
- Journal check replays every event through the matrix, not just the last row; invalid transitions,
  orphan event IDs, backward times, malformed rows, bad digests, a `retire` row while already
  retired, and retired material that no longer matches its recorded digest are problems. A verified
  chapter whose body or figure package no longer matches is the separate `changed since verified`
  note once the catalog is
  fresh. A repeated `retire` command is a no-op and appends no row; such a row in the journal is
  not valid history.

### Commands

```text
python tools/tools.py library new --title "..." --summary "..." --topic TOPIC [--topic ...] [--alias ALIAS ...]
python tools/tools.py library touch <ID>
python tools/tools.py library verify <ID> --note "..." [--by TEXT]
python tools/tools.py library revise <ID> --reason "..." [--by TEXT]
python tools/tools.py library retire <ID> --reason CODE [--note TEXT] [--by TEXT]
python tools/tools.py library restore <ID> [--note TEXT] [--by TEXT]
python tools/tools.py library index
python tools/tools.py library list [--state drafted|verified|retired]
python tools/tools.py library search <terms...> [--state live|verified|drafted|retired|all] [--topic TOPIC] [--limit N] [--any] [--json]
python tools/tools.py library check
```

- `new` allocates a `KNW` ID by scanning `vault/library/entries/`, writes the six-field scaffold and H1,
  regenerates the catalog and prints the ID. The body is empty of chapter structure until the author
  copies `text-workflow`'s `chapter.md` and builds at least one figure with `figure-workflow`/
  `figures`; it is `drafted` and has no journal row.
- `touch` sets `updated_at` to now, leaves the body and state intact, and regenerates views.
- `verify` checks readiness and the note's required field names, appends `verify` with the current
  chapter material digest, and regenerates views. It returns 1 and prints readiness findings then
  `library verify: N readiness problem(s); state unchanged` if the chapter cannot be verified; the
  state does not change. A failed figure check prints its findings then
  `library verify: N figure problem(s); state unchanged`, also exit 1.
- `revise` is allowed only from `verified`; `restore` only from `retired`; `verify` is refused on
  `retired`; a second `retire` on a retired entry prints a no-op message and appends no row.
- `retire` accepts reason codes `superseded`, `duplicate`, `obsolete`, `withdrawn`, `scope-change`.
- `index` rebuilds the catalog from entries and journal state, removes obsolete generated pages and
  unexpected catalog files, and reports the entry count.
- `list` prints `ID  state  title` in title order; it is a read convenience, not a second index.
  When the library has data problems, it prints only findings then
  `` library list: N problem(s); run `python tools/tools.py library check` `` to stdout and exits
  1, with no rows and no `library: empty`; otherwise it prints the rows (or `library: empty`) and
  exits 0.
- `search` is read-only. It finds candidate entries and sections by title, alias, topic, summary,
  heading and body terms; it returns locations and snippets, never a full answer or full body.
  It is not a lifecycle event and does not write state or the catalog. Its contract is below.
- `check` is read-only. `library check` prints findings, then `note:` lines, then one summary
  line: `library check: N problem(s), M note(s)` whenever notes exist (on success and failure) or
  `library check: N problem(s)` when none do. It exits 0 when there are only notes and 1 when
  there are problems. Aggregate `check` sees only problems.
- Action and verdict lines follow the
  [tool output contract](../../docs/reference/output-contract.md):
  `<scope>: <event> [(<qualifier>)] [; <next step>]`, lowercase, ASCII `->`, no trailing period.
  Examples:
  `library: touched <ID>`, `library: verified <ID>`,
  `library: revised <ID> -> drafted`, `library: retired <ID> (obsolete)`,
  `library: restored <ID> -> drafted`, `library: catalog written; 1 entry`, `library: empty`;
  `new` prints only the bare ID. `list` rows and human search hits keep their own structured
  formats; generated catalog Markdown follows the
  [view format](../../docs/reference/view-format.md); check findings keep
  `<path>: <CODE> <message>[: <detail>]`.
- Exit codes: 0 success (including `library search` with no matches); 1 readiness/check failure or
  a findings verdict from the read-only queries `library list` and `library search`; 2 usage, I/O,
  unknown ID or invalid library data that prevents a mutating command from running; 3 policy
  refusal (transition not allowed from the current state).
- Mutations take the host lock at `tmp/cache/library/library.lock`. `new`, `touch`, `verify`,
  `revise`, `retire`, `restore` and `index` all regenerate catalog views. No command deletes or
  renames an entry; no status/metadata field is written into a record. `search` takes no lock and
  writes nothing.

## Search: `library search`

`library search` is the read-only retrieval command. `search-workflow` is the method that turns
its candidates into a cited answer; the command itself never synthesises an answer.

```text
library search <terms...> [--state live|verified|drafted|retired|all] [--topic TOPIC] [--limit N] [--any] [--json]
```

- **Terms.** One or more terms, split on whitespace; all terms must match an entry by default
  (AND); `--any` accepts any term (OR). Terms are NFKC/casefold normalised. English is matched by
  term/substring and Chinese by substring/short phrases; no tokenizer, stemming, synonym engine or
  embeddings are used. Aliases and topics are the synonym mechanism.
- **State.** `--state` defaults to `live` (verified + drafted). `verified`, `drafted` and `retired`
  select one state; `all` includes retired. Within equal relevance, verified ranks before drafted;
  state is always reported. `--state verified` is the starting filter for authoritative answers;
  drafts are checked separately as an explicitly unverified gap. Retired entries are historical,
  not current. This is the journal's editorial state only: search does not compute the chapter
  material digest, so a `verified` hit may be `changed since verified`; check the catalog or
  `library check` notes before presenting it as freshly verified.
- **Fields and ranking.** Exact KNW ID, title, aliases, topics, summary, H2/H3 headings and body
  are searched. For the same term, ID outranks title/alias/topic, which outrank summary/heading/body;
  scores add across terms and exact matches get a bonus. Ordering is deterministic; there is no
  public numeric score. Ties use state then KNW ID.
- **Locations.** Each result reports `id`, `title`, `state`, relative `path` and up to three
  `matches` (when a heading/body match exists, one metadata match plus section evidence are
  returned so the answer can go to the right place); a match reports `section` (deepest H2/H3
  heading, or empty for metadata), `line` (1-based file line), `field`
  (`id`/`title`/`alias`/`topic`/`summary`/`heading`/`body`), a bounded `snippet`, and `why` (all
  field labels matched anywhere in the entry for this query, repeated on each match). For
  metadata matches `line` is 1 and `section` is empty. HTML comments outside fenced code are
  blanked; fenced code examples remain searchable, while headings inside fenced code do not create
  sections. The full body is never returned: read the section at the reported path/line.
- **Limit and empty results.** `--limit` is the maximum number of entries, default 5, and must be
  positive. No matches is a successful exit 0 with `library search: no matches` (human) or
  `count: 0` (JSON); it means the library did not match, not that the search failed. Invalid
  options or an empty query exit 2. When the library data has problems, search prints the findings
  then `` library search: N problem(s); run `python tools/tools.py library check` `` to stdout and
  exits 1, with no search output (human or `--json`); use `library check` for the full report.
- **JSON.** `--json` returns `terms`, `state`, `count` (returned entries) and `results`; each
  result has `id`, `title`, `state`, `path`, `matches[]`; each match has `section`, `line`,
  `field`, `snippet`, `why`. The shape is stable and documented here; there is no query id,
  score, full text, answer or query log.
- **Read-only.** The command searches entry text and folds the journal for state; it reads no
  figure packages, catalog pages, docs or network. It has no persistent index, cache, server,
  query history or answer store. It does not append journal rows, change `updated_at`, take the
  lock or regenerate catalog views. `library check` stays unchanged; search has no stateful check
  and no STM/protocol. It reviews existing entries; it is not a new library class.
- **When not to use.** External current facts belong to [`research-workflow`](../../.agents/skills/research-workflow/SKILL.md);
  chapter authoring and review belong to `text-workflow`/`figure-workflow`. Search is discovery, not proof:
  `search-workflow` reads the full section, prefers verified material and states gaps.

## Catalog views

Every generated page begins with the line:

```text
Generated by `knowledge library index` at <host-offset timestamp>; do not edit.
```

Freshness compares pages while ignoring that generated line. There is one catalog owner, with four
page kinds:

- `index.md` — the generated home. `## State` keeps its `verified` / `drafted` / `retired` count
  bullets. `## Verified` is the table `| ID | Title | Verified |` for the eight most recent
  verified entries (by verify time): ID in backticks, linked title, full verified timestamp.
  `## Drafts` is `| ID | Title | Updated |` for the eight newest drafts. `## Topics` is
  `| Topic | Verified entries |`: topic link and count. A section with no rows keeps `- none yet`
  and writes no table. It links to `contents.md` and `terms.md`.
- `contents.md` — every entry grouped `Verified` / `Drafted` / `Retired`, each line
  `` `ID` — linked title — summary · updated_at ``; verified drift is marked
  `changed since verified`. This stays a **narrative list, not a table**.
- `topics/<topic>.md` — **verified entries only**, title order, same narrative list form; there
  is no page for a topic that only drafts use.
- `terms.md` — aliases of **verified entries only**, alias order; `## Aliases` is the table
  `| Alias | Verified entries |`: bold alias, verified entry links joined by ` · `; `- none yet`
  when there are no aliases.

The `index.md` and `terms.md` tables use the shared table helpers: `lib.table_cell` for plain
cells (one line, whitespace collapsed, raw backslashes then pipes escaped, no truncation),
`lib.table_markup` for the preformatted `Title`/`Topic` links and the bold alias and joined entry
links in `terms.md` (their inline escapes are kept; only whitespace and pipes are table-escaped),
and `lib.table_row` for the row; see [view-format](../../docs/reference/view-format.md) and
[ADR 0023](../../docs/decisions/0023-generated-record-views-are-tables.md). `contents.md` and the
topic pages are the explicit exception: their long summary is the catalog gist, so they keep the
linked title + summary + date list form. `library list` and `library search` command output keeps
its own layout and is unchanged.

Entry links from `catalog/` are `../entries/<ID>.md`; from `catalog/topics/` they are
`../../entries/<ID>.md`. `library index` removes obsolete generated pages and unexpected catalog
files; `library check` reports missing (`VIEW-1`), stale (`VIEW-2`), orphan (`VIEW-3`) and
non-Markdown (`VIEW-4`) catalog files. Do not store anything else under `vault/library/catalog/`.

## Check rules

| Rule | Checks |
|---|---|
| `LIB-1` | `vault/library/` allows `entries/`, `catalog/`, `journal/` only; entries are flat `<ID>.md`; no stray root files |
| `LIB-2` | duplicate record IDs (filenames normally make this impossible) |
| `LIB-3` | six fields, types, topics/aliases, timestamp, H1/title, ID shape |
| `JRN-1` | journal header, six TSV fields, event values, digest form, IDs exist, timestamps, note fields, no orphan events |
| `JRN-2` | full event replay through the matrix; no invalid transition |
| `JRN-3` | verified material digest matches; drift is a note after catalog refresh; retired material/digest and reason integrity |
| `PROTO-1` | `protocol.toml` schema/states/events/initial/terminal/stm agree with the library |
| `STM-1` | `stm.md` has States/Events/Matrix/Guards/Invariants and matching table shape |
| `CH-1` | `chapter.toml` is readable and valid |
| `CH-2` | chapter readiness for verified entries, including `[figures] minimum = 1` (draft gaps are notes) |
| `VIEW-1`…`VIEW-4` | missing, stale, orphan, non-Markdown catalog content |

`python tools/tools.py check` also runs the repository-wide architecture, docs, link, cache and
`.agents/skills` package checks. `library check` is read-only; it never regenerates views. A stale
view means run `library index`, not edit the view.

## Lifecycle

`library` declares no `startup_order` or `finish_order` and owns no phase step. `library list` is
a read convenience; `library search` is read-only but task-triggered (a method for answering
questions, not an unconditional phase step); `new`, `touch`, `verify`, `revise`, `retire`,
`restore` and `index` are task-triggered or administrative mutations. `library check` runs
inside aggregate `check` at Startup 30 and Finish 10; it is not a separate phase step. See the
[Start and finish lifecycle](../../docs/reference/lifecycle.md).

## What is not here

- No review/acceptance state, no status index, no review queue and no owner accept step.
- No per-revision packets, revision tokens or evidence store; the journal and git history are the
  record. `vault/library/journal/evidence/` is left for a later ADR if ever needed.
- No separate catalog tool, second index or generic state engine; the library implements its fixed
  lifecycle and checks its protocol manifest and matrix.
- No bibliography/source registry; citations are inline Markdown links.
- No chapter template or rubric in `tools/` or `docs/`; the template and quality/review method live
  in the `text-workflow` skill references; figure design and visual review live in `figure-workflow`.
- Figures are a separate `figures` tool/area; `library` only hashes the entry's figure package and
  checks chapter-level figure links/alt/caption/minimum count.
- No search index, embedding store, RAG service, query history, saved search or answer store.
  `library search` scans entries on demand and is read-only; it is not a new area or lifecycle.
- No connections, routes, prerequisite graph or personal study state in this release; search
  covers entries only. Those remain separate later decisions.
- No deletion or purge command; retire entries and restore them when needed.
