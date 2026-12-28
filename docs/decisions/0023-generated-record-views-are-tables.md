# 0023 — Generated record views are tables

- **Status:** Accepted
- **Date:** 2026-12-28
- **Supersedes:** —
- **Superseded by:** —

> Adds the catalog presentation detail to
> [ADR 0003](0003-library-owns-its-generated-catalog.md): `index.md` and `terms.md` are tables
> while `contents.md` and `topics/<topic>.md` stay narrative lists. Catalog ownership, freshness,
> link and no-schema rules are unchanged. The sibling workspace template records the same
> decision as its ADR 0051; the shared grammar is
> [view-format.md](../reference/view-format.md), and the workspace handbook routes `Page` column
> noted there is defined in that template's copy.

## Context

Generated views had drifted into two presentations without a rule. In the knowledge template,
catalog `index.md` and `terms.md` were flat lists (`- \`KNW…\` — [Title](…) · timestamp` and
`- **alias** — [entry](…) · [entry](…)`), while `contents.md` and topic pages were also lists but
for a different reason: each line carries a long editorial summary. The workspace template's
`tmp/index.md`, handbook `index.md`/`routes.md` and knowledge catalog `index.md` were tables; its
state, identity and memory views were flat `- […] …` lines. Each renderer had invented its own
separator, escaping and empty-state behaviour.

Escaping was scattered per renderer. Knowledge `tmp/index.md` had its own `_table_cell` that
escaped pipes and collapsed whitespace but did not format the ID in backticks; catalog titles
used a link-text helper; the shared helper did not exist. A title or trigger with a pipe, a
newline or leading/trailing spaces could break a row or render differently between views, and a
raw backslash next to a pipe (`\|`) was ambiguous unless backslashes were escaped before pipes.
Empty states were also ad hoc: some renderers wrote a header and separator with no rows, while
the knowledge catalog wrote `- none yet`. The owner's stated preference is consistency, favoring
table views like `tmp/index.md` wherever the content is a record inventory.

Not everything is a record inventory. Knowledge `contents.md` and topic pages carry the long
summary that is the catalog gist for a reader scanning chapters; `terms.md` is a small alias
lookup; `journal/events.tsv` is an append-only TSV ledger; `library list`/`search` and help are
command output; the workspace has a session recall checklist, stable ledgers, and instruction
views. A blanket "everything is a table" rule would truncate summaries or break copyable
interfaces.

Alternatives considered and rejected:

- **Table everything**, including `contents.md`/topic summaries, `journal/events.tsv`, command
  output and the workspace recall checklist. The summary is prose and would be truncated or
  cramped, the journal is an append-only TSV, command output is copyable text and the checklist
  is ticked rows. Naming them as families records the exceptions instead of leaving accidental
  gaps.
- **Leave the line format** and only fix escaping locally. Cheapest in the short term, but it
  leaves the inconsistency the owner named, keeps separate escaping paths and leaves the
  workspace line views out of step with `tmp/index.md`.
- **Per-view bespoke tables** so each renderer defines its own columns, helper, escaping and
  empty text. That repeats the drift this decision removes and makes every future view a new
  local convention.
- **Change the data to fit the tables** — for example add a state column or shorten summaries
  or titles. That changes the entry contract and needs its own schema decision and migration; a
  view presents only the fields it already showed.

## Decision

1. **Record inventory and index views are Markdown tables; the other families keep their own
   shape.** [view-format.md](../reference/view-format.md) is the normative list. In short:
   - **A — record inventory / index:** knowledge catalog `index.md` and `terms.md`; workspace
     state `current.md`/`history.md`, identity `current.md`/`history.md`, memory
     `index.md`/`retired.md`, handbook `index.md`/`routes.md` and `tmp/index.md` are tables with
     the exact columns in the reference.
   - **B — narrative catalog list:** only knowledge `contents.md` and `topics/<topic>.md` stay
     lists (linked title, summary, date). The long summary is the catalog gist; a table would
     truncate it or make a paragraph a cell.
   - **C — stable append-only ledger:** knowledge `vault/library/journal/events.tsv` and the
     workspace memory `uses.md` and `.agents/sessions.md` keep their exact existing headers and
     schemas; they are not re-rendered through the inventory grammar.
   - **D — working checklist:** the workspace memory `recalls/<session>.md` keeps its
     `[ ]`/`[x]` task-list rows.
   - **E — instruction / command view:** `startup`, `finish`, `library list`, `library search`,
     `figures list`, `tmp list`, help and `--help` (and the workspace equivalents) keep blocks
     or aligned text.
   - **F — machine view:** `spec` JSON, `library search --json` and tool caches are not
     Markdown tables.

2. **One shared table grammar.** Every Family A table has a header row, a matching separator and
   one row per item, under the existing section heading and in the existing order. Cells come
   from the shared table helpers in `tools/lib.py` in both templates:
   - `lib.table_cell(value)` is the plain-text rule: whitespace runs (including newlines and
     tabs) collapse to one space, ends are trimmed, a raw `\` is escaped as `\\` and then a `|`
     as `\|`, and nothing is truncated. A raw `\|` in input becomes `\\\|` (three backslashes
     before the pipe), so the backslash stays literal text and GFM still sees one cell.
   - `lib.table_markup(value)` marks a preformatted inline Markdown cell (the catalog `Title`
     and `Topic` links, the bold `Alias`, and the joined entry links in `terms.md`). Markup
     cells keep their inline Markdown and its link/bold escapes; `table_cell` applies only
     whitespace collapse and `|` → `\|` to them before `table_row` joins the row.
   - `lib.table_row(*cells)` renders the row through `table_cell`.

   Every cell is one line and every entry is one row. All touched table renderers use these
   helpers; future ones do too.

3. **Exact columns, cell conventions, no new detail.** Knowledge `index.md` renders
   `| ID | Title | Verified |` (up to eight recent verified, linked title, full verified
   timestamp), `| ID | Title | Updated |` (up to eight newest drafts) and
   `| Topic | Verified entries |` (topic link, count); `terms.md` renders
   `| Alias | Verified entries |` (bold alias, verified entry links joined by ` · `). The
   workspace columns are listed in [view-format.md](../reference/view-format.md); its handbook
   `routes.md` gains the one new data column, a code-formatted
   `.agents/handbook/entries/<page_id>/page.md` `Page` path. No knowledge field is added: no new
   column beyond the existing ID, title, timestamp, topic, count, alias and link values. IDs,
   keys, entry names, lease IDs and session IDs are in backticks; titles stay plain or are the
   existing link; timestamps stay full RFC 3339; `## State` count bullets stay bullets. The
   catalog `Title`/`Topic` links and the `terms.md` bold alias and joined entry links are
   `table_markup` cells (the view escapes link labels first, then only whitespace and pipes are
   table-escaped); ids, counts, kinds, timestamps and workspace text cells are plain
   `table_cell` text.

4. **Knowledge `contents.md` and `topics/<topic>.md` stay narrative lists.** This is the
   explicit Family B exception: linked title, summary and date, plus the existing
   `changed since verified` mark. They are not converted to tables. `terms.md` is a table, not a
   narrative list.

5. **Empty inventory tables are prohibited.** Knowledge `index.md` sections (`Verified`,
   `Drafts`, `Topics`) and `terms.md` (`Aliases`) write `- none yet`; `tmp/index.md` writes
   `- none yet`; workspace state and identity omit a section with no rows, memory writes no table
   (generated header and legend only), and handbook and tmp write `- none yet`. A Family A
   record-inventory table that is header-only or separator-only is never a valid view. Stable
   ledgers keep their own append contract: workspace `memory uses.md` may keep a header with no
   rows, and `journal/events.tsv` remains TSV.

6. **Every other invariant is unchanged.** Section order, item ordering, count lines, the
   generated marker, link targets, freshness comparison and the entry/journal/figure schemas do
   not change. Knowledge entry links stay `../entries/<ID>.md` from `catalog/` and
   `../../entries/<ID>.md` from `catalog/topics/`; `library index` still removes obsolete pages
   and `library check` still reports `VIEW-1`…`VIEW-4`. The knowledge catalog generated note is
   unchanged (`Generated by …; do not edit.`); the workspace handbook generated note becomes
   `do not edit.` under its own ADR.

7. **Changing a view is render-only and updates the same artifacts.** Change the renderer and
   helper only when the grammar changes, then [view-format.md](../reference/view-format.md),
   the owner README, any affected protocol README, exact-output tests and migration notes in the
   same change. No entry field, journal row, figure rule or config key changes, so no data
   migration is needed; regenerating views (`library index`, `tmp index`) is the whole rework.

## Rationale

- An inventory is a set of records with the same short fields. Columns make ID, title and time
  comparable at a glance and match `tmp/index.md` and the workspace views the reader already
  knows. A line with separators asks the reader to parse `—` and `·` to recover the fields.
- One escaping and whitespace rule removes the per-view gaps: a pipe or a newline in a title or
  alias can no longer break a row or render differently in two views. A single helper is cheaper
  to test than several local variants, and it keeps "one line per record" true without
  truncating content.
- Not everything is a record inventory. The narrative catalog's summary is prose the reader
  scans; journal rows are an append-only TSV interface; command output must stay copyable and
  greppable. Naming families makes those exceptions explicit instead of accidental and keeps a
  future view from re-litigating the same choice. The workspace's existing ledgers, recall
  checklist and handbook `routes` command have the same reasoning.
- A header-only Family A table is a failed view, not an empty result. `- none yet` (or omitting
  a workspace section where the header and Counts already carry the state) is honest and
  consistent. Stable ledgers keep their own append contract and may keep a header without rows.
- The change is a renderer change, so it stays cheap: no entry rewrite, no new command and no
  journal event. Exact-output tests and the view-format reference lock the new shape.

## Consequences

- `tools/library/library_views.py` renders the `index.md`/`terms.md` tables and keeps
  `contents.md`/`topics` as lists; its title, topic and alias/link cells use
  `lib.table_markup`. `tools/tmp/tmp.py` renders code IDs, the shared escaping and `- none yet`,
  and its local `_table_cell` is removed. Both `tools/lib.py` files gain `table_cell`,
  `table_markup` and `table_row` (the workspace renderers listed in the sibling decision also
  switch).
- Exact-output tests and generated-view checks lock the table rows, empty states and escaping;
  new tests cover pipes, newlines, whitespace, raw backslashes and `\|` in cells and the catalog
  tables. This is a reportable view change in both templates, not a data migration.
- `docs/reference/view-format.md` is normative in both templates; the library and tmp READMEs,
  the apply-template-update migration and the roadmap describe the tables, the narrative-list
  exception and the workspace `Page` column. ADR 0003 keeps its history with a format-note
  banner; ADR 0009's catalog state rules are unchanged.
- Existing `vault/library/journal/events.tsv` and the workspace ledgers and recall checklists
  are untouched; `library list`/`search`, `figures list`, help and `spec` output keep their
  layouts. The knowledge catalog gains no new field or column.
- A reader who wants an entry's summary still opens `contents.md` or the entry; `index.md` stays
  the short home for recent verified, drafts and topics. No entry is verified, retired or
  rewritten by this change.

## Revisit when

- a record inventory view needs a new column, a computed column, truncation or sorting by a
  displayed column; that is a data/view decision, not a formatting tweak;
- a Family B summary list stops being prose (short, structured facts), or the catalog gains a
  second long-summary list that would be better served by a shared rule;
- a Family C ledger needs a schema change (a new ADR and migration), or a new append-only ledger
  is proposed;
- a Family D checklist or Family E command output gains structured fields that justify a table,
  or generated views become interactive rather than Markdown;
- a second table helper or a second escaping convention appears in either template.
