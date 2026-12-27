# Concepts

One page for the words this workspace uses. If a word is not here, its owner README is the
authority.

| Word | What it means |
|---|---|
| **Kernel** | `tools/kernel.py`'s `Kernel(root)`: the root-bound process object that loads config, makes the host, discovers and validates tools, and dispatches one invocation. `tools/tools.py` is only the process entry that resolves the checkout root. |
| **Context** | The per-invocation `Context` handed to every handler and `check`: it supplies `root`, `config`, `host`, the tool registry, `now_stamp()`, `now_utc()` and `new_id()`. Workspace/vault paths are derived from `ctx.root` at call time; no tool keeps root/host/config globals. |
| **tool output contract** | Every CLI line: stdout is the answer, stderr is why there is no answer; exit 0 is a result, 1 a negative verdict, 2 unable to produce a result and 3 a refusal. Event lines use `<scope>: <event> [(<qualifier>)] [; <next step>]`; check findings, label blocks, views and JSON keep their own structured formats; version surfaces print the `v`-prefixed tag. The rule is [ADR 0019](../decisions/0019-adopt-a-tool-output-contract.md) and the [tool output contract](output-contract.md). |
| **startup / startup_order** | Every session runs `python tools/tools.py startup`; this read-only root view prints the ordered startup checklist (order, command, step summary, owner pointer). `startup_order` is an optional positive integer on a static `tool.toml` command only; presence makes it a startup obligation, values are globally unique including kernel `spec` at 40, and gaps of 10 are recommended. Every startup step's owner document has a `## Start` section. `startup` is the sole ordered startup contract; `spec` remains the capability inventory and has no `startup` field or `startup_order`. See [architecture](architecture.md), [tools README](../../tools/README.md) and [ADR 0021](../decisions/0021-explicit-startup-order.md). |
| **AGENTS boot** | Fixed three-step Start: read the page and docs router; run `startup`, read each tool step's owner README `## Start` and the kernel `spec` step in `tools/README.md`, then carry out the steps in the ascending order shown; use skills when a task matches. Conditional procedures live in Work or the owner READMEs, not in Start. See [AGENTS](../../AGENTS.md) and [ADR 0021](../decisions/0021-explicit-startup-order.md). |
| **vault** | The reader-facing Obsidian vault at `vault/`: the real content directory holding `library/` and `figures/`. The tools write it directly and Obsidian opens it without an export, projection or rebuild step. The repository root is the agent workbench, not a vault; `vault/.obsidian/` and `vault/.trash/` are ignored local app state. |
| **library** | The `vault/library/` area and the tool that owns it: entries, catalog and journal. One owner, one knowledge area. |
| **search** | Read-only `library` capability: `python tools/tools.py library search <terms...>` scans `vault/library/entries/` on demand and returns candidate entries with section, file line, field, snippet and `why` — not a full body and not an answer. Lexical and deterministic; default `live` (verified + drafted, verified first on ties), terms AND unless `--any`, limit 5. State comes from the journal fold only; search does not compute the chapter material digest, so a verified hit may be `changed since verified`. No index, embedding, RAG, query log, answer store or state; not a tool, area or protocol. |
| **search hit** | One entry in a search result with up to three section-level matches. `section` is the deepest H2/H3 heading (empty for metadata), `line` is the 1-based file line, `field` is `id`/`title`/`alias`/`topic`/`summary`/`heading`/`body`, `snippet` is bounded, and `why` lists all field labels matched anywhere in the entry for the query. A hit is a discovery candidate, not coverage or proof. |
| **knowledge entry** | One stored knowledge artifact: `vault/library/entries/<KNW…>.md`, with exactly six frontmatter fields and a Markdown body. The stored form. |
| **chapter** | The reading form of a knowledge entry: one complete textbook chapter, read on its own. It is the same file, not a second artifact; its generated figures are chapter material beside it. |
| **title** | The concept or chapter title in `title`, repeated as the entry's H1. The name of the concept after research, not a question's wording. |
| **summary** | One or two sentences giving the gist a catalog reader scans. |
| **topic** | A lowercase-hyphenated key in `topics`; groups verified entries into catalog topic pages. |
| **alias** | Another name a reader may use — abbreviation, translation, colloquial phrasing; feeds the verified terms page. |
| **updated_at** | RFC 3339 instant when the entry's content last changed; set only by `library new` and `library touch`. Content freshness, not editorial state. It does not cover figure files. |
| **ID** | Immutable filename stem and link target: `KNW` + UTC stamp + Crockford suffix. It is also the name of the entry's figure package `vault/figures/<ID>/`. Not a timestamp to read by eye. |
| **drafted** | Initial editorial state. No journal event, or the state after `revise` or `restore`; content may be incomplete. |
| **verified** | Editorial state recorded when the chapter material at a digest passed the quality gate: the canonical body plus every file in the entry's `vault/figures/<ID>/` package, or the body alone when there is no package or the package is empty. A later body or figure change leaves it `changed since verified` until a new `verify`. Not a truth certificate and not owner acceptance. |
| **retired** | Withdrawn from reliance with a reason; kept for history and restorable to `drafted`. Not terminal. |
| **journal** | `vault/library/journal/events.tsv`: an append-only log of editorial events. Editorial state is its fold. Never hand-edited. |
| **event** | One journal row: `verify`, `revise`, `retire` or `restore`. |
| **knowledge-entry protocol** | The fixed protocol owned by `library`: three states and four events, declared in `tools/library/protocol.toml` and specified by `tools/library/stm.md`. There is no generic state engine. |
| **body digest** | SHA-256 over the canonical body (frontmatter removed, LF-normalized, trailing whitespace stripped). It is the body component of the chapter material digest; frontmatter edits and `touch` do not change it. |
| **chapter material digest** | The digest `verify` and `retire` record: for an entry with a non-empty figure package, SHA-256 over a versioned material prefix, the body digest, and every file in `vault/figures/<ID>/` sorted by relative path (path + NUL + bytes + NUL); for an entry with no package or an empty package, the body digest alone. It covers PNG, SVG, generator and `.drawio` source; frontmatter and `updated_at` stay outside. |
| **changed since verified** | A `verified` entry whose current chapter material digest no longer matches its recorded verify digest: a changed body or any changed figure file. After the catalog is regenerated the catalog marks the drift and `library check` reports it as a note until a new `verify`. A retired chapter whose material no longer matches its recorded digest is a problem (`JRN-3`). |
| **figure** | A generated image that carries one claim of a chapter: a PNG embedded in the chapter, an SVG export and a generator, optionally with a `.drawio` source. A figure is chapter material, not decoration, not a separate record with an editorial state, and not a screenshot or attachment. |
| **figure package** | The flat directory `vault/figures/<KNW…>/` for one live entry: one `figures.py` generator, PNG/SVG pairs for every lowercase-hyphenated stem, and optional matching `.drawio` sources. Instance-owned, rebuilt by `figures build`, checked statically by `figures check`, bound to the chapter's `verify`. |
| **figure floor** | The `[figures] minimum = 1` table in `tools/library/chapter.toml`: every chapter must contain at least one generated figure. A draft's missing figure is a note in `library check`; a verified entry's is a problem; `library verify` refuses below the floor. Tables do not replace it. |
| **catalog** | The generated view tree under `vault/library/catalog/`: `index.md`, `contents.md`, `topics/<topic>.md`, `terms.md`. A projection, never a source. There is no figure catalog. |
| **generated marker** | The `Generated by …; do not edit.` line at the top of a catalog page; excluded from freshness comparison. |
| **freshness check** | Re-render the catalog from entries and the journal fold and compare it with the files on disk; stale or orphan pages are problems. |
| **chapter form** | The required reading shape of a body: three opening bold labels and numbered H2 sections 0–9 required, 10 optional. The exact form is `.agents/skills/text-workflow/references/chapter.md`. |
| **chapter.toml** | The machine-readable skeleton in `tools/library/chapter.toml`, used by `library check` and `library verify`. It checks readiness, not content quality, and declares the figure floor. |
| **quality bar** | The closure test and pass/fail quality dimensions in `.agents/skills/text-workflow/references/quality.md`, with the figure quality review in `.agents/skills/figure-workflow/references/review.md`. Pass or fail with findings; no score, no levels. |
| **verifier** | A fresh-context reviewer who recomputes examples, answers, numeric checkpoints and figure data from the prompt and sources and checks source locators. |
| **cold reader** | A fresh-context reviewer who reads using only the entry knowledge declared at the opening, tries checkpoints and exercises before answers, and reports blockers, including unexplained figures. |
| **text-workflow skill** | Template-owned method asset `.agents/skills/text-workflow/` (renamed from v0.2 `knowledge-lifecycle`): chapter form, quality bar, review briefs and the editorial workflow for drafting, verifying, revising, retiring and restoring; also owns placement, caption and alt text as chapter text. |
| **figure-workflow skill** | Template-owned method asset `.agents/skills/figure-workflow/`: figure design, engine and layout choice, generation, shared visual style, the author's open-PNG check, and the figure review briefs and evidence for the verifier and cold reader. It owns no area, state or approval. |
| **research-workflow skill** | Template-owned method asset `.agents/skills/research-workflow/`: builds the evidence base for a new or substantively changed chapter — frame the brief from reader, objectives and scope; open authoritative sources; keep a source ledger and evidence map in scratch; expose conflicts, limits and gaps; hand off to `text-workflow`. It owns no area, record, command, verification or editorial state. |
| **search-workflow skill** | Template-owned method asset `.agents/skills/search-workflow/`: the method for answering from the local library — classify the question, build terms, search verified first, treat drafts as a gap, read full sections, cite `KNW… §`, state editorial labels, conflicts and gaps, and stay read-only. It is not external research (`research-workflow`) or authoring (`text-workflow`), owns no area or state and uses no STM. |
| **state-transition-matrix skill** | Template-owned basic skill `.agents/skills/state-transition-matrix/` for specifying and checking a complete event-by-state matrix; used for `tools/library/stm.md`. Not a state engine. |
| **subagent-workflow skill** | Template-owned basic skill `.agents/skills/subagent-workflow/` for lead/worker delegation: self-contained briefs, disjoint scopes, exact acceptance, evidence review and integration. It creates no task, handoff, area or state record. |
| **skill** | A method directory under `.agents/skills/`, self-contained as a package and discovered by the harness; the chapter method skills intentionally cross-reference at the chapter/evidence/verify seams. Six exist: `research-workflow`, `text-workflow`, `figure-workflow`, `search-workflow`, `state-transition-matrix` and `subagent-workflow`. Template-owned; owns no area, declares no commands, is not a tool. |
| **template release** | An annotated SemVer tag of agent-knowledge, compared with local `VERSION` by `update`. User-facing version surfaces print the tag with its `v` prefix (`knowledge v0.10.0`, `spec.version` `"v0.10.0"`); `VERSION`, tags and `update status` use the same spelling. |
| **update / release** | A template release is an annotated SemVer tag; `VERSION` names the release this checkout is based on. `update status` is a live read-only network query; `update notice` is a cached reminder (`tmp/cache/update/notice.toml`) that caches only successful observations: a known update prints on stdout until local changes, and a failed check prints `update: check failed (...)` on stderr and exits 2; it never applies anything. `update download` writes snapshots under `tmp/cache/update/`; an Agent merges them. See [update](../../tools/update/README.md), [apply update](../how-to/apply-template-update.md), [ADR 0018](../decisions/0018-add-a-cached-update-notice.md), [ADR 0019](../decisions/0019-adopt-a-tool-output-contract.md), [ADR 0020](../decisions/0020-bound-update-retries-with-an-invocation-deadline.md). |
| **update retry / deadline** | One update invocation gets at most `total_timeout_seconds` (default 360) of network work shared by `notice`, `status` or `download`, including download's `ls-remote`, both clones and all retries. `max_retries` (integer 0..10, default 1) caps extra attempts per network operation; any failed network git attempt, including a timeout, is eligible, with a fixed silent 1 s pause (configuration, local-version, missing-`git`, missing annotated release tag and clone-validation errors are immediate). Deadline exhaustion reports `network operation timed out after <N>s` (notice category `network timeout`, stderr/exit 2). See [update](../../tools/update/README.md) and [ADR 0020](../decisions/0020-bound-update-retries-with-an-invocation-deadline.md). |
| **instance** | One checkout carrying its own entries, journal, config, figure packages and generated catalog. |
| **template-owned** | Files an update may take from the new template snapshot: tools, tests, docs, `.agents/skills/`, `.github/` and root policy. |
| **instance-owned** | Files an update never overwrites: `config.toml`, `vault/library/entries/`, `vault/library/journal/` and `vault/figures/` packages. |
| **scratch** | A disposable `tmp/scratch/SCR…/NOTE.md` entry; never part of the library. |
| **cache** | Regenerable tool output under `tmp/cache/<tool>/`; never a durable entry. |

Search is a read-only capability over existing entries, not a state. It has no persistent object,
event, journal row, protocol or STM, and the `knowledge-entry` lifecycle is unchanged; `verified`,
`drafted` and `retired` are editorial states that it filters and reports. A search hit never
verifies an entry and never makes it covered.

The entry itself is the authority for its content. The catalog is a projection; the ID is the
stable way to cite an entry and name its figure package; `updated_at` is content freshness; the
journal is the editorial history and its fold is the state. A `verified` claim belongs to a chapter
material digest — body and figure package — not to a title forever. There is no `status` field, no
`submitted` state, no owner acceptance step and no review queue. Figure review is part of the same
chapter review, not a second state.

In v0.5 there are six template-owned skills: `research-workflow`, `text-workflow`,
`figure-workflow`, `search-workflow`, `state-transition-matrix` and `subagent-workflow`. The
chapter methods are `research-workflow` (evidence base), `text-workflow` (chapter text and
editorial state) and `figure-workflow` (figures and visual review); `search-workflow` is the
library-question method added in v0.4. The v0.2 umbrella name `knowledge-lifecycle` and the
proposed `figure-authoring` name are retired. The v0.4 count of five is historical
([ADR 0014](../decisions/0014-search-is-a-read-only-library-command.md)).

The vault boundary is separate from the library's records: moving the content under `vault/`
changes no entry, journal row, digest, catalog link or protocol state. The vault is the reader's
view of the same canonical files, not a new store ([ADR 0015](../decisions/0015-the-vault-is-a-dedicated-content-directory.md)).
