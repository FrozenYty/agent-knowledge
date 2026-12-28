# Roadmap

This is a template in use, not a finished product. The roadmap names what exists, what is next,
and what remains intentionally open.

## Current — v0.14.0

v0.14.0 is the documentation self-sufficiency release. It makes this template's current docs,
output examples and release record describe agent-knowledge only; sibling repositories own their
own versions, releases and contracts. It changes no knowledge entry, journal row, figure
package, catalog view, record field, config value, schema or protocol:

- `README.md` keeps its family links as pointers; current docs no longer describe another
  template's lifecycle, commands, views, versions or release notes.
- `AGENTS.md` states that each repository owns its own documentation and release record, and the
  current-version examples move to `knowledge v0.14.0`.
- [lifecycle](reference/lifecycle.md), [view-format](reference/view-format.md),
  [output-contract](reference/output-contract.md), architecture, roles, concepts, ids,
  tool-design, owner READMEs and the update/apply docs describe only this template and its views;
  the library's families are A/B/C/E/F, and another template's views are no longer listed here.
- no protocol, tool, test, catalog, cache, config or data change: no config, record, vault or
  schema migration is needed. A v0.13 checkout merges the template-owned files, runs the gates
  and copies `VERSION` (`v0.14.0`) last; the existing `v0.13.0` tag is immutable. `update plan`,
  multi-channel fallback and auto-apply remain deferred.

## Previous release — v0.13.0

This is the historical v0.13.0 record. v0.14.0 makes the documentation self-contained (see
Current); the family links and generated-view format described here remain. v0.13.0 was the
family-positioning documentation release. It aligned the README family paragraph with the
family's user-global instruction baseline positioning. It changes no knowledge entry, journal row,
figure package, catalog view, record field, config value, schema or protocol:

- `README.md`: the family paragraph presents `agent-baseline` as the user-global instruction
  baseline in the family; the remaining family disciplines sentence is unchanged.
- the current-version examples in `AGENTS.md`, `README.md`, `tools/README.md`,
  `tools/update/README.md`, `docs/reference/architecture.md`, `docs/reference/concepts.md` and
  `docs/reference/output-contract.md` moved to `knowledge v0.13.0`. `VERSION` became `v0.13.0`,
  and [apply a template update](how-to/apply-template-update.md) added the v0.12 to v0.13
  migration.
- no protocol, tool, test, catalog, cache, config or data change: no config, record, vault or
  schema migration was needed. A v0.12 checkout merges the template-owned files, runs the gates
  and copies `VERSION` (`v0.13.0`) last; the existing `v0.12.0` tag is immutable. `update plan`,
  multi-channel fallback and auto-apply remain deferred.

## Previous release — v0.12.0

This is the historical v0.12.0 record. v0.13.0 aligned the README family positioning; v0.14.0
made the documentation self-contained (see Current); the generated-view format described here
remains. v0.12.0 was the generated-view format release. It made the catalog `index.md` and
`terms.md` consistent Markdown tables and kept the narrative catalog lists as an explicit
exception. It changed no knowledge entry, journal row, figure package, record field, config value
or protocol:

- [reference/view-format.md](reference/view-format.md) is the normative presentation contract,
  with [ADR 0023](decisions/0023-generated-record-views-are-tables.md); it adds a format note to
  [ADR 0003](decisions/0003-library-owns-its-generated-catalog.md) without changing catalog
  ownership, freshness or link rules. It names five families: A record inventory/index tables,
  B narrative catalog lists (`contents.md` and `topics/<topic>.md` only), C stable append-only
  ledgers, E instruction/command views and F machine views;
- `vault/library/catalog/index.md`: `## State` count bullets are unchanged; `## Verified` is
  `| ID | Title | Verified |` for up to eight recent verified entries (ID in backticks, linked
  title, full verified timestamp); `## Drafts` is `| ID | Title | Updated |`; `## Topics` is
  `| Topic | Verified entries |` (topic link, count). A section with no rows keeps `- none yet`;
  no header-only table is written;
- `vault/library/catalog/terms.md`: `## Aliases` is `| Alias | Verified entries |` (bold alias,
  verified entry links joined by ` · `); with no aliases the body is `- none yet`;
- `contents.md` and `topics/<topic>.md` stay unchanged narrative lists (linked title + summary
  + date) as a deliberate Family B exception; `journal/events.tsv`, `library list`,
  `library search`, `figures list`, help and `spec` JSON keep their layouts. `tmp/index.md` now
  formats its ID in backticks, uses the shared helper and writes `- none yet` when empty;
- shared table helpers — `lib.table_cell` for plain text (whitespace collapsed,
  raw backslashes then pipes escaped so a raw `\|` stays one GFM cell, no truncation),
  `lib.table_markup` for preformatted link/bold cells (catalog title/topic links and the
  `terms.md` alias/link cells), and `lib.table_row` for rows — are used by the renderers; the
  knowledge `tmp` local `_table_cell` is removed. IDs are code, titles stay links, timestamps
  stay full RFC 3339, `## State` counts remain bullets, and no new field or column is added.
  The change is render-only: no entry, journal,
  figure, config or schema migration is needed, and `library index` / `tmp index` regenerate the
  views. The reference suite, owner READMEs, architecture/concepts/roles, the apply-update guide
  and this roadmap are updated; the `v0.11.0` tag is immutable. `update plan`, multi-channel
  fallback and auto-apply remain deferred.

## Previous release — v0.11.0

This is the historical v0.11.0 record. v0.12.0 made catalog `index.md`/`terms.md` tables and
gave `tmp/index.md` code IDs and `- none yet` (see Previous release — v0.12.0); v0.13.0 aligned
the README family positioning; v0.14.0 made the documentation self-contained (see Current). The
two-phase lifecycle, startup view and finish view described here remain. v0.11.0 was the
two-phase lifecycle release. It added the
symmetric Start/Finish boot contract, explicit `finish_order` metadata, the generated
read-only `finish` view and owner README `## Finish` sections; it changed no knowledge entry,
journal row, figure package, catalog view, record field, config value or protocol:

- `startup_order` and `finish_order` are optional positive integers on static `[[commands]]` in
  `tool.toml`, in independent per-phase namespaces unique across tool manifests and kernel
  steps; a command may carry both (only `check` does). Every phase command has no required params
  and no required session; all finish commands are strictly read-only (`mutates = false`), and
  optional-tool startup would also be read-only. The shared kernel rejects dynamic and
  protocol-manifest declarations and invalid/colliding values before dispatch;
  `STARTUP-1`/`STARTUP-2` keep their checks, and new `FINISH-1`/`FINISH-2` validate finish
  declarations, read-only safety and owner `## Finish` sections;
- the kernel exposes the read-only root view `python tools/tools.py finish` alongside `startup`
  and `spec`. Both phase views take no arguments, run no command or handler, print ascending
  steps with order, command, summary and owner pointer, and keep root `--help` tools-only.
  Knowledge startup is unchanged at 30 `check`, 40 `spec`, 50 `update notice`; knowledge
  finish is 10 `check`. `check` is the dual-phase gate at startup 30 and finish 10. `spec`
  remains the capability inventory with no `startup`/`finish` array or order fields. No kernel
  finish step exists;
- `AGENTS.md` Start keeps its fixed three steps and startup role. Finish now begins with the
  generated finish view (`python tools/tools.py finish`), reads each step's owner README
  `## Finish`, carries out steps in ascending order and reports failed finish steps; the old
  hardcoded `Always run check` block is replaced by the order-10 view step. The pytest
  conditions, skill `Done when`, `git status` and three-part report rules remain. `ROUTE-5`
  checks the finish step; `ROUTE-4` is unchanged and this template has no handbook route;
- the [start and finish lifecycle](reference/lifecycle.md) is the normative guide to phase
  semantics, admission tests, current tables and exclusions: finish is strictly read-only;
  `library list` is a read convenience and `library search` is a task-triggered read-only
  method, not phase steps; `library`/`figures`/`tmp`/`host` commands are otherwise task/admin/
  diagnostic, and the template has no optional tools, state or handbook. There is no footer,
  config phase switch, `spec` phase array or phase STM; the `knowledge-entry` protocol is
  unchanged ([ADR 0022](decisions/0022-two-phase-lifecycle.md), amending
  [ADR 0021](decisions/0021-explicit-startup-order.md));
- no entry, journal, figure package, catalog view, config value, cache or schema migration is
  required from v0.10.0. A v0.10 checkout merges the template-owned files, follows the
  two-phase boot, runs the gates and copies `VERSION` (`v0.11.0`) last; the existing `v0.10.0`
  tag is immutable. The reference suite gains coverage for the finish view, finish
  declarations and owner sections and the AGENTS Finish route; all tests remain offline.
  `update plan`, multi-channel fallback and auto-apply remain deferred.

## Previous release — v0.10.0

This is the historical v0.10.0 record. v0.11.0 added the symmetric finish view, finish metadata
and the AGENTS Finish step; v0.12.0 added the generated-view tables (see Previous release —
v0.12.0); v0.13.0 aligned the README family positioning; v0.14.0 made the documentation
self-contained (see Current). The startup view and boot contract described here remain. v0.10.0
is the explicit startup-order release. It adds the generated `startup` view and boot
contract, `startup_order` command metadata, the AGENTS fixed three-step Start and owner document
`## Start` sections; it changes no knowledge entry, journal row, figure package, catalog view,
record field, config value or protocol:

- `startup_order = <positive integer>` is optional on static `[[commands]]` in `tool.toml`;
  presence is the startup obligation, with no separate startup flag. Values are globally unique
  across tool manifests and kernel-owned steps; gaps of 10 are recommended and not enforced. The
  shared kernel validates disabled optional tool manifests too, though this template ships none.
  A startup command takes no required params, must not require a session and cannot be a dynamic
  or protocol-manifest command. Kernel discovery validates declarations before dispatch and
  exits 2 on an invalid or colliding value for ordinary dispatched commands (`--version` and
  `version` run before discovery); `STARTUP-1` checks the static rules, including protocol-manifest
  rejection and kernel-step collisions, and `STARTUP-2` requires `## Start` in tool owner READMEs
  and kernel-step owner documents (currently `tools/README.md`). Kernel discovery also rejects
  duplicate static command paths within one tool;
- the kernel exposes the read-only root view `python tools/tools.py startup`: no arguments, no
  tool command or handler (discovery still loads tool modules), steps ascending by numeric order
  with order, copyable command, step summary and owner pointer (`tools/README.md#start` for
  `spec`). Current knowledge order: 30 `check`, 40 kernel `spec`, 50
  `update notice`; `check` is a normal check-manifest root command, while `spec` is a
  kernel-owned `KERNEL_STARTUP_STEPS` entry at 40. `spec` remains the capability inventory and
  changes no shape: no `spec.startup`, no `startup_order` field, root `--help` still lists tools
   only. The startup view was then the sole ordered startup contract
  ([ADR 0021](decisions/0021-explicit-startup-order.md));
- `AGENTS.md` Start is now a fixed three-step boot: read this page and router; run
  `python tools/tools.py startup`, read each tool step's owner README `## Start` and the kernel
  `spec` step in `tools/README.md`, then carry out the steps in the ascending order shown
  (reporting a failed step); use skills when a task matches. `check` and `update` READMEs and
  `tools/README.md` own their `## Start`; the update-notice response rules (ask before inspecting
  or applying, report a failed check, never auto-run `update status`) moved from AGENTS to
  `tools/update/README.md`. Conditional procedures live in Work or owner READMEs.
  `ROUTE-4` checks the numbered AGENTS Start step contains `python tools/tools.py startup` and
  "ascending order"; this template has no handbook route;
- TOML field order is explicitly not normative: the role-order normalization and field-order
  check proposal is withdrawn. Only semantic arrays/tables/config order matters, and
  `[tools.update]` keeps its locked field order
  ([ADR 0020](decisions/0020-bound-update-retries-with-an-invocation-deadline.md)); no manifest
  is reordered;
- no entry, journal row, figure package, catalog view, config value, cache or schema migration is
  needed. A v0.9 checkout merges the template-owned files, follows the new startup view and
  owner READMEs, runs the gates and updates `VERSION` last; no `config.toml` edit is required;
- the reference suite grows from the v0.9.0 baseline of 181 to 193 passing tests (23.23 s warm
  `-n 8`; coverage 26.90 s at 84.16%), all offline against local bare repositories.
  `update plan`, multi-channel fallback and auto-apply remain deferred.

## Previous release — v0.9.0

This is the historical v0.9.0 record. v0.10.0 added explicit startup order, the generated
`startup` view and owner README `## Start` sections; v0.11.0 added the symmetric finish view and
AGENTS Finish step (see Previous release — v0.11.0). The update contract described here is unchanged. The deferral
note at the end of this section is v0.9.0 history.

v0.9.0 is the update retry and invocation-deadline release. It changes update network timing and
configuration, not knowledge entries, vault layout, record fields, protocols or catalog bytes:

- `[tools.update]` gains two fields after `git_timeout_seconds`, in this order: `max_retries`
  (integer 0..10, default 1) and `total_timeout_seconds` (positive integer, default 360). The
  existing `notice_timeout_seconds` (10) and `git_timeout_seconds` (120) stay per-attempt
  timeouts. Old configs without the new keys use the code defaults; `check` validates all fields
  offline; `notice_retry_minutes` stays removed and ignored. See
  [ADR 0020](decisions/0020-bound-update-retries-with-an-invocation-deadline.md), which amends
  [ADR 0018](decisions/0018-add-a-cached-update-notice.md) and
  [ADR 0019](decisions/0019-adopt-a-tool-output-contract.md); the output contract is unchanged;
- each network operation gets up to `1 + max_retries` attempts (a cap: slow failures or earlier
  operations can consume the deadline first). Any failed network attempt — nonzero exit or
  timeout — is eligible, and a fixed 1 s silent pause precedes each retry. One
  `total_timeout_seconds` wall-clock ceiling is shared by all network work in a `notice`,
  `status` or `download` invocation: each attempt gets `min(per-attempt timeout, remaining
  budget)`, and download's `ls-remote`, both clones and all their retries share the one deadline.
  A clone retry removes a failed/partial destination; a successful first clone is kept;
  commit/VERSION validation runs once after a successful clone and is not retried. Retries are
  silent: no fallback channel, backoff/jitter or warning line is added;
- when attempts or the deadline run out, the existing failure contract applies: a deadline stop
  is `network operation timed out after <N>s` (notice category `network timeout`), stderr and
  exit 2; notice writes no cache on failure, status/download keep their raw error detail and
  exit 2, and an existing download target stays untouched. The schema-2 notice cache, output
  lines and Start instruction are unchanged. Setting `max_retries = 0` disables retries for the
  old single-attempt behavior, still bounded by `total_timeout_seconds`;
- no entry, journal row, figure package, catalog view or record migration is needed. An existing
  v0.8 checkout merges the template-owned files, adds `max_retries = 1` and
  `total_timeout_seconds = 360` to `[tools.update]` in that order, and updates `VERSION` last;
  the schema-2 notice cache and download snapshots need no cleanup or migration;
- the reference suite grows from the v0.8.0 baseline of 176 to 181 passing tests (16.48 s warm
  `-n 8`; coverage 20.74 s at 84.01%), all offline against local bare repositories.
  `update plan`, multi-channel fallback and auto-apply remain deferred.

## Previous release — v0.8.0

This is the historical v0.8.0 record. v0.9.0 added bounded update retries and one shared
invocation deadline (see Previous release — v0.9.0); the output contract and notice cache described here are
unchanged. The deferral note at the end of this section is v0.8.0 history.

v0.8.0 is the tool output contract and update-notice reliability release. It changes CLI output
and update discovery, not knowledge entries, vault layout, record fields, protocols or catalog
bytes:

- the [tool output contract](../docs/reference/output-contract.md)
  ([ADR 0019](decisions/0019-adopt-a-tool-output-contract.md)) is the interface for every CLI
  line in this template: stdout is the answer and
  stderr is why there is no answer; exit 0 is a result, 1 a negative verdict, 2 unable to
  produce a result and 3 a refusal; event lines use `<scope>: <event> [(<qualifier>)] [;
  <next step>]`; check findings, label blocks, lists, views, JSON and bare-ID `new` output keep
  their structured formats. There is no legacy exception list: every tool and check is migrated
  in this release. `library list`/`search` invalid data becomes findings plus a summary on
  stdout with exit 1 (no partial rows); a search miss is `library search: no matches` on stdout
  with exit 0; `figures build` per-package failures go to stderr with the summary on stdout and
  exit 1; library transitions use ASCII `->`; `library check` keeps its note count; event
  scopes, check summaries, the root prefix once and `update download` output are normalized;
- version surfaces use the release-tag spelling with `v`: `knowledge v0.8.0`, `spec.version`
  `"v0.8.0"`; `VERSION`, annotated tags and `update status` keep the same prefix.
  `lib.root_version(path)` is the single reader;
- `update notice` is now reliable and honest: it caches only successful observations in a
  schema-2 `tmp/cache/update/notice.toml` (no `result` field or error record), keeps a known
  update visible from cache regardless of `notice_ttl_hours` until the local version changes,
  and a failed check writes nothing, leaves any existing cache untouched and retries on the next
  invocation. `notice_retry_minutes` is removed (old configs with it still work; the field is
  ignored); notice settings are `notice`, `notice_ttl_hours` (24), `notice_timeout_seconds` (10)
  and `git_timeout_seconds` (120). A failed check prints one `update: check failed
  (<category>); will retry on next invocation; run ... update status for details` line on
  stderr and exits 2; `notice = false` stays silent exit 0; a known update stays on stdout exit
  0. `AGENTS.md` Start tells the agent to report a failed check, not claim the checkout is up to
  date, and not auto-run `update status`; ADR 0018 is amended by 0019;
- the suite grows from 160 to 176 passing tests (12.30 s warm `-n 8`; coverage
  15.49 s at 83.82%), all offline against local bare repositories. No entry,
  journal, figure package, catalog or record migration is needed; an existing v0.7 checkout
  removes `notice_retry_minutes` from `config.toml`, lets the disposable schema-1 notice cache
  refresh, merges the template-owned output/docs changes and updates `VERSION` last.
  `update plan`, multi-channel/retry and auto-apply remain deferred.

## Previous release — v0.7.0

v0.7.0 was the update-notice and explicit-timing release. The notice cache, silent-failure and
`notice_retry_minutes` clauses below were superseded in v0.8.0 (see Previous release — v0.8.0);
its record of the release stands. It changed update discovery and configuration, not knowledge
entries, vault layout, library commands, record fields or protocols:

- `update notice` is a passive, best-effort Start reminder. It prints one line only when a newer
  release is known (`update: local version v0.6.0 -> v0.7.0; run ...`), stays silent on errors,
  never downloads or merges, and leaves offline `check` untouched. Its disposable cache
  `tmp/cache/update/notice.toml` mirrors `update.toml`'s vocabulary
  (`schema`/`source`/`created_at`/`result`/`from_version`/`to_version`/`releases`);
  ([ADR 0018](decisions/0018-add-a-cached-update-notice.md));
- `[tools.update]` gains explicit `notice`, `notice_ttl_hours` (24), `notice_retry_minutes` (60),
  `notice_timeout_seconds` (10) and `git_timeout_seconds` (120). `check` validates them offline;
  notice invalid config fails safe, while invalid git timeout makes status/download error;
- the suite grew from 148 to 160 passing tests (11.85–14.12 s warm `-n 8`; coverage 15.07–15.91 s
  at 83.02%), all offline against local bare repositories. No vault content or record migration
  was needed; an existing v0.6 checkout merged the five update settings into `config.toml` and
  updated `VERSION` last. `update plan` remained deferred.

## Previous release — v0.6.0

v0.6.0 is the root-injection and fast-test release. It changes the runtime seam and test harness,
not the knowledge-entry protocol, vault layout, record fields, journal events, digest rules or
reader-facing commands:

- `tools/kernel.py` defines the root-bound `Kernel(root)` and per-invocation `Context`;
  `tools/tools.py` is a thin process entry; `tools/lib.py` keeps pure helpers and relative vault
  names; `host_core` has no process singleton. Every tool/check derives workspace/vault data
  from `ctx.root`, host services from `ctx.host` and configuration from `ctx.config` at call time
  ([ADR 0017](decisions/0017-inject-the-knowledge-root-and-run-tests-in-process.md));
- the behavior suite runs the kernel in-process by default against a normalized per-worker
  `ReferenceWorkspace` reset before and after each test, keeps a small real-process contract
  suite plus root-isolation and static runtime guards, and uses `pytest-xdist` + `pytest-cov`.
  On the implementation host the baseline 139 tests took 192.85 s; the implemented 148 tests
  took 21.90–31.53 s with `-n 8`, at 82.97% coverage (floor 75%) ([tests/README.md](../tests/README.md));
- `figure_drawio` resolves its config from the figure source's root (or an explicit root); the
  scaffold comment passes `root=ROOT`. No vault content, entry, journal, figure package,
  catalog or config migration is needed for an existing v0.5 checkout: take the template-owned
  files and update `VERSION` last.

## Previous release — v0.5.0

v0.5.0 is the vault-first layout and research-method release. The changes are structural and
method-level, not a change to the knowledge-entry protocol:

- the **vault-first layout**: the reader-facing content moves under `vault/` —
  `vault/library/` (entries, catalog, journal) and `vault/figures/` — and Obsidian opens that
  directory directly. The repository root remains the agent workbench; there is no projection,
  export copy, plugin, MCP server or sync service ([ADR 0015](decisions/0015-the-vault-is-a-dedicated-content-directory.md));
- the **sixth template-owned method skill, `research-workflow`**, with `references/evidence.md`:
  frame the brief from the reader, objectives and scope; open authoritative sources; map claims
  and objectives to locators, support and limits; expose conflicts and gaps; hand off to
  `text-workflow` before drafting. It owns no area, record or state, and its scratch evidence is
  not verification proof ([ADR 0016](decisions/0016-research-is-a-first-class-method-skill.md));
- `text-workflow` wires research before drafting and after source findings; `figure-workflow`,
  the current docs, the tool READMEs, tests and the scaffold's repository-root path setup follow
  the vault layout. Chapter local links must stay inside `vault/`;
- no command, entry field, journal event, chapter material digest, catalog rule, figure rule or check
  domain is added; moved entries and packages keep their bytes, and the one-time path migration is
  in [apply a template update](how-to/apply-template-update.md). A figure generator that locates
  the repository root from its file adds one parent level.

## Previous release — v0.4.1

Paths and skill counts in the release notes below are stated as of their release, before the v0.5
vault move moved content under `vault/`.

v0.4.1 is a contract-documentation patch. `AGENTS.md` is now a short session contract; README,
the docs router, architecture and roles are maps that link to
owner contracts; the new [skills reference](reference/skills.md) states the skill package
contract; and `tools/README.md` documents the entry, boundary, output and adding-a-tool rules.
No command, record field, lifecycle event, figure rule or check changes, and no data or config
migration is needed.

The release before it, v0.4.0, is the search release:

- the read-only `library search` command: `library search <terms...> [--state
  live|verified|drafted|retired|all] [--topic TOPIC] [--limit N] [--any] [--json]`. It scans
  `library/entries/` on demand — exact `KNW` ID, title, aliases, topics, summary, H2/H3 headings
  and body, with HTML comments blanked and code examples still searchable — and returns candidate
  entries with section, 1-based file line, field, bounded snippet and `why`, never a full body or
  an answer. Defaults: `live` state (verified + drafted, verified first on ties), all terms AND
  (`--any` for OR), limit 5; no matches exits 0, usage errors exit 2, library read/parse errors
  exit 1. It writes nothing — no journal row, `updated_at`, lock, catalog page, query log or
  answer store — and adds no tool, area, config key, prefix, catalog view or state; matching is
  lexical and deterministic, with no index, embedding or RAG
  ([ADR 0014](decisions/0014-search-is-a-read-only-library-command.md));
- the fifth template-owned method skill, `search-workflow`: classify the question, build short
  terms, search verified first, treat drafts as an explicit gap, read full sections, cite
  `KNW… §`, state editorial labels, conflicts and gaps, and stay read-only. It is not external
  research (`research-workflow`) or chapter authoring (`text-workflow`), and it uses no STM:
  search has no persistent state and the existing `knowledge-entry` lifecycle is unchanged.
  `.agents/skills/` now holds five skills: `text-workflow`, `figure-workflow`, `search-workflow`,
  `state-transition-matrix` and `subagent-workflow`;
- README, AGENTS, the docs router, architecture, roles, concepts, tool-design, quality-model,
  this roadmap and the entry how-to describe search as a read-only library capability, not a new
  tool, area, protocol or state;
- search adds no check rules: `library check`, `figures check` and aggregate `check` are
  unchanged, and no entry, journal, figure package or config migration is needed from v0.3.

## After v0.5 — connections and routes

Connections — prerequisites, next links and routes between chapters, with the catalog and check
rules they need — remain the next stage. They are not designed yet and are not part of the current release.
Search answers what the library holds about a concept; it is not a prerequisite graph, a route or
a study/practice feature. The chapter form, quality bar and figure method will be exercised by
pilot chapters of different kinds (proof, system, method); any structural change updates
`chapter.md` and `chapter.toml` together in one release.

## Later, only when a real need arrives

- personal study plans, practice and progress tracking, if the owner asks for them; they are not
  designed and are not part of the current release;
- richer search — semantic ranking, an index or saved queries — only if a real corpus and a
  retrieval evaluation show that lexical on-demand search is insufficient; a query log, saved
  search or feedback queue would be a new stateful feature with its own design and ADR;
- non-generated attachments and screenshots under an area and contract of their own, if chapters
  need source scans, datasets or evidence that cannot be regenerated as a figure;
- a per-entry evidence directory under `vault/library/journal/evidence/` or revision identifiers, if
  notes stop being enough (a new ADR and schema first);
- curated exemplars as a generated `vault/library/catalog/exemplars.md` with an explicit selection
  mechanism, if the skill needs examples beyond the chapter form (not in v0.5; no `sample.md` or
  `exemplars.md` resource);
- a third figure engine or figure class, or finer per-figure provenance, if the two-engine contract
  stops fitting real chapters;
- successor relations on retire (the library records a reason code only);
- template sync automation beyond `update`'s report-and-download snapshot contract;
- a second chapter form or subject-specific review briefs, if one form proves insufficient.

## Deliberately not planned

- a generic state engine, task/handoff/succession protocols or a session registry — `library`
  owns one fixed protocol;
- owner acceptance, a `submitted` state or a review queue; `verified` is a recorded quality gate,
  not approval;
- a figure editorial lifecycle, figure approval queue or figure catalog — a figure is chapter
  material bound to the chapter's verification;
- a search index, embedding store, RAG service, query log, saved search, answer store or search
  state — `library search` is a read-only lexical scan of existing entries, and the
  `knowledge-entry` lifecycle is unchanged;
- scores, levels, finding quotas or a scoring rubric;
- revision packets, a mutable ledger or revision tokens;
- a delete or purge command — withdraw with `retire`, keep history, return with `restore`;
- a second knowledge store, a separate catalog tool, a bibliography database or a manual corpus
  index;
- optional tools for their own sake;
- a chapter template or rubric duplicated in docs;
- Obsidian-only syntax in stored entries;
- a projection/export vault, an Obsidian plugin, MCP server or sync service required for reading.

## History

v0.3.0 was the figures release:

- the required `figures` tool owns `figures/`: one flat package per live entry
  (`figures/<KNW…>/`) with one `figures.py` generator, PNG/SVG pairs and optional `.drawio`
  sources; commands `new`, `build`, `list` and `check`; `figures check` is static and part of the
  aggregate gate, while `figures build` needs local matplotlib/numpy and, only for `.drawio`, the
  draw.io CLI ([ADR 0011](decisions/0011-figures-are-generated-dual-engine-chapter-assets.md));
- a dual engine with one shared semantic style: matplotlib for data plots, formula-driven geometry
  and simple annotated schematics; draw.io + ELK for layered structural diagrams; draw.io with
  `layout=None` or formula-driven matplotlib for geometry-critical figures. Shared helpers live in
  `tools/figures/figure_style.py` and `figure_drawio.py`; the draw.io CLI is found through
  `[tools.figures].drawio`, then `DRAWIO_EXE`, then `PATH`, with no machine path in template code;
- a chapter figure floor: `tools/library/chapter.toml` declares `[figures] minimum = 1`; drafts
  report a missing figure as a note, verified entries as a problem, and `library verify` refuses
  below the floor; the chapter embeds its own package PNG with alt text and an italic caption, and
  every package PNG must be referenced ([ADR 0012](decisions/0012-verified-chapters-bind-their-figure-package.md));
- verification binds the figure package: `library verify` and `library retire` record a chapter
  material digest over the canonical body plus every file in `figures/<ID>/` (generator, outputs
  and sources); figure changes make a verified chapter `changed since verified` until it is
  re-verified, and retired material mismatch is a `JRN-3` problem; a chapter with no package keeps
  the body-only digest, but the v0.3 floor requires a figure before a new verify;
- the chapter method splits into two skills: `text-workflow` (renamed from v0.2
  `knowledge-lifecycle`; chapter text, form, quality bar, review briefs and editorial lifecycle)
  and `figure-workflow` (figure design, style, engines and visual review). They share one
  verification gate and one `library verify --note`; there is no umbrella skill or figure approval
  state ([ADR 0013](decisions/0013-text-and-figure-workflows-are-separate-skills.md));
- docs, ADRs 0011–0013, README, AGENTS, the docs router, roles, concepts and the quality model are
  updated, including a figure how-to and the v0.2 to v0.3 migration path.

v0.2.1 added the adapted generic basic skill `subagent-workflow` for lead/worker delegation,
disjoint scopes, exact acceptance and integration; it is template-owned and creates no tool,
area, task or state record.

v0.2.0 built the chapter-quality release:

- the library area split into `library/entries/`, `library/catalog/` and `library/journal/`, one
  owner, keeping the name `library` ([ADR 0008](decisions/0008-library-holds-entries-catalog-and-journal.md));
- the `knowledge-entry` lifecycle: `drafted`, `verified`, `retired`; events `verify`, `revise`,
  `retire` and `restore`; an append-only journal and canonical body digest; `verify` as a
  self-transition; drift as `changed since verified`; no owner acceptance or review queue
  ([ADR 0009](decisions/0009-knowledge-entries-have-a-verified-lifecycle.md));
- chapters: the textbook spine, the chapter form, the quality bar and the verifier plus
  cold-reader reviews; `chapter.toml` as the machine skeleton; pass/fail with no score
  ([ADR 0010](decisions/0010-chapters-follow-a-textbook-form-and-a-quality-gate.md));
- template-owned skills: `knowledge-lifecycle` with `chapter.md`, `quality.md` and `review.md`,
  the generic `state-transition-matrix` skill, and the generic `subagent-workflow` skill;
- state-aware catalog views: state-grouped contents and index; topic pages and terms only for
  verified entries; generated freshness unchanged;
- the `library` tool's `protocol.toml`, `stm.md` and `chapter.toml` contracts; kernel support
  for one protocol file; protocol, matrix and chapter-readiness checks; problems and notes
  separated;
- docs, ADRs, README and AGENTS updated for the v0.2 vocabulary and migration path.

v0.1.0 established the kernel, `host`, `check`, `tmp`, `update`, the time-ordered `KNW` IDs,
frontmatter, generated catalog and tests.
