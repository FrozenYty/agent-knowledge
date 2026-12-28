# Generated view formats

This page is the normative presentation contract for generated Markdown views in this template.
It decides which views are Markdown tables, the columns and cell rules those tables use, and what
an empty view looks like. Owner READMEs own which command writes a view, its records, ordering,
section order and counts; the [library README](../../tools/library/README.md),
[tmp README](../../tools/tmp/README.md) and each tool's README own the content. The decision is
[ADR 0023](../decisions/0023-generated-record-views-are-tables.md).

These rules are presentation only. A view is still a projection: no entry field, journal row,
figure rule, config value, command name, ordering rule, section order or count changes with a
view format, and a format change needs no data migration. A generated view is read, not edited;
run the owning command (`library index`, `tmp index`).

## View families

Every generated view belongs to exactly one family. The family decides whether the view is a
table; the view-specific table below decides its exact columns and empty state.

| Family | Shape | Rule |
|---|---|---|
| A — record inventory / index | Markdown table | One table per existing section, one row per item. Exact columns are listed below. No header-only table. Used for every record inventory and index view. |
| B — narrative catalog list | Markdown list | Linked title, summary and date keep their list form. The summary is the catalog gist; a table would truncate it or turn a paragraph into a cell. `contents.md` and `topics/<topic>.md` are the only views in this family. |
| C — stable append-only ledger | existing table or TSV | Exact existing lowercase headers and schema stay unchanged. Rows are appended by the owning command, never re-rendered through the inventory table grammar. |
| E — instruction / command view | blocks or aligned text | `startup`, `finish`, command output (`library list`, `library search`, `figures list`, `tmp list`), help and `--help` keep their own block or aligned layout. Not generated files. |
| F — machine view | JSON or cache | `spec` JSON, `library search --json` and tool caches are machine surfaces, not Markdown tables. |

### View inventory

| View | Family |
|---|---|
| `vault/library/catalog/index.md`, `vault/library/catalog/terms.md` | A — record inventory |
| `vault/library/catalog/contents.md`, `vault/library/catalog/topics/<topic>.md` | B — narrative catalog list |
| `tmp/index.md` | A — record inventory |
| `vault/library/journal/events.tsv` | C — stable ledger |
| `startup`, `finish`, `library list`, `library search`, `figures list`, `tmp list`, help | E — instruction / command view |
| `spec` JSON, `library search --json`, caches under `tmp/cache/` | F — machine view |

`library list` prints a command layout, not a generated view; `tmp list` is a command layout
too. No command adds a second table format for a view it prints.

## Table grammar

A Family A table is a Markdown table with:

- a header row, a separator row of `---` cells matching the column count, then one row per
  item, in the view's existing order;
- one table per existing section, under the existing section heading. Section order, item order
  and count lines stay exactly as they were; a table never adds a new section, sort or total;
- the exact columns listed in [Exact tables](#exact-tables) for that view. No new record field is
  added by a view: records keep their fields. `## State` count bullets in the catalog remain
  bullets, never tables;
- cells rendered by the shared helpers in `tools/lib.py`. `lib.table_row(*cells)` renders one
  row. `lib.table_cell(value)` is the plain-text cell rule: it collapses every whitespace run
  (including newlines and tabs) to one space, trims the ends, escapes a raw `\` as `\\` and then
  a `|` as `\|`, and never truncates. A raw `\|` in input therefore becomes `\\\|` (three
  backslashes before the pipe), so the backslash stays literal text and GFM still sees one cell.
  Cells that carry preformatted inline Markdown — the catalog `Title` link, `Topic` link, bold
  `Alias` and joined entry links in `terms.md` — are wrapped in `lib.table_markup(value)`;
  `table_cell` keeps their inline Markdown and its link/bold escapes and applies only whitespace
  collapse and `|` → `\|` to them before `table_row` joins the row. Every cell is therefore one
  line, and one entry is one row. Text is not shortened: open the entry or page when the cell is
  not enough.

Cell conventions inside the tables:

- **IDs and kinds** are inline code. This covers knowledge entry IDs and `tmp` IDs.
- **Human titles** stay plain text or the link the view already used. Catalog `Title` and
  `Topic` links, the bold `Alias` and the joined entry links in `terms.md` are preformatted
  Markdown cells: the view escapes its link labels first, wraps the cell in
  `lib.table_markup(...)`, and `table_cell` then applies only whitespace and pipe escaping. That
  keeps link brackets and backslashes intact instead of double-escaping them as plain text.
  `tmp` titles and kinds are plain `table_cell` text.
- **Timestamps** are full RFC 3339 with seconds and the host offset, rendered by
  `lib.view_stamp` or `lib.view_id_stamp` as the view already did. No short date is introduced in
  a table.
- Counts are numbers; everything else stays plain text unless the list above says code or link.

## Exact tables

- **`vault/library/catalog/index.md`** — generated header, intro links and `## State` count
  bullets (`verified`, `drafted`, `retired`) unchanged. `## Verified` is `| ID | Title | Verified |`
  for up to eight recent verified entries: ID code, linked title (`table_markup` cell), full
  verified timestamp. `## Drafts` is `| ID | Title | Updated |` for up to eight newest drafts:
  ID code, linked title (`table_markup` cell), full updated timestamp. `## Topics` is
  `| Topic | Verified entries |`: topic link (`table_markup` cell), count. A section with no
  rows keeps `- none yet` and writes no table.
- **`vault/library/catalog/terms.md`** — `## Aliases` is `| Alias | Verified entries |`: alias
  bold and link-text escaped (`table_markup` cell), verified entry links joined by ` · `
  (`table_markup` cell). With no aliases the body is `- none yet`.
- **`vault/library/catalog/contents.md`** and **`vault/library/catalog/topics/<topic>.md`** —
  unchanged narrative lists (Family B): each entry is a linked title, its summary and its date
  (plus the existing `changed since verified` mark). These views are the deliberate exception to
  the table rule: the long summary is the catalog's gist for a reader scanning chapters, and a
  table would either truncate it or make prose a cell. They are not converted to tables. Every
  empty state group stays `- none yet` as before.
- **`tmp/index.md`** — `| ID | Kind | Created | Title |`; ID code, kind plain, `Created` full
  timestamp rendered from the ID, title escaped by the shared helper. Newest first is unchanged.
  With no indexed entries the body is `- none yet` instead of a header-only table.
- **`vault/library/journal/events.tsv`** — the append-only editorial journal (Family C,
  unchanged): exact existing TSV schema and writer, not a Markdown table and not migrated to the
  table grammar above.

### Empty states

| View | Empty section or view |
|---|---|
| `catalog/index.md` | `- none yet` under an empty `Verified` / `Drafts` / `Topics` |
| `catalog/terms.md` | `- none yet` under `## Aliases` |
| `tmp/index.md` | `- none yet` |

A Family A record-inventory table that is header-only or separator-only is never a valid view.
The Family C journal keeps its own append contract: `journal/events.tsv` is a TSV.

## Shared helper and changing a view

`lib.table_cell(value)`, `lib.table_markup(value)` and `lib.table_row(*cells)` in `tools/lib.py`
are the table implementation for this template's touched table renderers. `table_cell` owns the
plain-text rule (whitespace collapsed, raw backslashes then pipes escaped, no truncation);
`table_markup` marks preformatted inline Markdown so its link and bold escapes survive and only
whitespace collapse and pipe escaping are added; `table_row` renders the row. The catalog
`Title`, `Topic` and `terms.md` alias/link cells use `table_markup`; ids, counts, kinds,
timestamps and tmp cells are plain `table_cell` text. New or changed inventory tables use these
helpers instead of local escaping; that is what closes the previous per-view escaping gaps
(catalog titles and links, tmp IDs). The stable ledger writers keep their own append contracts
and are exempt.

A view change is render-only. When changing a view's columns, empty text, generated note or cell
handling, update in the same change:

1. the renderer that writes the view (and the shared helper only when the grammar itself
   changes);
2. this reference, the owner README and any protocol README that shows the view;
3. the exact-output tests and, where a view has a check, the generated-view comparison;
4. any migration note in [apply a template update](../how-to/apply-template-update.md).

Changing which fields an entry carries, which journal events exist or which figures bind to a
verify is a protocol/schema decision, not a view change; it needs its own ADR and migration. A
presentation change never edits entries, journal rows or figures and never requires a data
migration. New views pick a family here: a record inventory or index is a Family A table; only a
narrative catalog with long summaries may stay a list under Family B and must be named above;
command output and instruction views stay blocks; machine views stay JSON or caches.

## Revisit when

- a record view needs a new column, a computed column, truncation, or sorting by a displayed
  column rather than its existing view order;
- a Family B summary list becomes short, structured facts that a table reads better than prose,
  or the summary stops being the catalog gist;
- a Family C ledger needs a schema change (a new ADR and migration), or a new append-only ledger
  is proposed (it should name its exact headers here and in its owner README);
- Family E command output gains structured fields that would justify a table, or generated views
  become interactive rather than Markdown.
